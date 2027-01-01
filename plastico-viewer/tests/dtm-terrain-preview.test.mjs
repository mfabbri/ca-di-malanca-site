import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { parseTerrainData } from '../src/dtmTerrainPreview.ts';

test('DTM sample and scenic extensions stay finite and within their approved apron regions', async () => {
  const raw = await readFile(new URL('../public/content/dtm-terrain-test.json', import.meta.url), 'utf8');
  const terrain = parseTerrainData(JSON.parse(raw));
  assert.ok(terrain.vertices.length > 1000);
  assert.ok(terrain.indices.length > 1000 && terrain.indices.length % 3 === 0);
  assert.ok(terrain.vertices.every(v => v.length === 5 && v.every(Number.isFinite)));
  assert.ok(terrain.indices.every(i => Number.isInteger(i) && i >= 0 && i < terrain.vertices.length));
  assert.ok(terrain.preview_extension);
  const extension = terrain.preview_extension;
  assert.equal(extension.kind, 'scenic-fill');
  assert.match(extension.note, /not an elevation observation/);
  assert.ok(extension.start_vertex >= 1000 && extension.surface_vertex_end > extension.start_vertex);
  const addedSurface = terrain.vertices.slice(extension.start_vertex, extension.surface_vertex_end);
  assert.ok(addedSurface.length > 250);
  assert.ok(addedSurface.every(v => v[0] >= -1.195 && v[0] <= -1.075 && v[2] >= 0.024 && v[2] <= 0.412));
  assert.ok(Math.max(...addedSurface.map(v => v[1])) < 0.04);
  assert.ok(Math.min(...addedSurface.map(v => v[1])) > 0);
  assert.equal(terrain.preview_extension_regions.length, 10);
  const regions = terrain.preview_extension_regions;
  assert.deepEqual(regions.map(r => r.id), ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J']);
  assert.ok(regions.every(r => /no measured elevations|not sampled from the DTM|outside measured DTM cells/.test(r.note)
    && r.start_vertex < r.surface_vertex_end && r.surface_vertex_end < r.end_vertex));
  assert.ok(regions.reduce((area, r) => area + r.cells * 0.0001, 0) > 0.54);
  assert.ok(regions.find(r => r.id === 'D').shared_seam_vertices >= 25);
  assert.ok(regions.find(r => r.id === 'E').shared_seam_vertices >= 25);
  assert.equal(regions.find(r => r.id === 'A').inner_edge_extension_mm, 15);
  assert.equal(regions.find(r => r.id === 'B').inner_edge_extension_mm, 15);
  assert.equal(regions.find(r => r.id === 'C').inner_edge_extension_mm, 8);
  const scenic = regions.flatMap(r => terrain.vertices.slice(r.start_vertex, r.surface_vertex_end));
  const regionA = regions.find(r => r.id === 'A');
  const regionB = regions.find(r => r.id === 'B');
  const regionC = regions.find(r => r.id === 'C');
  const heightsA = terrain.vertices.slice(regionA.start_vertex, regionA.surface_vertex_end).map(v => v[1]);
  const heightsB = terrain.vertices.slice(regionB.start_vertex, regionB.surface_vertex_end).map(v => v[1]);
  const heightsC = terrain.vertices.slice(regionC.start_vertex, regionC.surface_vertex_end).map(v => v[1]);
  assert.equal(regionA.boundary_fit, 'maquette-edge-profile-with-scenic-falloff');
  assert.ok(Math.min(...heightsA) >= 0.019 && Math.max(...heightsA) <= 0.216);
  assert.ok(Math.min(...heightsB) >= 0.009 && Math.max(...heightsB) <= 0.063);
  assert.ok(Math.min(...heightsC) >= 0.006 && Math.max(...heightsC) <= 0.176);
  const nearAEdge = terrain.vertices.slice(regionA.start_vertex, regionA.surface_vertex_end)
    .filter(v => (v[0] * 1000 + 0.885 * v[2] * 1000 - 840) / 1.335 <= 16)
    .map(v => v[1] * 1000);
  assert.ok(nearAEdge.length > 10 && Math.min(...nearAEdge) >= 149 && Math.max(...nearAEdge) <= 216);
  assert.ok(scenic.some(v => v[0] >= 0.735 && v[0] <= 0.845 && v[2] >= 0.265 && v[2] <= 0.325 && v[1] >= 0.028));
  const heights = terrain.vertices.map(v => v[1]);
  assert.ok(Math.max(...heights) - Math.min(...heights) > 0.02);
  assert.ok(Math.min(...heights) >= -0.013 && Math.max(...heights) <= 0.23);
  assert.ok(heights.some(y => y <= -0.011));
  assert.ok(Math.max(...heights) >= 0.12);
  const originalPatch = terrain.vertices.slice(0, extension.start_vertex);
  assert.ok(originalPatch.every(v => v[0] >= -1.21 && v[0] <= -0.56 && v[2] >= 0.39 && v[2] <= 0.72));
});

test('DTM sample rejects malformed vertex and index data', () => {
  assert.throws(() => parseTerrainData({ schema_version: '1.0', vertices: [[0, 0, 0]], indices: [0, 0, 0] }), /Mesh DTM non valida/);
  assert.throws(() => parseTerrainData({ schema_version: '1.0', vertices: [[0, 0, 0, 0, 0], [1, 0, 0, 1, 1], [0, 1, 0, 0, 1]], indices: [3, 0, 0] }), /Indici DTM non validi/);
});
