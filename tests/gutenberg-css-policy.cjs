'use strict';
const assert = require('node:assert/strict');
const { knownCssWarning, expectedCssWarnings } = require('./support/gutenberg-css-policy.cjs');

const error = { type: 'css-parsing', cause: new SyntaxError('Identifier is expected'),
  sheetText: '@layer wp-ui{.unexpected{color:red}}' };
assert.equal(knownCssWarning('jsdomError', [error], '7.2', '29.1.1'), null);
assert.equal(knownCssWarning('warn', [error], '7.2', '29.1.1'), null);
assert.equal(knownCssWarning('jsdomError', [error], '7.3', '29.1.1'), null);
assert.equal(knownCssWarning('jsdomError', [error], '7.2', '29.1.2'), null);
assert.equal(knownCssWarning('jsdomError', [{ ...error, type: 'other' }], '7.2', '29.1.1'), null);
assert.deepEqual(expectedCssWarnings('6.8.2', '29.1.1'), {});
assert.equal(Object.values(expectedCssWarnings('7.2', '29.1.1')).reduce((a, b) => a + b, 0), 13);
console.log('Gutenberg CSS policy: PASS');
