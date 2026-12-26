import test from 'node:test';
import assert from 'node:assert/strict';
import { eligibleTimelineEvents } from '../src/timeline.ts';

const places = new Set(['place-1']);
const source = { id: 'source-1', label: 'Fonte sintetica' };
const base = {
    review_status: 'reviewed', publication_status: 'approved',
    source_refs: [source], place_refs: ['place-1'],
};
const event = (id, date, extra = {}) => ({ ...base, id, date, title: `Evento ${id}`, summary: 'Descrizione sintetica', ...extra });
const document = events => ({ schema_version: '1.0', model_id: 'test-model', events });

test('timeline accepts reviewed events with valid provenance and approved place refs, in date order', () => {
    const result = eligibleTimelineEvents(document([
        event('b', '1944-09-10'),
        event('a', '1944-09-09'),
        event('draft', '1944-09-01', { review_status: 'unreviewed' }),
        event('unapproved', '1944-09-02', { publication_status: 'draft' }),
        event('bad-date', '1944-02-31'),
        event('nosource', '1944-09-03', { source_refs: [] }),
        event('bad-place', '1944-09-04', { place_refs: ['not-approved'] }),
        event('unsafe-link', '1944-09-05', { source_refs: [{ id: 's', label: 'No', url: 'javascript:alert(1)' }] }),
        event('credential-link', '1944-09-06', { source_refs: [{ id: 's2', label: 'No', url: 'https://user:pass@example.org/source' }] }),
    ]), 'test-model', places);
    assert.deepEqual(result.map(item => item.id), ['a', 'b']);
    assert.deepEqual(result[0].place_refs, ['place-1']);
});

test('timeline rejects a wrong schema or model identity', () => {
    const one = document([event('a', '1944-09-09')]);
    assert.deepEqual(eligibleTimelineEvents({ ...one, schema_version: '2.0' }, 'test-model', places), []);
    assert.deepEqual(eligibleTimelineEvents(one, 'other-model', places), []);
});

test('duplicate event IDs fail closed for the document', () => {
    assert.deepEqual(eligibleTimelineEvents(document([
        event('same', '1944-09-09'), event('same', '1944-09-10'),
    ]), 'test-model', places), []);
});

test('duplicate source IDs invalidate an event; malformed input returns no events', () => {
    const duplicateSources = event('dup-source', '1944-09-09', {
        source_refs: [{ id: 's', label: 'A' }, { id: 's', label: 'B' }],
    });
    assert.deepEqual(eligibleTimelineEvents(document([duplicateSources]), 'test-model', places), []);
    assert.deepEqual(eligibleTimelineEvents(null, 'test-model', places), []);
});
