import test from 'node:test';
import assert from 'node:assert/strict';
import { createMaskDrawingInteraction } from '../src/mapMask.ts';

test('mask UI sequence: activate, add consecutive vertices, confirm, return to point-pick mode', () => {
  const renders = [];
  const mask = createMaskDrawingInteraction((drawing, points) => renders.push({ drawing, points }));
  const ordinaryClick = point => mask.click(point);
  assert.equal(ordinaryClick([0.1, 0.1]), false);
  mask.start();
  assert.equal(mask.drawing, true);
  assert.deepEqual(mask.points, []);
  assert.equal(ordinaryClick([0.12, 0.18]), true);
  assert.equal(ordinaryClick([0.82, 0.2]), true);
  assert.equal(ordinaryClick([0.7, 0.83]), true);
  assert.equal(mask.points.length, 3);
  assert.deepEqual(mask.points, [[0.12, 0.18], [0.82, 0.2], [0.7, 0.83]]);
  assert.equal(renders.at(-1).drawing, true);
  assert.equal(renders.at(-1).points.length, 3);
  const confirmed = mask.confirm();
  assert.deepEqual(confirmed, [[0.12, 0.18], [0.82, 0.2], [0.7, 0.83]]);
  assert.equal(mask.drawing, false);
  assert.equal(ordinaryClick([0.4, 0.5]), false);
  assert.deepEqual(mask.points, []);
});

test('mask interaction rejects duplicate, degenerate and self-intersecting confirmation', () => {
  const mask = createMaskDrawingInteraction(() => {});
  mask.start();
  mask.click([0.2, 0.2]); mask.click([0.2, 0.2]); mask.click([0.8, 0.8]);
  assert.equal(mask.confirm(), null);
  mask.start();
  mask.click([0.1, 0.1]); mask.click([0.9, 0.9]); mask.click([0.1, 0.9]); mask.click([0.9, 0.1]);
  assert.equal(mask.confirm(), null);
});
