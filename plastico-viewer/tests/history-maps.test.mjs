import test from 'node:test';
import assert from 'node:assert/strict';
import { acceptsMapImageHash, historyMapCatalog, historyMaps } from '../src/historyMaps.ts';

test('historical map catalog has stable IDs, source hashes and explicit review state', () => {
  assert.equal(historyMapCatalog.schemaVersion, '1.0.0');
  assert.deepEqual(historyMaps.map(map => map.id), ['M01', 'M02', 'M03', 'M04', 'M05', 'M06', 'M07']);
  for (const map of historyMaps) {
    assert.match(map.original.sha256, /^[a-f0-9]{64}$/);
    assert.equal(map.reviewStatus, 'unreviewed');
    assert.ok(map.original.filename);
    assert.ok(map.localUrl.startsWith('/plastico/cartografia/'));
  }
  assert.equal(historyMaps.filter(map => map.registration.status === 'registered').map(map => map.id).join(','), 'M05');
  assert.equal(historyMaps.find(map => map.id === 'M03').kind, 'detail-photo');
  assert.equal(historyMaps.find(map => map.id === 'M07').mediaType, 'pdf');
});

test('M05 legacy derivative is identified separately from the original', () => {
  const m05 = historyMaps.find(map => map.id === 'M05');
  assert.equal(m05.registration.derivedUrl, '/plastico/census/map.webp');
  assert.notEqual(m05.registration.derivedSha256, m05.original.sha256);
  assert.equal(m05.registration.derivedSha256, '1f163e19a2e8208d4f5d417c2efccefeabe68dac57a2e16f1a69ae743ae30d54');
  assert.ok(m05.registration.legacyDerivedSha256);
  assert.notEqual(m05.registration.legacyDerivedSha256, m05.registration.derivedSha256);
  assert.equal(acceptsMapImageHash(m05, m05.registration.derivedSha256), true);
  assert.equal(acceptsMapImageHash(m05, m05.registration.legacyDerivedSha256), true);
  assert.equal(acceptsMapImageHash(m05, '0'.repeat(64)), false);
  assert.equal(m05.registration.method, 'similarity');
});
