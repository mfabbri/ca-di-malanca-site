const assert = require('node:assert/strict');
const fs = require('node:fs');
const join = eval(fs.readFileSync('wp-content/mu-plugins/cdm-drivehub-rest/join.js', 'utf8'));

const base = 'https://example.test/sub/?rest_route=%2Fdrivehub%2Fv1';
const url = new URL(join(base, '/files/abc/stream-token?account_id=a&module_id=b&file_token=c%2Bd'));
assert.equal(url.searchParams.get('rest_route'), '/drivehub/v1/files/abc/stream-token');
assert.equal(url.searchParams.get('account_id'), 'a');
assert.equal(url.searchParams.get('module_id'), 'b');
assert.equal(url.searchParams.get('file_token'), 'c+d');
assert.equal(join(base, '/files/upload'), 'https://example.test/sub/?rest_route=%2Fdrivehub%2Fv1%2Ffiles%2Fupload');
assert.equal(join('https://example.test/wp-json/drivehub/v1', '/files?x=1'), 'https://example.test/wp-json/drivehub/v1/files?x=1');
for (const key of ['rest_route', 'rest%5Froute', 'rest.route', 'rest_route%5B%5D']) {
    assert.throws(() => join(base, '/files?' + key + '=other'), /Duplicate REST route/);
}

const install = eval(fs.readFileSync('wp-content/mu-plugins/cdm-drivehub-rest/middleware.js', 'utf8'));
let middleware;
install({ use(fn) { middleware = fn; } }, join, base);
const original = { path: '/drivehub/v1/files?search=a%2Bb', method: 'POST',
    headers: { 'X-WP-Nonce': 'test' }, body: { value: 1 }, credentials: 'same-origin' };
const result = middleware(original, x => x);
assert.equal(new URL(result.url).searchParams.get('search'), 'a+b');
assert.equal(result.method, original.method);
assert.equal(result.headers, original.headers);
assert.equal(result.body, original.body);
assert.equal(result.credentials, original.credentials);
assert.ok(!('path' in result));
assert.ok('path' in original);
for (const path of ['/wp/v2/pages', '/drivehub/v10/files']) {
    const options = { path };
    assert.equal(middleware(options, x => x), options);
}
