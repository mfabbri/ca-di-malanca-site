import { catalogSeed } from './catalogSeed.ts';
import { eligibleVisitorPoints } from './catalogPolicy.ts';

export interface TimelineSource {
    id: string;
    label: string;
    url?: string;
}

export interface TimelineEvent {
    id: string;
    date: string;
    title: string;
    summary: string;
    review_status: string;
    publication_status: string;
    source_refs: TimelineSource[];
    place_refs: string[];
}

interface PlaceRecord {
    id: string;
    label: string;
    title: string;
    position_status: string;
    review_status: string;
    publication_status?: string;
    source_refs: string[];
}

const approvedPlaces = eligibleVisitorPoints(catalogSeed.points as unknown as PlaceRecord[]);
const approvedPlaceIds = new Set(approvedPlaces.map(place => place.id));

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
            typeof source.label !== 'string' || !source.label.trim()) return false;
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

function validPlaceRefs(value: unknown, placeIds: ReadonlySet<string>): value is string[] {
    if (!Array.isArray(value) || value.length === 0) return false;
    const seen = new Set<string>();
    return value.every(id => {
        if (typeof id !== 'string' || !id.trim() || seen.has(id) || !placeIds.has(id)) return false;
        seen.add(id);
        return true;
    });
}

/** Fail closed on document identity or duplicate event IDs; filter unreviewed records. */
export function eligibleTimelineEvents(value: unknown, expectedModelId: string, placeIds: ReadonlySet<string>): TimelineEvent[] {
    if (!record(value) || value.schema_version !== '1.0' || value.model_id !== expectedModelId || !Array.isArray(value.events)) return [];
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
            validSources(raw.source_refs) && validPlaceRefs(raw.place_refs, placeIds);
    }).sort((a, b) => a.date.localeCompare(b.date) || a.id.localeCompare(b.id));
}

export function renderTimeline(host: HTMLElement, events: TimelineEvent[]) {
    host.replaceChildren();
    if (!events.length) {
        host.textContent = 'Nessun evento storico approvato con fonti e località revisionate disponibile.';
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
    const article = document.createElement('article');
    controls.append(previous, range, next, output);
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
        for (const placeId of event.place_refs) {
            const place = approvedPlaces.find(item => item.id === placeId);
            if (!place) continue;
            const item = document.createElement('li');
            item.textContent = `${place.label} — ${place.title}`;
            places.append(item);
        }
        const sources = document.createElement('ul');
        for (const source of event.source_refs) {
            const item = document.createElement('li');
            if (source.url) {
                const link = document.createElement('a');
                link.href = source.url;
                link.rel = 'noopener noreferrer';
                link.textContent = source.label;
                item.append(link);
            } else item.textContent = source.label;
            sources.append(item);
        }
        article.append(time, title, summary, places, sources);
        previous.disabled = index === 0;
        next.disabled = index === events.length - 1;
    };
    previous.addEventListener('click', () => { index--; update(); });
    next.addEventListener('click', () => { index++; update(); });
    range.addEventListener('input', () => { index = Number(range.value); update(); });
    update();
}

export async function mountTimeline(host: HTMLElement, baseURL: string) {
    try {
        const response = await fetch(`${baseURL}content/timeline.json`);
        if (!response.ok) throw new Error(String(response.status));
        const data = await response.json();
        renderTimeline(host, eligibleTimelineEvents(data, catalogSeed.model_id, approvedPlaceIds));
    } catch {
        renderTimeline(host, []);
    }
}
