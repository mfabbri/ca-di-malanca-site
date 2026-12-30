import { catalogSeed } from './catalogSeed';

// Editorial data is independent from spatial review and browser edits.
export interface PlaceContent {
    poi_id: string;
    review_status: 'unreviewed' | 'reviewed';
    summary: string;
    source_refs: string[];
    source_note: string;
    photos: { asset_id: string; caption: string; source_ref: string }[];
    person_refs: string[];
    event_refs: string[];
}

const sourceNotes = {
    purocielo: { id: 'site-archive-purocielo', label: 'Sito Ca’ di Malanca', citation: '“La 36ma Brigata Garibaldi e la Battaglia di Purocielo”', provenance: 'Copia dell’archivio locale del sito precedente, acquisita entro il 2024.' },
    trail: { id: 'site-archive-partisan-trail', label: 'Sito Ca’ di Malanca', citation: '“Il sentiero dei partigiani: un sentiero per ricordare”', provenance: 'Copia dell’archivio locale del sito precedente, acquisita entro il 2024.' },
    museum: { id: 'site-archive-museum', label: 'Sito Ca’ di Malanca', citation: 'Pagina “Museo”', provenance: 'Copia dell’archivio locale del sito precedente, acquisita entro il 2024.' },
};
const sourceNote = (...sources: typeof sourceNotes[keyof typeof sourceNotes][]) =>
    sources.map(source => `${source.label}, ${source.citation} (${source.provenance})`).join(' ');

const placeCaptions: Record<string, Pick<PlaceContent, 'summary' | 'source_refs' | 'source_note'>> = {
    'Cà di Malanca': {
        summary: 'Casa ottocentesca e sede del Centro di Documentazione della Resistenza. Nella ricostruzione della battaglia, da qui partì l’attacco partigiano del 10 ottobre 1944.',
        source_refs: [sourceNotes.museum.id, sourceNotes.purocielo.id],
        source_note: sourceNote(sourceNotes.museum, sourceNotes.purocielo),
    },
    'Cà di Gostino': {
        summary: 'Qui aveva sede il comando partigiano. All’alba dell’11 ottobre 1944 la casa fu attaccata dalle forze tedesche provenienti da Purocielo.',
        source_refs: [sourceNotes.purocielo.id],
        source_note: sourceNote(sourceNotes.purocielo),
    },
    'Cà di Monte Colombo': {
        summary: 'Nell’area di Monte Colombo le squadre partigiane difesero le posizioni, contribuendo al passaggio di molti combattenti attraverso il Rio di Cò verso Poggio Termine.',
        source_refs: [sourceNotes.purocielo.id],
        source_note: sourceNote(sourceNotes.purocielo),
    },
    'Poggio Termine di Sopra': {
        summary: 'I partigiani in ritirata raggiunsero Poggio Termine l’11 ottobre; la pagina segnala qui la presenza dell’infermeria. Il crinale fu poi difeso dagli attacchi del giorno successivo.',
        source_refs: [sourceNotes.purocielo.id],
        source_note: sourceNote(sourceNotes.purocielo),
    },
    'Torre di Calamello': {
        summary: 'Le postazioni sul crinale della Torre di Calamello contribuirono alla difesa partigiana del 12 ottobre 1944.',
        source_refs: [sourceNotes.purocielo.id],
        source_note: sourceNote(sourceNotes.purocielo),
    },
    Purocielo: {
        summary: 'La chiesa di Purocielo è indicata come accesso al Sentiero dei partigiani e come riferimento nella parte bassa della valle durante la battaglia.',
        source_refs: [sourceNotes.purocielo.id, sourceNotes.trail.id],
        source_note: sourceNote(sourceNotes.purocielo, sourceNotes.trail),
    },
    'Cà di Marcone': {
        summary: 'Il sito la colloca lungo il percorso tra Cà di Gostino e il crinale di Monte Colombo; un sentiero secondario passa poco sopra questa casa.',
        source_refs: [sourceNotes.purocielo.id, sourceNotes.trail.id],
        source_note: sourceNote(sourceNotes.purocielo, sourceNotes.trail),
    },
};

export function reviewedPlaceCaption(title: string) {
    return placeCaptions[title];
}

export const editorialCatalog = {
    schema_version: '1.0',
    model_id: catalogSeed.model_id,
    sources: Object.values(sourceNotes),
    places: (catalogSeed.points as Array<{id:string;title:string}>).map((p): PlaceContent => {
        const caption = placeCaptions[p.title];
        return {
            poi_id: p.id,
            review_status: caption ? 'reviewed' : 'unreviewed',
            summary: caption?.summary ?? '',
            source_refs: caption?.source_refs ?? [],
            source_note: caption?.source_note ?? '',
            photos: [], person_refs: [], event_refs: [],
        };
    })
};

export function renderPlaceCard(host: HTMLElement, point?: {id:string; label:string; title:string; position_status:string}) {
    host.replaceChildren();
    const add = (tag: string, text: string, className = '') => {
        const node = document.createElement(tag); node.textContent = text;
        if (className) node.className = className;
        host.append(node);
    };
    if (!point) {
        add('h2', 'Scopri le località');
        add('p', 'Seleziona un numero sul plastico o una località nell’elenco.');
        return;
    }
    const entry = editorialCatalog.places.find(p => p.poi_id === point.id) ?? (() => {
        const caption = placeCaptions[point.title];
        return caption ? {
            poi_id: point.id,
            review_status: 'reviewed' as const,
            ...caption,
            photos: [],
            person_refs: [],
            event_refs: [],
        } : undefined;
    })();
    add('div', 'LOCALITÀ ' + point.label, 'eyebrow');
    add('h2', point.title);
    if (point.position_status !== 'reviewed') add('p', 'Posizione indicativa sul plastico.', 'note');
    add('h3', 'Il luogo');
    add('p', entry?.review_status === 'reviewed' && entry.source_refs.length && entry.summary.trim() ? entry.summary : 'Scheda storica in preparazione.');
    if (entry?.review_status === 'reviewed' && entry.source_note) add('small', `Fonte: ${entry.source_note}`, 'note');
    add('h3', 'Fotografie e documenti');
    const media = document.createElement('div'); host.append(media);
    void renderMedia(media, point.id);
    const relations = document.createElement('div'); host.append(relations);
    void renderRelations(relations, point.id);
}

interface MediaAsset {
    id: string; poi_ids: string[]; kind: 'model_photo' | 'historical_photo' | 'contemporary_photo' | 'pdf';
    path: string; caption: string; source_ref: string; author: string | null; date: string | null;
    rights: string; review_status: string; local_preview?: boolean;
}
let mediaPromise: Promise<MediaAsset[]> | undefined;
function loadMedia(): Promise<MediaAsset[]> {
    return mediaPromise ??= fetch(import.meta.env.BASE_URL + 'content/media.json').then(async response => {
        if (!response.ok) throw new Error('Catalogo non disponibile');
        const data = await response.json();
        if (data.schema_version !== '1.0' || data.model_id !== catalogSeed.model_id || !Array.isArray(data.assets)) throw new Error('Catalogo non valido');
        return data.assets.filter((a: MediaAsset) => a && typeof a.id === 'string' && Array.isArray(a.poi_ids) && typeof a.caption === 'string' && typeof a.source_ref === 'string' && a.source_ref.trim() && typeof a.path === 'string' && /^(census|media)\/[a-zA-Z0-9_-]+\.(webp|jpg|jpeg|png|pdf)$/.test(a.path) && (a.kind === 'pdf' ? a.path.endsWith('.pdf') : ['model_photo','historical_photo','contemporary_photo'].includes(a.kind) && !a.path.endsWith('.pdf')));
    });
}
async function renderMedia(host: HTMLElement, id: string) {
    host.textContent = 'Caricamento contenuti…';
    try {
        const items = (await loadMedia()).filter(a => a.poi_ids.includes(id) && ((a.review_status === 'reviewed' && a.rights === 'cleared') || (a.kind === 'model_photo' && a.local_preview === true && ['localhost','127.0.0.1'].includes(location.hostname))));
        if (!host.isConnected) return;
        host.replaceChildren();
        if (!items.length) { host.textContent = 'Contenuti in preparazione.'; return; }
        let index = 0;
        const draw = () => {
            host.replaceChildren();
            const a = items[index];
            const url = import.meta.env.BASE_URL + a.path;
            const caption = document.createElement('p'); caption.className = 'note';
            caption.textContent = `${a.caption} · ${a.source_ref} · Autore: ${a.author || 'non registrato'} · Data: ${a.date || 'non registrata'} · Diritti: ${a.rights === 'cleared' ? 'verificati' : 'da verificare'}`;
            if (a.kind === 'pdf') {
                const link = document.createElement('a'); link.href = url; link.target = '_blank'; link.rel = 'noopener noreferrer'; link.textContent = 'Consulta PDF'; host.append(link);
            } else {
                const button = document.createElement('button'); button.className = 'media-photo'; button.title = 'Ingrandisci fotografia';
                const img = document.createElement('img'); img.src = url; img.alt = a.caption; img.loading = 'lazy'; button.append(img); host.append(button);
                img.addEventListener('error', () => { button.disabled = true; button.textContent = 'Fotografia non disponibile'; });
                button.onclick = () => {
                    const dialog = document.createElement('dialog'); dialog.className = 'media-dialog';
                    const close = document.createElement('button'); close.textContent = 'Chiudi ×'; close.onclick = () => dialog.close();
                    const full = document.createElement('img'); full.src = url; full.alt = a.caption;
                    const note = caption.cloneNode(true); dialog.append(close, full, note); document.body.append(dialog);
                    dialog.addEventListener('close', () => dialog.remove(), {once:true}); dialog.showModal();
                };
            }
            const kind = document.createElement('p'); kind.className = 'note'; kind.textContent = ({model_photo:'Fotografia del plastico',historical_photo:'Fotografia storica',contemporary_photo:'Fotografia contemporanea',pdf:'Documento PDF'})[a.kind] + (a.review_status !== 'reviewed' ? ' — riferimento non revisionato' : '');
            host.append(kind, caption);
            if (items.length > 1) {
                const nav = document.createElement('div'); nav.className = 'media-nav';
                const prev = document.createElement('button'); prev.textContent = '‹'; prev.setAttribute('aria-label','Precedente'); prev.onclick = () => {index=(index+items.length-1)%items.length;draw();};
                const next = document.createElement('button'); next.textContent = '›'; next.setAttribute('aria-label','Successiva'); next.onclick = () => {index=(index+1)%items.length;draw();};
                const count = document.createElement('span'); count.textContent = `${index+1}/${items.length}`; nav.append(prev,count,next); host.append(nav);
            }
        }; draw();
    } catch { if (host.isConnected) host.textContent = 'Catalogo multimediale non disponibile.'; }
}


// Only explicitly approved, sourced records and links are eligible for display.
type HistoricalNode = {id:string; kind:'person'|'event'|'document'|'place'; title:string; summary:string; review_status:string; publication_status:string; source_refs:string[]; poi_id?:string};
type HistoricalLink = {from:string; to:string; label:string; review_status:string; publication_status:string; source_refs:string[]};
function approved(v: {review_status:string; publication_status:string; source_refs:string[]}) {
    return v.review_status === 'reviewed' && v.publication_status === 'approved' && Array.isArray(v.source_refs) && v.source_refs.length > 0 && v.source_refs.every(s=>typeof s==='string' && s.trim());
}
async function renderRelations(host:HTMLElement, poiId:string) {
    try {
        const response = await fetch(import.meta.env.BASE_URL+'content/relations.json');
        if (!response.ok) throw new Error('HTTP');
        const data = await response.json();
        if (data.schema_version !== '1.0' || data.model_id !== catalogSeed.model_id || !Array.isArray(data.nodes) || !Array.isArray(data.links)) throw new Error('schema');
        const nodes = new Map<string,HistoricalNode>();
        for (const p of catalogSeed.points as Array<{id:string;title:string}>) nodes.set(p.id,{id:p.id,kind:'place',title:p.title,summary:'',review_status:'unreviewed',publication_status:'unapproved',source_refs:[],poi_id:p.id});
        for (const n of data.nodes as HistoricalNode[]) {
            if (!n || typeof n.id !== 'string' || !n.id.trim() || nodes.has(n.id) || !['person','event','document'].includes(n.kind) || typeof n.title !== 'string' || typeof n.summary !== 'string' || !approved(n)) continue;
            nodes.set(n.id,n);
        }
        const links = (data.links as HistoricalLink[]).filter(l=>l && typeof l.label==='string' && nodes.has(l.from) && nodes.has(l.to) && l.from!==l.to && approved(l));
        if (!host.isConnected) return;
        const draw = (id:string) => {
            host.replaceChildren();
            const add = (tag:string, value:string) => {const e=document.createElement(tag);e.textContent=value;host.append(e);return e;};
            const n=nodes.get(id); if(!n)return;
            if(id!==poiId){const back=document.createElement('button');back.textContent='Torna alla località';back.onclick=()=>draw(poiId);host.append(back);add('h2',n.title);add('p',n.summary);for(const ref of n.source_refs)add('p',ref).className='note';}
            for(const [kind,title] of [['person','Persone'],['event','Eventi'],['document','Fonti documentali'],['place','Località collegate']]) {
                add('h3',title);
                const related=links.filter(l=>l.from===id || l.to===id).map(l=>({l,n:nodes.get(l.from===id?l.to:l.from)!})).filter(x=>x.n.kind===kind);
                if(!related.length){add('p','Contenuti in preparazione.').className='note';continue;}
                for(const item of related){const b=document.createElement('button');b.textContent=item.n.title+' — '+item.l.label;b.onclick=()=>{if(item.n.kind==='place'){const marker=Array.from(document.querySelectorAll<HTMLButtonElement>('.poi-marker')).find(m=>m.title===item.n.title);if(marker)marker.click();else draw(item.n.id);}else draw(item.n.id);};host.append(b);for(const ref of item.l.source_refs)add('p',ref).className='note';}
            }
        };draw(poiId);
    } catch {if(host.isConnected)host.textContent='Catalogo delle relazioni non disponibile.';}
}
