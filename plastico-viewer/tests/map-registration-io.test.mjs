import test from 'node:test';
import assert from 'node:assert/strict';
import {
  loadMapMasks,
  loadRegistrationSnapshot,
  makeRegistrationBundle,
  mergeImportedRegistrations,
  parseMapDataExport,
  parseRegistrationExport,
  persistMapMasks,
  persistRegistrationSnapshot,
} from '../src/mapRegistrationIO.ts';

const identities = [{
  id: 'M05',
  originalHash: 'a'.repeat(64),
  imageHash: 'b'.repeat(64),
  legacyImageHashes: ['c'.repeat(64)],
}];

const reference = {
  id: 'ref-test-1', label: 'Test place', u: 0.25, v: 0.75, x: 1.2, z: -0.8,
  targetId: 'place:test', targetKind: 'place', sourceClass: 'independent', sourceNote: 'synthetic fixture only',
};

const registration = {
  mapId: 'M05', version: 2, status: 'saved_unreviewed', method: 'similarity',
  transform: [2, 0, 1, 0, 2, -1], references: [reference], crop: [0.1, 0.2, 0.9, 0.8],
  mask: [[0.15, 0.2], [0.8, 0.25], [0.6, 0.75]], opacity: 0.4,
  errorMm: 11.3, looMm: 18.8, uncertainty: 'synthetic test diagnostic',
  imageHash: identities[0].imageHash, originalHash: identities[0].originalHash, updatedAt: '2026-01-01T00:00:00Z',
};

class MemoryStorage {
  values = new Map();
  getItem(key) { return this.values.get(key) ?? null; }
  setItem(key, value) { this.values.set(key, value); }
}

test('v2 export/import round-trip preserves points, mask, crop and explicit unreviewed state', () => {
  const reviewedBundle = makeRegistrationBundle('catalog-test', { M05: { ...registration, status: 'reviewed' } });
  const parsed = parseRegistrationExport(JSON.stringify(reviewedBundle), identities);
  assert.deepEqual(parsed.M05.references, [reference]);
  assert.deepEqual(parsed.M05.mask, registration.mask);
  assert.deepEqual(parsed.M05.crop, registration.crop);
  assert.equal(parsed.M05.status, 'saved_unreviewed');
  assert.equal(parsed.M05.imageHash, identities[0].imageHash);
});

test('v1 export remains compatible, allows old missing hashes and cannot auto-approve', () => {
  const legacy = {
    schemaVersion: '1.0.0',
    registrations: { M05: {
      mapId: 'M05', method: 'similarity', transform: registration.transform,
      imageHash: identities[0].legacyImageHashes[0], originalHash: identities[0].originalHash,
      opacity: 0.5, crop: registration.crop, errorMm: 11.3, uncertainty: 'legacy', updatedAt: '2025-01-01T00:00:00Z',
      status: 'reviewed',
    } },
  };
  delete legacy.registrations.M05.imageHash;
  delete legacy.registrations.M05.originalHash;
  const parsed = parseRegistrationExport(JSON.stringify(legacy), identities);
  assert.equal(parsed.M05.status, 'saved_unreviewed');
  assert.deepEqual(parsed.M05.references, []);
  assert.deepEqual(parsed.M05.crop, registration.crop);
  assert.equal(parsed.M05.imageHash, identities[0].imageHash);
});

test('storage adapter persists and reloads v2 without changing source-image coordinates', () => {
  const storage = new MemoryStorage();
  persistRegistrationSnapshot(storage, 'test-key', 'catalog-test', { M05: registration });
  const reloaded = loadRegistrationSnapshot(storage, 'test-key', identities);
  assert.deepEqual(reloaded.M05.references.map(({ u, v }) => [u, v]), [[0.25, 0.75]]);
  assert.deepEqual(reloaded.M05.mask, registration.mask);
});

test('import rejects mismatched image identity, malformed crop and underspecified mask', () => {
  const base = makeRegistrationBundle('catalog-test', { M05: registration });
  const wrongHash = structuredClone(base);
  wrongHash.registrations.M05.imageHash = 'd'.repeat(64);
  assert.throws(() => parseRegistrationExport(JSON.stringify(wrongHash), identities), /hash immagine/);
  const wrongCrop = structuredClone(base);
  wrongCrop.registrations.M05.crop = [0.9, 0, 0.1, 1];
  assert.throws(() => parseRegistrationExport(JSON.stringify(wrongCrop), identities), /Ritaglio non valido/);
  const wrongMask = structuredClone(base);
  wrongMask.registrations.M05.mask = [[0.1, 0.1], [0.5, 0.5]];
  assert.throws(() => parseRegistrationExport(JSON.stringify(wrongMask), identities), /maschera non valida/);
});


test('mask-only save, reload and export/import do not create or revise a spatial registration', () => {
  const storage = new MemoryStorage();
  const mask = {
    M05: { mapId: 'M05', originalHash: identities[0].originalHash, imageHash: identities[0].imageHash,
      crop: [0.1, 0.1, 0.9, 0.9], points: [[0.15, 0.2], [0.8, 0.2], [0.7, 0.8]], updatedAt: '2026-01-02T00:00:00Z' },
  };
  persistMapMasks(storage, 'mask-key', 'catalog-test', mask);
  const reloaded = loadMapMasks(storage, 'mask-key', identities);
  assert.deepEqual(reloaded, mask);
  const bundle = makeRegistrationBundle('catalog-test', {}, reloaded);
  const imported = parseMapDataExport(JSON.stringify(bundle), identities);
  assert.deepEqual(imported.registrations, {});
  assert.deepEqual(imported.masks, mask);
});

test('mask-only import rejects mismatched image identity and invalid polygons', () => {
  const mask = { M05: { mapId: 'M05', originalHash: identities[0].originalHash, imageHash: identities[0].imageHash,
    crop: [0, 0, 1, 1], points: [[0.1, 0.1], [0.9, 0.9], [0.1, 0.9], [0.9, 0.1]], updatedAt: '2026-01-02T00:00:00Z' } };
  const bundle = makeRegistrationBundle('catalog-test', {}, mask);
  assert.throws(() => parseMapDataExport(JSON.stringify(bundle), identities), /maschera non valida/);
  const mismatched = structuredClone(bundle);
  mismatched.masks.M05.imageHash = 'd'.repeat(64);
  assert.throws(() => parseMapDataExport(JSON.stringify(mismatched), identities), /hash maschera/);
});


test('external import cannot approve a registration or replace the canonical M05 baseline', () => {
  const incoming = parseMapDataExport(JSON.stringify(makeRegistrationBundle('catalog-test', {
    M05: { ...registration, status: 'reviewed', method: 'affine', transform: [3, 0, 0, 0, 3, 0] },
    M06: { ...registration, mapId: 'M06', imageHash: 'e'.repeat(64), originalHash: 'f'.repeat(64), status: 'reviewed' },
  })), [...identities, { id: 'M06', originalHash: 'f'.repeat(64), imageHash: 'e'.repeat(64) }], 'catalog-test');
  assert.equal(incoming.registrations.M05.status, 'saved_unreviewed');
  const canonical = { ...registration, status: 'reviewed', method: 'similarity' };
  const merged = mergeImportedRegistrations({ M05: canonical }, incoming.registrations);
  assert.deepEqual(merged.M05, canonical);
  assert.equal(merged.M06.status, 'saved_unreviewed');
});

test('external imports require catalog and source hashes', () => {
  const bundle = makeRegistrationBundle('catalog-test', { M05: registration });
  assert.throws(() => parseMapDataExport(JSON.stringify(bundle), identities, 'different-catalog'), /catalogo non corrispondente/);
  const missingHash = structuredClone(bundle);
  delete missingHash.registrations.M05.originalHash;
  assert.throws(() => parseMapDataExport(JSON.stringify(missingHash), identities), /hash immagine non corrispondente/);
});
