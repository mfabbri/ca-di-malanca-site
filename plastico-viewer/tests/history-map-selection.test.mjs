import test from 'node:test';
import assert from 'node:assert/strict';
import { canChangeHistoryMap, canLoadHistoryMapTexture, canProjectHistoryMap } from '../src/historyMapSelection.ts';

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

test('terrain projection requires a card-specific transform except for canonical M05', () => {
    assert.equal(canProjectHistoryMap('M05', false), true);
    assert.equal(canProjectHistoryMap('M01', false), false);
    assert.equal(canProjectHistoryMap('M02', false), false);
    assert.equal(canProjectHistoryMap('M03', false), false);
    assert.equal(canProjectHistoryMap('M04', false), false);
    assert.equal(canProjectHistoryMap('M06', false), false);
    assert.equal(canProjectHistoryMap('M06', true), true);
});

test('only image cards load into the terrain overlay texture', () => {
    assert.equal(canLoadHistoryMapTexture('image'), true);
    assert.equal(canLoadHistoryMapTexture('pdf'), false);
});
