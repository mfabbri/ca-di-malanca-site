// Exercise the reviewed compiled frontend client with a simulated fetch.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assets = process.argv[2];
if (!assets) throw new Error('Pass the installed asset directory');
const bundle = fs.readFileSync(path.join(assets, 'frontend.js'), 'utf8');
const start = bundle.indexOf('async function Os(');
const end = bundle.indexOf('function $d()', start);
assert.ok(start >= 0 && end > start);
const client = bundle.slice(start, end);
assert.ok(client.includes('function jt('));
let nonce = 'old';
const calls = [];
const context = {
    URL, URLSearchParams, Nd: 'https://example.test/sub/?rest_route=%2Fdrivehub%2Fv1',
    Qt: () => nonce,
    window: { DriveHubNonces: {
        isNonceFailure: (_, body) => body.includes('rest_cookie_invalid_nonce'),
        refresh: async () => { nonce = 'new'; }
    } },
    fetch: async (url, options) => {
        calls.push({ url, options });
        if (calls.length === 1) return {
            status: 403, clone: () => ({ text: async () => 'rest_cookie_invalid_nonce' })
        };
        return { status: 200, ok: true, json: async () => ({ success: true }) };
    }
};
vm.createContext(context);
vm.runInContext(client + ';this.callClient=jt;', context);
(async () => {
    const body = 'payload';
    const result = await context.callClient('/files/abc/stream-token?account_id=a&module_id=b&file_token=c%2Bd', {
        method: 'POST', body, credentials: 'same-origin', headers: { 'X-Test': 'value' }
    });
    assert.equal(result.success, true);
    assert.equal(calls.length, 2);
    for (const call of calls) {
        const url = new URL(call.url);
        assert.equal(url.searchParams.get('rest_route'), '/drivehub/v1/files/abc/stream-token');
        assert.equal(url.searchParams.get('file_token'), 'c+d');
        assert.equal(call.options.method, 'POST');
        assert.equal(call.options.body, body);
        assert.equal(call.options.credentials, 'same-origin');
        assert.equal(call.options.headers['X-Test'], 'value');
    }
    assert.equal(calls[0].options.headers['X-WP-Nonce'], 'old');
    assert.equal(calls[1].options.headers['X-WP-Nonce'], 'new');
    console.log('Installed frontend client contract passed.');
})().catch(error => { console.error(error); process.exitCode = 1; });
