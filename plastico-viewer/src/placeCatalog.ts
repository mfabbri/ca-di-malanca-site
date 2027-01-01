export interface PlaceContentRecord {
    poi_id: string;
    review_status: 'unreviewed' | 'reviewed';
    publication_status: 'unapproved' | 'draft' | 'approved';
    summary: string;
    source_refs: string[];
    photos: string[];
    person_refs: string[];
    event_refs: string[];
}

export interface PlaceCatalogPoint {
    id: string;
    position_status: string;
    review_status: string;
    publication_status?: string;
    source_refs: string[];
}

function record(value: unknown): value is Record<string, unknown> {
    return !!value && typeof value === 'object' && !Array.isArray(value);
}

function stringRefs(value: unknown): value is string[] {
    return Array.isArray(value) && value.every(item => typeof item === 'string' && !!item.trim()) &&
        new Set(value).size === value.length;
}

export function isPlaceContentCatalogValid(
    value: unknown,
    expectedModelId: string,
    spatialPoiIds: ReadonlySet<string>,
    eligibleSourceIds: ReadonlySet<string>,
): value is { schema_version: '1.0'; model_id: string; places: PlaceContentRecord[] } {
    if (!record(value) || value.schema_version !== '1.0' || value.model_id !== expectedModelId ||
        !Array.isArray(value.places) || value.places.length !== spatialPoiIds.size) return false;

    const ids = new Set<string>();
    for (const raw of value.places) {
        if (!record(raw) || typeof raw.poi_id !== 'string' || !raw.poi_id.trim() ||
            !spatialPoiIds.has(raw.poi_id) || ids.has(raw.poi_id) ||
            !['unreviewed', 'reviewed'].includes(String(raw.review_status)) ||
            !['unapproved', 'draft', 'approved'].includes(String(raw.publication_status)) ||
            typeof raw.summary !== 'string' || !stringRefs(raw.source_refs) ||
            !stringRefs(raw.photos) || !stringRefs(raw.person_refs) || !stringRefs(raw.event_refs)) return false;
        if (raw.source_refs.some(sourceId => !eligibleSourceIds.has(sourceId))) return false;
        if (raw.review_status === 'reviewed' && raw.publication_status === 'approved' &&
            (!raw.summary.trim() || raw.source_refs.length === 0)) return false;
        if (raw.review_status === 'unreviewed' && raw.publication_status === 'approved') return false;
        ids.add(raw.poi_id);
    }
    return ids.size === spatialPoiIds.size;
}

export function isEditorPlaceSummaryEligible(
    place: PlaceContentRecord | undefined,
    eligibleSourceIds: ReadonlySet<string>,
): place is PlaceContentRecord {
    return !!place && place.review_status === 'reviewed' && place.publication_status === 'approved' &&
        !!place.summary.trim() && place.source_refs.length > 0 &&
        place.source_refs.every(sourceId => eligibleSourceIds.has(sourceId));
}

export type EditorPlaceDisplay =
    | { kind: 'draft'; summary: string }
    | { kind: 'catalog'; place: PlaceContentRecord }
    | { kind: 'empty' };

export function editorPlaceDisplay(
    localDescription: string,
    place: PlaceContentRecord | undefined,
    eligibleSourceIds: ReadonlySet<string>,
): EditorPlaceDisplay {
    if (localDescription.trim()) return { kind: 'draft', summary: localDescription };
    if (isEditorPlaceSummaryEligible(place, eligibleSourceIds)) return { kind: 'catalog', place };
    return { kind: 'empty' };
}

export function isVisitorPlaceSummaryEligible(
    point: PlaceCatalogPoint | undefined,
    place: PlaceContentRecord | undefined,
    eligibleSourceIds: ReadonlySet<string>,
): boolean {
    return !!point && point.position_status === 'reviewed' && point.review_status === 'reviewed' &&
        point.publication_status === 'approved' && stringRefs(point.source_refs) && point.source_refs.length > 0 &&
        point.source_refs.every(sourceId => eligibleSourceIds.has(sourceId)) &&
        isEditorPlaceSummaryEligible(place, eligibleSourceIds);
}
