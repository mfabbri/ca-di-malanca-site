export interface VisitorCatalogPoint {
    id: string;
    position_status: string;
    review_status: string;
    publication_status?: string;
    source_refs: string[];
}

/** Visitor points come only from the reviewed source catalog, never browser drafts. */
export function eligibleVisitorPoints<T extends VisitorCatalogPoint>(points: readonly T[]): T[] {
    return points.filter(point =>
        point.position_status === 'reviewed' &&
        point.review_status === 'reviewed' &&
        point.publication_status === 'approved' &&
        Array.isArray(point.source_refs) &&
        point.source_refs.some(reference => typeof reference === 'string' && reference.trim().length > 0)
    );
}
