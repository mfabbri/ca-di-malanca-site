import test from 'node:test';
import assert from 'node:assert/strict';
import { editorPlaceDisplay, isEditorPlaceSummaryEligible, isPlaceContentCatalogValid, isVisitorPlaceSummaryEligible } from '../src/placeCatalog.ts';

const sources = new Set(['source-reviewed']);
const spatialIds = new Set(['poi-reviewed', 'poi-empty']);
const reviewed = {
    poi_id: 'poi-reviewed', review_status: 'reviewed', publication_status: 'approved',
    summary: 'Riepilogo verificato.', source_refs: ['source-reviewed'], photos: [], person_refs: [], event_refs: [],
};
const empty = {
    poi_id: 'poi-empty', review_status: 'unreviewed', publication_status: 'unapproved',
    summary: '', source_refs: [], photos: [], person_refs: [], event_refs: [],
};
const document = places => ({ schema_version: '1.0', model_id: 'model-test', places });

test('place content validates stable spatial IDs, model identity and resolved approved sources', () => {
    assert.equal(isPlaceContentCatalogValid(document([reviewed, empty]), 'model-test', spatialIds, sources), true);
    assert.equal(isPlaceContentCatalogValid(document([reviewed, empty]), 'other-model', spatialIds, sources), false);
    assert.equal(isPlaceContentCatalogValid(document([reviewed, reviewed]), 'model-test', spatialIds, sources), false);
    assert.equal(isPlaceContentCatalogValid(document([reviewed]), 'model-test', spatialIds, sources), false);
    assert.equal(isPlaceContentCatalogValid(document([{ ...reviewed, poi_id: 'unknown' }, empty]), 'model-test', spatialIds, sources), false);
    assert.equal(isPlaceContentCatalogValid(document([{ ...reviewed, source_refs: ['missing-source'] }, empty]), 'model-test', spatialIds, sources), false);
});

test('reviewed place summaries require eligible resolved sources', () => {
    assert.equal(isEditorPlaceSummaryEligible(reviewed, sources), true);
    assert.equal(isEditorPlaceSummaryEligible({ ...reviewed, source_refs: ['unapproved'] }, sources), false);
    assert.equal(isEditorPlaceSummaryEligible(empty, sources), false);
});

test('editor-local descriptions do not inherit fallback-summary source attribution', () => {
    assert.deepEqual(editorPlaceDisplay('Bozza locale.', reviewed, sources), { kind: 'draft', summary: 'Bozza locale.' });
    assert.deepEqual(editorPlaceDisplay('', reviewed, sources), { kind: 'catalog', place: reviewed });
    assert.deepEqual(editorPlaceDisplay('', empty, sources), { kind: 'empty' });
});

test('visitor place summaries also require a reviewed spatial point and its resolved provenance', () => {
    const point = {
        id: 'poi-reviewed', position_status: 'reviewed', review_status: 'reviewed',
        publication_status: 'approved', source_refs: ['source-reviewed'],
    };
    assert.equal(isVisitorPlaceSummaryEligible(point, reviewed, sources), true);
    assert.equal(isVisitorPlaceSummaryEligible({ ...point, position_status: 'unreviewed' }, reviewed, sources), false);
    assert.equal(isVisitorPlaceSummaryEligible({ ...point, source_refs: ['missing-source'] }, reviewed, sources), false);
});
