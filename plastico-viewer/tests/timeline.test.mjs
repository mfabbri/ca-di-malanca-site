import test from 'node:test';
import assert from 'node:assert/strict';
import { eligibleTimelineEvents, eligibleTimelineSources, isTimelineSourceCatalogValid, timelineEmptyMessage, visibleTimelineMapIds } from '../src/timeline.ts';

const places = new Set(['place-1']);
const sourceIds = new Set(['source-1']);
const base = {
    review_status: 'reviewed', publication_status: 'approved',
    source_refs: ['source-1'], place_refs: ['place-1'],
};
const event = (id, date, extra = {}) => ({ ...base, id, date, title: `Evento ${id}`, summary: 'Descrizione sintetica', ...extra });
const document = events => ({ schema_version: '2.0', model_id: 'test-model', events });
const eligible = (value, model = 'test-model') => eligibleTimelineEvents(value, model, places, sourceIds);

test('timeline accepts reviewed events with valid provenance and approved place refs, in date order', () => {
    const result = eligible(document([
        event('b', '1944-09-10'),
        event('a', '1944-09-09'),
        event('draft', '1944-09-01', { review_status: 'unreviewed' }),
        event('unapproved', '1944-09-02', { publication_status: 'draft' }),
        event('bad-date', '1944-02-31'),
        event('nosource', '1944-09-03', { source_refs: [] }),
        event('bad-place', '1944-09-04', { place_refs: ['not-approved'] }),
        event('unsafe-link', '1944-09-05', { source_refs: [{ id: 's', label: 'No', url: 'javascript:alert(1)' }] }),
        event('credential-link', '1944-09-06', { source_refs: [{ id: 's2', label: 'No', url: 'https://user:pass@example.org/source' }] }),
    ]));
    assert.deepEqual(result.map(item => item.id), ['a', 'b']);
    assert.deepEqual(result[0].place_refs, ['place-1']);
});

test('timeline rejects a wrong schema or model identity', () => {
    const one = document([event('a', '1944-09-09')]);
    assert.deepEqual(eligible({ ...one, schema_version: '3.0' }), []);
    assert.deepEqual(eligible(one, 'other-model'), []);
});

test('duplicate event IDs fail closed for the document', () => {
    assert.deepEqual(eligible(document([
        event('same', '1944-09-09'), event('same', '1944-09-10'),
    ])), []);
});

test('duplicate source IDs invalidate an event; malformed input returns no events', () => {
    const duplicateSources = event('dup-source', '1944-09-09', { source_refs: ['source-1', 'source-1'] });
    assert.deepEqual(eligible(document([duplicateSources])), []);
    assert.deepEqual(eligible(null), []);
});

test('timeline accepts known map references and rejects unknown or duplicate cards', () => {
    const accepted = eligible(document([
        event('with-map', '1944-09-09', { map_refs: ['M05'] }),
    ]));
    assert.deepEqual(accepted[0]?.map_refs, ['M05']);
    assert.deepEqual(eligible(document([
        event('unknown-map', '1944-09-09', { map_refs: ['M99'] }),
    ])), []);
    assert.deepEqual(eligible(document([
        event('duplicate-map', '1944-09-09', { map_refs: ['M05', 'M05'] }),
    ])), []);
});

test('timeline reports empty, unreviewed, mismatched and malformed states separately', () => {
    assert.match(timelineEmptyMessage(document([]), 'test-model', [], 0), /Non sono stati inseriti/);
    assert.match(timelineEmptyMessage(document([event('draft', '1944-09-09', { review_status: 'unreviewed' })]), 'test-model', [], 1), /non revisionati/);
    assert.match(timelineEmptyMessage(document([]), 'other-model', [], 0), /identità del modello/);
    assert.match(timelineEmptyMessage(null, 'test-model', [], 0), /schema previsto/);
    assert.match(timelineEmptyMessage(document([event('a', '1944-09-09')]), 'test-model', [], 0, false), /Fonti non disponibili/);
});

test('visitor mode does not expose associated map IDs', () => {
    assert.deepEqual(visibleTimelineMapIds(['M05', 'M06'], false), []);
    assert.deepEqual(visibleTimelineMapIds(['M05', 'M06'], true), ['M05', 'M06']);
});

test('source catalog exposes only reviewed records with complete provenance and stable identity', () => {
    const source = {
        id: 'source-1', label: 'Fonte sintetica', citation: 'Archivio sintetico, busta 1',
        provenance: 'Riferimento sintetico per test', review_status: 'reviewed', publication_status: 'approved',
    };
    const catalog = { schema_version: '1.0', model_id: 'test-model', sources: [source, { ...source, id: 'draft', review_status: 'unreviewed' }] };
    assert.deepEqual(eligibleTimelineSources(catalog, 'test-model').map(item => item.id), ['source-1']);
    assert.deepEqual(eligibleTimelineSources({ ...catalog, model_id: 'other-model' }, 'test-model'), []);
    assert.deepEqual(eligibleTimelineSources({ ...catalog, sources: [source, source] }, 'test-model'), []);
    assert.equal(isTimelineSourceCatalogValid({ schema_version: '1.0', model_id: 'test-model', sources: [] }, 'test-model'), true);
    assert.equal(isTimelineSourceCatalogValid({ ...catalog, sources: [source, source] }, 'test-model'), false);
});

test('event references must resolve to an approved source catalog record', () => {
    assert.deepEqual(eligible(document([event('missing-source', '1944-09-09', { source_refs: ['missing'] })])), []);
});
