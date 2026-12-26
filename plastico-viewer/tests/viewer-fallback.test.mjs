import test from 'node:test';
import assert from 'node:assert/strict';
import { markModelReady, markModelUnavailable, markWebglUnavailable, startAccessibleShell } from '../src/viewerFallback.ts';

function elements() {
    return {
        fallback: { hidden: false, textContent: '' },
        status: { hidden: false, textContent: '' },
        stats: { hidden: false },
        webglControls: { hidden: false },
        fullscreen: { hidden: false },
    };
}

test('missing WebGL leaves the accessible fallback visible and hides 3D-only controls', () => {
    const ui = elements();
    markWebglUnavailable(ui);
    assert.equal(ui.fallback.hidden, false);
    assert.match(ui.fallback.textContent, /timeline/i);
    assert.equal(ui.status.hidden, true);
    assert.equal(ui.stats.hidden, true);
    assert.equal(ui.webglControls.hidden, true);
    assert.equal(ui.fullscreen.hidden, true);
});

test('localities and timeline mount before renderer detection; missing WebGL locks visitor mode', () => {
    const order = [];
    const ui = elements();
    const mode = { value: 'editor', disabled: false, changes: 0, dispatchEvent() { this.changes++; } };
    const result = startAccessibleShell(
        () => { order.push('localities'); return ['poi-controls']; },
        () => { order.push('timeline'); },
        () => { order.push('renderer'); throw new Error('WebGL unavailable'); },
        () => { order.push('fallback'); markWebglUnavailable(ui); mode.value = 'visitor'; mode.dispatchEvent({}); mode.disabled = true; },
    );
    assert.deepEqual(order, ['localities', 'timeline', 'renderer', 'fallback']);
    assert.equal(result.renderer, null);
    assert.deepEqual(result.points, ['poi-controls']);
    assert.equal(mode.value, 'visitor');
    assert.equal(mode.disabled, true);
    assert.equal(mode.changes, 1);
    assert.equal(ui.fallback.hidden, false);
});

test('failed model load keeps a useful fallback visible; successful load dismisses it', () => {
    const ui = elements();
    markModelUnavailable(ui, 'Modello assente; timeline disponibile.');
    assert.equal(ui.fallback.hidden, false);
    assert.equal(ui.status.hidden, false);
    assert.equal(ui.webglControls.hidden, true);
    assert.equal(ui.fullscreen.hidden, true);
    markModelReady(ui);
    assert.equal(ui.fallback.hidden, true);
    assert.equal(ui.webglControls.hidden, false);
});
