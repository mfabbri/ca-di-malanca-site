/* Real installed Gutenberg bundles in an isolated DOM. No browser, WP bootstrap or HTTP. */
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const cp = require('node:child_process');
const crypto = require('node:crypto');
const assert = require('node:assert/strict');
const { knownCssWarning, expectedCssWarnings } = require('./support/gutenberg-css-policy.cjs');

const args = {};
for (let i = 2; i < process.argv.length; i += 2) {
  assert(process.argv[i].startsWith('--') && process.argv[i + 1], 'Expected --option value');
  args[process.argv[i].slice(2)] = process.argv[i + 1];
}
assert(args['wp-root'] && args.php && args['jsdom-module'],
  'Required: --wp-root <installation> --php <php> --jsdom-module <installed jsdom module>; optional --report <new file>');
assert(!args.report || !fs.existsSync(args.report), 'Report exists: do not overwrite');
const wpRoot = path.resolve(args['wp-root']);
const jsdomPath = path.resolve(args['jsdom-module']);
const { JSDOM, VirtualConsole } = require(jsdomPath);
const domVersion = require(path.join(jsdomPath, 'package.json')).version;
assert.equal(domVersion, '29.1.1', 'Use the reviewed DOM version or review an explicit update');
const fixtures = JSON.parse(cp.execFileSync(args.php, [path.join(__dirname, 'support/export-gutenberg.php'), wpRoot],
  { encoding: 'utf8', timeout: 15000, maxBuffer: 2000000 }));
const contract = JSON.parse(fs.readFileSync(path.join(__dirname, 'fixtures/theme-tt3-contract.json'), 'utf8'));
assert.equal(fixtures.fixtures.filter(f => f.kind === 'content-pattern').length, 6);
assert.equal(fixtures.fixtures.filter(f => f.kind === 'resolved-template').length, 6);

const network = [];
const logs = [];
const cssWarnings = {};
const virtualConsole = new VirtualConsole();
for (const kind of ['error', 'warn', 'jsdomError']) {
  virtualConsole.on(kind, (...values) => {
    const hash = knownCssWarning(kind, values, fixtures.wordpress, domVersion);
    if (hash) {
      cssWarnings[hash] = (cssWarnings[hash] || 0) + 1;
    } else {
      logs.push({ kind, text: values.map(String).join(' ') });
    }
  });
}
// Outside-only scripts are explicitly loaded from disk. Default external resource loading stays disabled.
const dom = new JSDOM('<!doctype html><html><head></head><body></body></html>', {
  url: 'https://example.test/subdirectory/', runScripts: 'outside-only', virtualConsole, pretendToBeVisual: true,
});
const w = dom.window;
w.wp = {};
w.wpApiSettings = { root: 'https://example.test/subdirectory/wp-json/' };
w.matchMedia = query => ({ matches: false, media: query, addListener() {}, removeListener() {}, addEventListener() {}, removeEventListener() {} });
w.ResizeObserver = class { observe() {} unobserve() {} disconnect() {} };
w.fetch = async (...values) => { network.push(String(values[0])); throw Error('HTTP forbidden'); };
w.XMLHttpRequest = class { constructor() { network.push('XHR'); throw Error('XHR forbidden'); } };
w.WebSocket = class { constructor() { network.push('WebSocket'); throw Error('WebSocket forbidden'); } };

const loaded = new Set();
const loading = new Set();
const fingerprints = [];
const sha = value => crypto.createHash('sha256').update(value).digest('hex');
const vendors = { react: 'react.js', 'react-dom': 'react-dom.js', 'react-jsx-runtime': 'react-jsx-runtime.min.js',
  moment: 'moment.js', lodash: 'lodash.js', 'wp-polyfill': 'wp-polyfill.js' };
function load(handle) {
  if (loaded.has(handle)) return;
  assert(!loading.has(handle), `Dependency cycle: ${handle}`);
  loading.add(handle);
  let relative;
  if (vendors[handle]) {
    if (['react-dom', 'react-jsx-runtime'].includes(handle)) load('react');
    relative = 'wp-includes/js/dist/vendor/' + vendors[handle];
  } else {
    assert(handle.startsWith('wp-'), `Unknown dependency ${handle}`);
    const name = handle.slice(3) + '.js';
    const metadata = fixtures.assets[name];
    assert(metadata, `Missing dependency metadata: ${name}`);
    for (const dependency of metadata.dependencies) load(dependency);
    relative = 'wp-includes/js/dist/' + name;
  }
  const source = fs.readFileSync(path.join(wpRoot, relative), 'utf8');
  w.eval(source + '\n//# sourceURL=' + relative);
  fingerprints.push({ handle, file: relative, sha256: sha(source) });
  loaded.add(handle);
  loading.delete(handle);
}
function flatten(blocks) { return blocks.flatMap(block => [block, ...flatten(block.innerBlocks || [])]); }
function valid(blocks) {
  return flatten(blocks).every(block => block.isValid && !['core/missing', 'core/freeform'].includes(block.name));
}
function canonical(value) {
  if (Array.isArray(value)) return value.map(canonical);
  if (value && typeof value === 'object') return Object.fromEntries(Object.keys(value).sort().map(key => [key, canonical(value[key])]));
  return value;
}
function tree(blocks) {
  return blocks.map(block => ({ name: block.name,
    attributes: canonical(JSON.parse(JSON.stringify(block.attributes))), innerBlocks: tree(block.innerBlocks || []) }));
}
function semanticCheck(fixture, blocks) {
  const all = flatten(blocks);
  if (fixture.name === 'ca-di-malanca-child/example-cdm-agenda') {
    assert(all.some(block => block.name === 'core/query' && block.attributes.query.cdmChildAgenda === true), 'Agenda marker lost');
  }
  if (fixture.kind === 'resolved-template') {
    assert(contract.templates[fixture.name], 'Unexpected template');
    assert.equal(all.filter(block => block.name === 'core/post-content').length, 1, 'Template content lost');
    assert.equal(all.filter(block => block.name === 'core/post-title' && block.attributes.level === 1).length, 1, 'Template H1 lost');
  }
  const links = all.filter(block => block.name === 'core/navigation-link');
  if (fixture.kind === 'resolved-template' || fixture.kind === 'shared-pattern') {
    assert(links.every(block => block.attributes.className?.startsWith('cdm-destination-')), 'Runtime link marker lost');
  }
}
function editFirstParagraph(blocks, content) {
  let edited = false;
  const walk = list => list.map(block => {
    if (!edited && block.name === 'core/paragraph') {
      edited = true;
      return w.wp.blocks.cloneBlock(block, { content });
    }
    return w.wp.blocks.cloneBlock(block, {}, walk(block.innerBlocks || []));
  });
  const output = walk(blocks);
  assert(edited, 'No editable paragraph found');
  return output;
}

const report = { schema_version: 1, wordpress: fixtures.wordpress, node: process.version, jsdom: domVersion,
  browser_used: false, external_resources_enabled: false, fixtures: [], negatives: [], limitations: [
    'DOM emulation and core serialization are not visual editing or CSS/layout certification',
    'No real post save, KSES, database, HTTP or site plugin/editor configuration exercised',
    'Dynamic blocks validate structure/attributes, not server-rendered output',
  ] };
try {
  load('wp-block-library');
  w.wp.blocks.setCategories(['text', 'media', 'design', 'widgets', 'theme', 'embed', 'reusable'].map(slug => ({ slug, title: slug })));
  w.wp.blockLibrary.registerCoreBlocks();
  for (const fixture of fixtures.fixtures) {
    const first = w.wp.blocks.parse(fixture.content);
    assert(valid(first), `Invalid or unknown block: ${fixture.name}`);
    semanticCheck(fixture, first);
    const serialized = w.wp.blocks.serialize(first);
    const second = w.wp.blocks.parse(serialized);
    assert(valid(second), `Invalid after serialize: ${fixture.name}`);
    semanticCheck(fixture, second);
    assert.deepEqual(tree(second), tree(first), `Semantic drift: ${fixture.name}`);
    assert.equal(w.wp.blocks.serialize(second), serialized, `Unstable serialization: ${fixture.name}`);
    let editRestore = false;
    if (['content-pattern', 'resolved-template'].includes(fixture.kind)) {
      const originalContent = flatten(first).find(block => block.name === 'core/paragraph').attributes.content;
      const changed = w.wp.blocks.serialize(editFirstParagraph(first, 'Verifica offline del contenuto.'));
      assert(changed.includes('Verifica offline del contenuto.'), 'Edit not serialized');
      const parsed = w.wp.blocks.parse(changed);
      assert(valid(parsed), 'Edited block invalid');
      const restored = w.wp.blocks.serialize(editFirstParagraph(parsed, originalContent));
      assert.equal(restored, serialized, `Restore drift: ${fixture.name}`);
      editRestore = true;
    }
    report.fixtures.push({ name: fixture.name, kind: fixture.kind, blocks: flatten(first).length,
      valid: true, semantic_roundtrip: true, stable: true, edit_restore: editRestore,
      source_sha256: sha(fixture.content), canonical_sha256: sha(serialized) });
  }
  assert.equal(logs.length, 0, 'Unexpected warnings/errors on valid fixtures');
  assert.deepEqual(cssWarnings, expectedCssWarnings(fixtures.wordpress, domVersion),
    'Known jsdom CSS warnings changed: review the WordPress bundles and policy');
  const paragraphFixture = fixtures.fixtures.find(f => f.kind === 'content-pattern');
  const templateFixture = fixtures.fixtures.find(f => f.kind === 'resolved-template');
  const cases = [
    ['broken-paragraph-markup', paragraphFixture, paragraphFixture.content.replace('<p class="cdm-lead">', '<div class="cdm-lead">')],
    ['missing-group-wrapper-class', templateFixture, templateFixture.content.replace('wp-block-group cdm-inner', 'cdm-inner')],
    ['unknown-block', paragraphFixture, paragraphFixture.content.replaceAll('wp:paragraph', 'wp:cdm-unregistered')],
    ['lost-agenda-marker', fixtures.fixtures.find(f => f.name.endsWith('example-cdm-agenda')),
      fixtures.fixtures.find(f => f.name.endsWith('example-cdm-agenda')).content.replace('"cdmChildAgenda":true', '"cdmChildAgenda":false')],
  ];
  for (const [name, fixture, content] of cases) {
    let rejected = false;
    try { const blocks = w.wp.blocks.parse(content); assert(valid(blocks)); semanticCheck(fixture, blocks); }
    catch { rejected = true; }
    assert(rejected, `Negative not detected: ${name}`);
    report.negatives.push({ name, rejected });
  }
  assert.equal(network.length, 0, 'Network attempted during offline test');
  report.status = 'pass';
  report.css_emulation = { known_warnings: cssWarnings, visual_css_validated: false };
  report.loaded_bundles = fingerprints;
  report.network_attempts = network.length;
  report.block_count = report.fixtures.reduce((sum, item) => sum + item.blocks, 0);
  if (args.report) fs.writeFileSync(args.report, JSON.stringify(report, null, 2) + '\n', { flag: 'wx' });
  const cssCount = Object.values(cssWarnings).reduce((a, b) => a + b, 0);
  console.log(`Gutenberg ${report.wordpress}: PASS (${report.fixtures.length} fixtures, ${report.block_count} blocks, 12 edit/restore cycles, ${report.negatives.length} negatives, ${cssCount} known jsdom CSS warnings, no HTTP/browser)`);
} finally {
  dom.window.close();
}
