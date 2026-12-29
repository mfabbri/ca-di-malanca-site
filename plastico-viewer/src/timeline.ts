import { historyMaps } from './historyMaps.ts';

export interface TimelineSource {
    id: string;
    label: string;
    citation: string;
    provenance: string;
    review_status: string;
    publication_status: string;
    url?: string;
}

export interface TimelineEvent {
    id: string;
    date: string;
    title: string;
    summary: string;
    review_status: string;
    publication_status: string;
    source_refs: string[];
    place_refs: string[];
    map_refs?: string[];
}

export interface TimelinePlace {
    id: string;
    label: string;
    title: string;
}

export interface TimelineCatalog {
    modelId: string;
    places: TimelinePlace[];
}

function record(value: unknown): value is Record<string, unknown> {
    return !!value && typeof value === 'object' && !Array.isArray(value);
}

function validDate(value: unknown): value is string {
    return typeof value === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(value) &&
        !Number.isNaN(Date.parse(value)) && new Date(value).toISOString().slice(0, 10) === value;
}

function validSources(value: unknown): value is TimelineSource[] {
    if (!Array.isArray(value) || value.length === 0) return false;
    const ids = new Set<string>();
    return value.every(source => {
        if (!record(source) || typeof source.id !== 'string' || !source.id.trim() || ids.has(source.id) ||
            typeof source.label !== 'string' || !source.label.trim() ||
            typeof source.citation !== 'string' || !source.citation.trim() ||
            typeof source.provenance !== 'string' || !source.provenance.trim() ||
            source.review_status !== 'reviewed' || source.publication_status !== 'approved') return false;
        if (source.url !== undefined) {
            if (typeof source.url !== 'string') return false;
            try {
                const url = new URL(source.url);
                if (url.protocol !== 'https:' || !url.hostname || url.username || url.password) return false;
            } catch { return false; }
        }
        ids.add(source.id);
        return true;
    });
}

export function isTimelineSourceCatalogValid(value: unknown, expectedModelId: string): boolean {
    if (!record(value) || value.schema_version !== '1.0' || value.model_id !== expectedModelId || !Array.isArray(value.sources)) return false;
    const ids = new Set<string>();
    for (const raw of value.sources) {
        if (!record(raw) || typeof raw.id !== 'string' || !raw.id.trim() || ids.has(raw.id)) return false;
        ids.add(raw.id);
    }
    return true;
}

/** Fail closed on catalog identity and duplicate IDs, then expose reviewed sources only. */
export function eligibleTimelineSources(value: unknown, expectedModelId: string): TimelineSource[] {
    if (!isTimelineSourceCatalogValid(value, expectedModelId) || !record(value) || !Array.isArray(value.sources)) return [];
    return value.sources.filter((source): source is TimelineSource => validSources([source]));
}

function validSourceRefs(value: unknown, sourceIds: ReadonlySet<string>): value is string[] {
    if (!Array.isArray(value) || value.length === 0) return false;
    const seen = new Set<string>();
    return value.every(id => {
        if (typeof id !== 'string' || !id.trim() || seen.has(id) || !sourceIds.has(id)) return false;
        seen.add(id);
        return true;
    });
}

function validPlaceRefs(value: unknown, placeIds: ReadonlySet<string>): value is string[] {
    if (!Array.isArray(value) || value.length === 0) return false;
    const seen = new Set<string>();
    return value.every(id => {
        if (typeof id !== 'string' || !id.trim() || seen.has(id) || !placeIds.has(id)) return false;
        seen.add(id);
        return true;
    });
}

function validMapRefs(value: unknown): value is string[] {
    if (value === undefined) return true;
    if (!Array.isArray(value)) return false;
    const ids = new Set<string>();
    return value.every(id => {
        if (typeof id !== 'string' || !id.trim() || ids.has(id) || !historyMaps.some(map => map.id === id)) return false;
        ids.add(id);
        return true;
    });
}

/** Fail closed on document identity or duplicate event IDs; filter unreviewed records. */
export function eligibleTimelineEvents(value: unknown, expectedModelId: string, placeIds: ReadonlySet<string>, sourceIds: ReadonlySet<string>): TimelineEvent[] {
    if (!record(value) || value.schema_version !== '2.0' || value.model_id !== expectedModelId || !Array.isArray(value.events)) return [];
    const ids = new Set<string>();
    for (const raw of value.events) {
        if (!record(raw) || typeof raw.id !== 'string' || !raw.id.trim()) continue;
        if (ids.has(raw.id)) return [];
        ids.add(raw.id);
    }
    return value.events.filter((raw): raw is TimelineEvent => {
        if (!record(raw)) return false;
        return typeof raw.id === 'string' && !!raw.id.trim() && validDate(raw.date) &&
            typeof raw.title === 'string' && !!raw.title.trim() &&
            typeof raw.summary === 'string' && !!raw.summary.trim() &&
            raw.review_status === 'reviewed' && raw.publication_status === 'approved' &&
            validSourceRefs(raw.source_refs, sourceIds) && validPlaceRefs(raw.place_refs, placeIds) && validMapRefs(raw.map_refs);
    }).sort((a, b) => a.date.localeCompare(b.date) || a.id.localeCompare(b.id));
}

export interface TimelineOptions {
    getCatalog: () => TimelineCatalog;
    subscribeCatalogChange: (listener: () => void) => () => void;
    subscribeModeChange: (listener: () => void) => () => void;
    canSelectMap: () => boolean;
    canExportEvidence: () => boolean;
    selectMap: (mapId: string) => boolean;
}

/** A portable reviewed-evidence package. It does not write to a Me.Mo.Ri.A profile. */
export function reviewedEvidenceExport(modelId: string, events: readonly TimelineEvent[], sources: readonly TimelineSource[]) {
    const sourceById = new Map(sources.map(source => [source.id, source]));
    const records = events.flatMap(event => {
        const eventSources = event.source_refs.map(id => sourceById.get(id));
        if (eventSources.some(source => !source)) return [];
        return [{
            id: event.id,
            date: event.date,
            title: event.title,
            summary: event.summary,
            place_refs: [...event.place_refs],
            map_refs: [...(event.map_refs ?? [])],
            review_status: event.review_status,
            publication_status: event.publication_status,
            sources: eventSources.map(source => ({
                id: source!.id,
                label: source!.label,
                citation: source!.citation,
                provenance: source!.provenance,
                url: source!.url,
                review_status: source!.review_status,
                publication_status: source!.publication_status,
            })),
        }];
    });
    return { schema_version: 'cdm-reviewed-evidence/1.0', model_id: modelId, records };
}

function downloadReviewedEvidence(modelId: string, events: readonly TimelineEvent[], sources: readonly TimelineSource[]) {
    const payload = reviewedEvidenceExport(modelId, events, sources);
    if (!payload.records.length) return false;
    const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement('a');
    anchor.href = url;
    anchor.download = 'evidenze-storiche-revisionate.json';
    document.body.append(anchor);
    anchor.click();
    anchor.remove();
    URL.revokeObjectURL(url);
    return true;
}

export function timelineEmptyMessage(value: unknown, expectedModelId: string, events: TimelineEvent[], reviewedSourceCount: number, sourceCatalogValid = true): string {
    if (!record(value) || value.schema_version !== '2.0' || !Array.isArray(value.events)) {
        return 'Timeline non disponibile: il documento non rispetta lo schema previsto.';
    }
    if (value.model_id !== expectedModelId) {
        return 'Timeline non disponibile: l’identità del modello non coincide con il catalogo attivo.';
    }
    if (!sourceCatalogValid) return 'Fonti non disponibili: catalogo con schema, identità o ID non validi.';
    if (value.events.length === 0) return 'Non sono stati inseriti eventi storici approvati.';
    if (reviewedSourceCount === 0) return 'Gli eventi presenti non sono mostrati perché non è disponibile alcuna fonte revisionata e approvata.';
    if (events.length === 0) return 'Gli eventi presenti non sono mostrati perché non revisionati, non approvati o incompleti.';
    return '';
}

export function visibleTimelineMapIds(mapRefs: readonly string[], canSelectMap: boolean): string[] {
    return canSelectMap ? [...mapRefs] : [];
}

export function renderTimeline(host: HTMLElement, events: TimelineEvent[], options: TimelineOptions, emptyMessage = 'Nessun evento storico approvato disponibile.', loadedSources: TimelineSource[] = []) {
    host.replaceChildren();
    if (!events.length) {
        host.textContent = emptyMessage;
        return;
    }
    let index = 0;
    const controls = document.createElement('div');
    controls.className = 'timeline-controls';
    const previous = document.createElement('button');
    previous.type = 'button';
    previous.textContent = 'Evento precedente';
    const range = document.createElement('input');
    range.type = 'range';
    range.min = '0';
    range.max = String(events.length - 1);
    range.step = '1';
    range.setAttribute('aria-label', 'Seleziona evento della timeline');
    const next = document.createElement('button');
    next.type = 'button';
    next.textContent = 'Evento successivo';
    const output = document.createElement('output');
    output.setAttribute('aria-live', 'polite');
    const exportButton = document.createElement('button');
    exportButton.type = 'button';
    exportButton.textContent = 'Esporta evidenze revisionate';
    exportButton.hidden = !options.canExportEvidence();
    exportButton.title = 'Scarica un pacchetto JSON locale. Non scrive nei profili Me.Mo.Ri.A.';
    const article = document.createElement('article');
    controls.append(previous, range, next, output, exportButton);
    host.append(controls, article);

    const update = () => {
        index = Math.max(0, Math.min(events.length - 1, index));
        range.value = String(index);
        output.textContent = `${index + 1} di ${events.length}`;
        const event = events[index]!;
        article.replaceChildren();
        const time = document.createElement('time');
        time.dateTime = event.date;
        time.textContent = event.date;
        const title = document.createElement('h4');
        title.textContent = event.title;
        const summary = document.createElement('p');
        summary.textContent = event.summary;
        const places = document.createElement('ul');
        const approvedPlaces = options.getCatalog().places;
        for (const placeId of event.place_refs) {
            const place = approvedPlaces.find(item => item.id === placeId);
            if (!place) continue;
            const item = document.createElement('li');
            item.textContent = `${place.label} — ${place.title}`;
            places.append(item);
        }
        const cards = document.createElement('ul');
        const visibleMapIds = visibleTimelineMapIds(event.map_refs ?? [], options.canSelectMap());
        if (visibleMapIds.length) {
            for (const mapId of visibleMapIds) {
                const map = historyMaps.find(item => item.id === mapId);
                if (!map) continue;
                const item = document.createElement('li');
                const card = document.createElement('button');
                card.type = 'button';
                card.textContent = `${map.id} — ${map.title} (carta non revisionata)`;
                card.addEventListener('click', () => {
                    if (!options.canSelectMap()) {
                        output.textContent = 'Le carte non revisionate sono disponibili solo in modalità Editor.';
                        return;
                    }
                    if (!options.selectMap(map.id)) output.textContent = 'Concludi o annulla la modifica in corso prima di cambiare carta.';
                });
                item.append(card);
                cards.append(item);
            }
        } else if ((event.map_refs ?? []).length) {
            const item = document.createElement('li');
            item.textContent = 'Sono associate carte non revisionate, visibili solo in modalità Editor.';
            cards.append(item);
        }
        const sources = document.createElement('ul');
        const sourceCatalog = loadedSources;
        for (const sourceId of event.source_refs) {
            const source = sourceCatalog.find(item => item.id === sourceId);
            if (!source) continue;
            const item = document.createElement('li');
            if (source.url) {
                const link = document.createElement('a');
                link.href = source.url;
                link.rel = 'noopener noreferrer';
                link.textContent = source.label;
                item.append(link);
            } else item.textContent = source.label;
            const provenance = document.createElement('span');
            provenance.textContent = ` — ${source.citation} · ${source.provenance}`;
            item.append(provenance);
            sources.append(item);
        }
        article.append(time, title, summary);
        if (places.childElementCount) article.append(places);
        if (cards.childElementCount) article.append(cards);
        if (sources.childElementCount) article.append(sources);
        previous.disabled = index === 0;
        next.disabled = index === events.length - 1;
    };
    previous.addEventListener('click', () => { index--; update(); });
    next.addEventListener('click', () => { index++; update(); });
    range.addEventListener('input', () => { index = Number(range.value); update(); });
    exportButton.addEventListener('click', () => {
        if (!options.canExportEvidence()) {
            exportButton.hidden = true;
            return;
        }
        exportButton.textContent = downloadReviewedEvidence(options.getCatalog().modelId, events, loadedSources)
            ? 'Pacchetto JSON scaricato' : 'Nessuna evidenza esportabile';
    });
    update();
}

export async function mountTimeline(host: HTMLElement, baseURL: string, options: TimelineOptions) {
    let data: unknown;
    let loaded = false;
    let loadFailed = false;
    let loadedSources: TimelineSource[] = [];
    let sourceCatalogValid = false;
    const render = () => {
        if (loadFailed) {
            renderTimeline(host, [], options, 'Timeline non caricata. Riprova quando il contenuto è disponibile.');
            return;
        }
        if (!loaded) {
            renderTimeline(host, [], options, 'Caricamento della timeline…');
            return;
        }
        const catalog = options.getCatalog();
        const events = eligibleTimelineEvents(data, catalog.modelId, new Set(catalog.places.map(place => place.id)), new Set(loadedSources.map(source => source.id)));
        renderTimeline(host, events, options, timelineEmptyMessage(data, catalog.modelId, events, loadedSources.length, sourceCatalogValid), loadedSources);
    };
    options.subscribeCatalogChange(render);
    options.subscribeModeChange(render);
    render();
    try {
        const [timelineResponse, sourcesResponse] = await Promise.all([
            fetch(`${baseURL}content/timeline.json`),
            fetch(`${baseURL}content/sources.json`),
        ]);
        if (!timelineResponse.ok || !sourcesResponse.ok) throw new Error('content unavailable');
        const [timelineData, sourceData] = await Promise.all([timelineResponse.json(), sourcesResponse.json()]);
        data = timelineData;
        const modelId = options.getCatalog().modelId;
        sourceCatalogValid = isTimelineSourceCatalogValid(sourceData, modelId);
        loadedSources = eligibleTimelineSources(sourceData, modelId);
        loaded = true;
        render();
    } catch {
        loadFailed = true;
        render();
    }
}
