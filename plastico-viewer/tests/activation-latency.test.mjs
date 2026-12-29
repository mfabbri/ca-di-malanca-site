import test from 'node:test';
import assert from 'node:assert/strict';
import { ActivationLatencyTracker } from '../src/activationLatency.ts';

test('activation latency records first and subsequent active-frame samples separately', () => {
    const tracker = new ActivationLatencyTracker();
    tracker.begin(100);
    assert.equal(tracker.complete(108), 8);
    tracker.begin(200);
    assert.equal(tracker.complete(220), 20);
    tracker.begin(300);
    assert.equal(tracker.complete(310), 10);
    assert.deepEqual(tracker.summary(), { firstMs: 8, subsequentMedianMs: 15, subsequentCount: 2 });
});

test('cancelled or invalid activation samples are not recorded', () => {
    const tracker = new ActivationLatencyTracker();
    tracker.begin(10);
    assert.equal(tracker.complete(9), null);
    tracker.cancel();
    assert.equal(tracker.complete(20), null);
    assert.deepEqual(tracker.summary(), { firstMs: null, subsequentMedianMs: null, subsequentCount: 0 });
});
