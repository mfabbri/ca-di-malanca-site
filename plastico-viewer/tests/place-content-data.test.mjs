import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { eligibleTimelineSources } from '../src/timeline.ts';
import { isPlaceContentCatalogValid } from '../src/placeCatalog.ts';

const places = JSON.parse(readFileSync(new URL('../public/content/places.json', import.meta.url), 'utf8'));
const sourceCatalog = JSON.parse(readFileSync(new URL('../public/content/sources.json', import.meta.url), 'utf8'));
const sources = eligibleTimelineSources(sourceCatalog, places.model_id);
const poiIds = new Set(places.places.map(place => place.poi_id));

test('public place content preserves seven sourced summaries and five empty states', () => {
    assert.equal(places.places.length, 12);
    assert.equal(isPlaceContentCatalogValid(places, places.model_id, poiIds, new Set(sources.map(source => source.id))), true);
    assert.equal(places.places.filter(place => place.review_status === 'reviewed' && place.publication_status === 'approved').length, 7);
    assert.equal(places.places.filter(place => place.review_status === 'unreviewed' && place.publication_status === 'unapproved' && !place.summary).length, 5);
});

test('public source registry resolves every reviewed locality reference', () => {
    const sourceIds = new Set(sources.map(source => source.id));
    assert.equal(sources.length, 3);
    for (const place of places.places.filter(entry => entry.review_status === 'reviewed')) {
        assert.ok(place.source_refs.length > 0);
        assert.ok(place.source_refs.every(sourceId => sourceIds.has(sourceId)));
    }
});
