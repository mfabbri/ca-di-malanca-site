import test from 'node:test';
import assert from 'node:assert/strict';
import { canChangeHistoryMap } from '../src/historyMapSelection.ts';

const clean = {
    pendingPointEdit: false,
    registrationBackup: false,
    pendingReferences: 0,
    pendingTransform: false,
    selectedPoint: false,
    drawingMask: false,
    pendingMaskVertices: 0,
};

test('map selection allows a clean switch and the already selected card', () => {
    assert.equal(canChangeHistoryMap('M05', 'M06', clean), true);
    assert.equal(canChangeHistoryMap('M05', 'M05', { ...clean, drawingMask: true }), true);
});

test('map selection blocks every pending point, mask or registration interaction', () => {
    for (const pending of [
        { pendingPointEdit: true },
        { registrationBackup: true },
        { pendingReferences: 1 },
        { pendingTransform: true },
        { selectedPoint: true },
        { drawingMask: true },
        { pendingMaskVertices: 1 },
    ]) {
        assert.equal(canChangeHistoryMap('M05', 'M06', { ...clean, ...pending }), false);
    }
});
