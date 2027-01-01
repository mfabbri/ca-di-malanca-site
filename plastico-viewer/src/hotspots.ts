import { catalogSeed } from './catalogSeed';
import { editorPlaceSummary, renderPlaceCard, setPlaceSpatialIdentity } from './placeContent';
import { eligibleVisitorPoints } from './catalogPolicy';
import * as THREE from 'three';

type XYZ = [number, number, number];

interface POI {
    id: string;
    label: string;
    title: string;
    description: string;
    position: XYZ;
    position_status: 'unreviewed' | 'reviewed';
    position_origin?: 'manual_reference' | 'manual' | 'map_derived' | 'legacy_derived_or_uncertain';
    review_status: 'unreviewed' | 'reviewed';
    publication_status?: 'draft' | 'approved';
    source_refs: string[];
}

interface Catalog {
    schema_version: string;
    model_id: string;
    coordinate_system: string;
    units: string;
    points: POI[];
}

const STORAGE_KEY = 'camalanca-poi-v08-v1';
const MODEL_ID = 'camalanca-plastico-v08';
const PLACES = ['Cà di Malanca','Cà di Monte Colombo','Piano di Sopra','Poggio Termine di Sopra','Cà di Gostino','Cà di Marcone','Torniolo','Scamigna','Cannova','S. Maria di Gorgognana','Torre di Calamello','Purocielo'];
const PHOTOS: Record<string, string> = {'2':'2','3':'3','4':'4','5':'5-10','6':'3-6','7':'7','8':'4-8','10':'5-10','11':'11','12':'12'};

function validateCatalog(data: Catalog): POI[] {
    if (
        data.schema_version !== '1.0' ||
        data.model_id !== MODEL_ID ||
        data.coordinate_system !== 'gltf_y_up' ||
        data.units !== 'meters' ||
        !Array.isArray(data.points)
    ) {
        throw new Error('Catalogo incompatibile');
    }

    const ids = new Set<string>();

    for (const p of data.points) {
        if (
            typeof p.id !== 'string' ||
            !p.id ||
            ids.has(p.id) ||
            typeof p.label !== 'string' ||
            typeof p.title !== 'string' ||
            typeof p.description !== 'string' ||
            !Array.isArray(p.position) ||
            p.position.length !== 3 ||
            !p.position.every(Number.isFinite) ||
            !['unreviewed','reviewed'].includes(p.position_status) ||
            (p.position_origin !== undefined && !['manual_reference','manual','map_derived','legacy_derived_or_uncertain'].includes(p.position_origin)) ||
            !['unreviewed','reviewed'].includes(p.review_status) ||
            (p.publication_status !== undefined && !['draft','approved'].includes(p.publication_status)) ||
            !Array.isArray(p.source_refs) ||
            !p.source_refs.every(s => typeof s === 'string')
        ) {
            throw new Error('POI non valido');
        }

        ids.add(p.id);
    }

    return data.points;
}

export function createHotspots(
    viewport: HTMLElement,
    sidebar: HTMLElement
) {
    let points: POI[] = validateCatalog(structuredClone(catalogSeed) as unknown as Catalog);
    let seed = structuredClone(points);
    setPlaceSpatialIdentity(seed);
    const timelineCatalogListeners = new Set<() => void>();
    function migrate(items: POI[]) { return items.map(p => { const original = seed.find(q => q.id === p.id); return {...p, position_origin: p.position_origin ?? (original && original.label === p.label && original.position.every((v,i)=>v===p.position[i]) ? original.position_origin : 'legacy_derived_or_uncertain')}; }); }
    let selectedId: string | null = null;
    let pending: XYZ | null = null;
    let moving = false;
    let storageError = '';
    function visitorPoints() { return eligibleVisitorPoints(seed); }
    function shownPoints() { return mode.value === 'visitor' ? visitorPoints() : points; }
    function timelineCatalog() {
        return { modelId: MODEL_ID, places: visitorPoints().map(({ id, label, title }) => ({ id, label, title })) };
    }
    function onTimelineCatalogChange(listener: () => void) {
        timelineCatalogListeners.add(listener);
        return () => timelineCatalogListeners.delete(listener);
    }
    function onModeChange(listener: () => void) {
        mode.addEventListener('change', listener);
        return () => mode.removeEventListener('change', listener);
    }

    try {
        const saved = localStorage.getItem(STORAGE_KEY);

        if (saved) {
            const local = migrate(validateCatalog(JSON.parse(saved)));
            points = [...local, ...seed.filter(p => !local.some(q => q.id === p.id || q.label === p.label))];
        }
    } catch (error) {
        storageError = String(error);
    }

    const layer = document.createElement('div');
    layer.className = 'poi-layer';
    viewport.appendChild(layer);

    const panel = document.createElement('section');
    panel.className = 'poi-panel';

    panel.innerHTML = `
        <h3>Punti di interesse</h3>

        <label class="check">
            <input id="poi-visible" type="checkbox" checked>
            Mostra hotspot
        </label>

        <label class="check" id="poi-occlusion-control"><input id="poi-occlusion" type="checkbox"> Nascondi punti dietro il rilievo (sperimentale)</label>
        <label>Modalita</label>
        <select id="poi-mode">
            <option value="visitor">Visitatore</option>
            <option value="editor">Editor</option>
            <option value="census">Censimento</option>
        </select>

        <div id="poi-census" hidden>
            <h3>Censimento località</h3>
            <p id="census-progress"></p><progress id="census-bar" max="12" value="0"></progress>
            <div id="census-list"></div>
            <p id="census-instruction"></p>
            <p><a href="${import.meta.env.BASE_URL}census/legend.webp" target="_blank" rel="noopener">Legenda originale</a> · <a href="${import.meta.env.BASE_URL}census/map.webp" target="_blank" rel="noopener">Mappa originale</a></p>
            <a id="census-photo-link" target="_blank" rel="noopener" hidden><img id="census-photo" alt="Fotografia del plastico"></a>
            <button id="census-next">Prossima località mancante</button>
            <button id="census-save" disabled>Conferma posizione candidata</button>
            <button id="census-cancel">Annulla acquisizione</button>
            <button id="census-review">Conferma revisione spaziale</button><button id="census-export">Esporta JSON</button>
        </div>
        <div id="visitor-card" aria-live="polite"></div>
        <button id="poi-back-model" type="button" hidden>Torna al plastico</button>
        <div id="poi-list"></div>

        <div id="poi-detail" hidden>
            <h2 id="poi-detail-title"></h2>
            <p id="poi-detail-description"></p>
            <small id="poi-detail-status"></small>
        </div>

        <div id="poi-actions" hidden><button id="poi-save">Salva punto</button><button id="poi-export">Esporta JSON</button></div>
        <div id="poi-editor" hidden>
            <p>Doppio clic sul terreno per scegliere
               la posizione di un nuovo punto.</p>

            <button id="poi-new">Nuovo punto</button>

            <label>Numero o codice</label>
            <input id="poi-label" maxlength="12">

            <label>Titolo</label>
            <input id="poi-title">

            <label>Descrizione</label>
            <textarea id="poi-description" rows="5"></textarea>

            <pre id="poi-position">Nessuna posizione</pre>

            <button id="poi-move">Sposta punto</button>
            <button id="poi-delete">Elimina punto</button>

            <button id="poi-import">Importa JSON</button>

            <input id="poi-file" type="file"
                   accept=".json,application/json" hidden>
        </div>

        <p id="poi-message" role="status"></p>
    `;

    sidebar.prepend(panel);

    function get<T extends HTMLElement>(id: string): T {
        return panel.querySelector<T>('#' + id)!;
    }

    const mode = get<HTMLSelectElement>('poi-mode');
    const visible = get<HTMLInputElement>('poi-visible');
    const label = get<HTMLInputElement>('poi-label');
    const title = get<HTMLInputElement>('poi-title');
    const description =
        get<HTMLTextAreaElement>('poi-description');

    const message = get('poi-message');
    const positionText = get('poi-position');
    const file = get<HTMLInputElement>('poi-file');

    const buttons = new Map<string, HTMLButtonElement>();

    function catalog(): Catalog {
        return {
            schema_version: '1.0',
            model_id: MODEL_ID,
            coordinate_system: 'gltf_y_up',
            units: 'meters',
            points
        };
    }

    function persist() {
        try {
            localStorage.setItem(
                STORAGE_KEY,
                JSON.stringify(catalog())
            );
            return true;
        } catch (error) {
            message.textContent =
                'Salvataggio locale fallito: ' + String(error);
            return false;
        }
    }

    function showPosition() {
        positionText.textContent = pending
            ? pending.map((v, i) =>
                ['X', 'Y', 'Z'][i] + ': ' +
                v.toFixed(5) + ' m'
            ).join('\n')
            : 'Nessuna posizione';
    }

    function mobileVisitor() {
        return mode.value === 'visitor' && document.documentElement.classList.contains('embedded-mode') && window.innerWidth <= 760;
    }
    get('poi-back-model').addEventListener('click', () => viewport.scrollIntoView({block:'start', behavior:'instant'}));

    function select(id: string, userInitiated = false) {
        const p = shownPoints().find(item => item.id === id);
        if (!p) return;

        selectedId = id;
        pending = [...p.position];
        moving = false;

        label.value = p.label;
        title.value = p.title;
        description.value = p.description;

        get('poi-detail').hidden = false;

        get('poi-detail-title').textContent =
            p.label + ' - ' + p.title;

        const detailDescription = get('poi-detail-description');
        const detailStatus = get('poi-detail-status');
        detailDescription.textContent = p.description || 'Caricamento riepilogo editoriale…';
        detailStatus.textContent = p.description.trim()
            ? 'Descrizione locale dell’Editor; contenuto da revisionare.'
            : 'Riepilogo editoriale e fonti separati dalla descrizione locale.';
        if (!p.description.trim()) {
            const requestedId = p.id;
            void editorPlaceSummary(p.id).then(content => {
                if (selectedId !== requestedId || mode.value !== 'editor' || description.value.trim()) return;
                detailDescription.textContent = content?.summary ?? 'Descrizione da inserire';
                detailStatus.textContent = content ? 'Fonte: ' + content.sourceNote : 'Contenuto da revisionare';
            });
        }

        renderPlaceCard(get('visitor-card'), p, mode.value);
        showPosition();
        refresh();
        get('poi-back-model').hidden = false;
        if (userInitiated && mobileVisitor()) {
            const card = get('visitor-card');
            const rect = card.getBoundingClientRect();
            if (rect.top < 0 || rect.top + 100 > window.innerHeight) {
                card.scrollIntoView({block:'start', behavior:'instant'});
            }
        }
    }

    function clear() {
        selectedId = null;
        get('poi-back-model').hidden = true;
        pending = null;
        moving = false;

        label.value = '';
        title.value = '';
        description.value = '';

        get('poi-detail').hidden = true;
        renderPlaceCard(get('visitor-card'), undefined, mode.value);

        showPosition();
        refresh();
    }

    let censusLabel = '';
    let censusPending: XYZ | null = null;
    let candidateOrigin: POI['position_origin'] = 'manual';
    function censusRefresh() {
        const list = get('census-list');
        list.replaceChildren();
        let count = 0;
        PLACES.forEach((name, i) => {
            const code = String(i + 1);
            const matches = points.filter(p => p.label === code);
            if (matches.length === 1) count++;
            const b = document.createElement('button');
            b.textContent = code + ' — ' + name + (matches.length === 1 ? (matches[0]?.position_status === 'reviewed' ? ' ✓ revisionata' : ' ✓ candidata') : matches.length > 1 ? ' ! duplicato' : ' ○');
            b.classList.toggle('census-selected', censusLabel === code);
            b.onclick = () => { censusLabel = code; censusPending = null; censusRefresh(); };
            list.appendChild(b);
        });
        get('census-progress').textContent = count + ' / 12 posizionate; ' + points.filter(p=>PLACES[Number(p.label)-1] && p.position_status==='reviewed').length + ' revisionate';
        get<HTMLProgressElement>('census-bar').value = count;
        const matches = points.filter(p => p.label === censusLabel);
        get('census-instruction').textContent = !censusLabel ? 'Seleziona una località.' : matches.length > 1 ? 'Duplicato: correggere in Editor.' : censusPending ? 'Coordinate candidate: ' + censusPending.map(v => v.toFixed(5)).join(', ') + ' m. Conferma per salvare.' : 'Disattiva la modalità misurazione e fai doppio clic sul terreno per ' + PLACES[Number(censusLabel)-1] + (matches.length ? ' (riposizionamento)' : '');
        get<HTMLButtonElement>('census-save').disabled = !censusPending || matches.length > 1;
        get<HTMLButtonElement>('census-review').disabled = !!storageError || !!censusPending || matches.length !== 1 || matches[0]?.position_status === 'reviewed';
        const photo = PHOTOS[censusLabel];
        const link = get<HTMLAnchorElement>('census-photo-link');
        link.hidden = !photo;
        if (photo) { link.href = import.meta.env.BASE_URL + 'census/' + photo + '.webp'; get<HTMLImageElement>('census-photo').src = link.href; }
    }
    get('census-next').onclick = () => { censusLabel = PLACES.map((_,i)=>String(i+1)).find(code=>!points.some(p=>p.label===code)) ?? ''; censusPending = null; censusRefresh(); };
    get('census-cancel').onclick = () => { censusPending = null; censusRefresh(); };
    get('census-export').onclick = () => get('poi-export').click();
    get('census-save').onclick = () => {
        if (!censusPending || !censusLabel || storageError) { message.textContent = 'Catalogo non disponibile o posizione mancante'; return; }
        const matches = points.filter(p=>p.label===censusLabel);
        if (matches.length > 1) return;
        const existing = matches[0];
        const next: POI = {id: existing?.id ?? crypto.randomUUID(), label:censusLabel, title:existing?.title ?? PLACES[Number(censusLabel)-1]!, description:existing?.description ?? '', position:[...censusPending], position_origin:candidateOrigin, position_status:'unreviewed', review_status:'unreviewed', source_refs:existing?.source_refs ?? []};
        const before = points;
        points = existing ? points.map(p=>p.id===existing.id?next:p) : [...points,next];
        if (!persist()) { points = before; return; }
        censusPending = null;
        select(next.id);
        message.textContent = 'Posizione candidata salvata: ' + next.label;
    };
    get('census-review').onclick = () => {
        const p = points.find(q=>q.label===censusLabel);
        if (!p || storageError || censusPending || points.filter(q=>q.label===censusLabel).length!==1) return;
        if (!confirm('Confermi la posizione sul plastico dopo verifica visiva? Non valida il contenuto storico.')) return;
        const before=points; points=points.map(q=>q.id===p.id?{...q,position_status:'reviewed'}:q);
        if(!persist()){points=before;return;} refresh(); message.textContent='Posizione revisionata: '+p.label;
    };
    function refresh() {
        censusRefresh();
        layer.replaceChildren(leaderCanvas);
        buttons.clear();

        const list = get('poi-list');
        list.replaceChildren();

        const visiblePoints = [...shownPoints()].sort((a,b)=>a.label.localeCompare(b.label, 'it', {numeric:true}));
        get('poi-message').textContent = mode.value === 'visitor' && visiblePoints.length === 0 ? 'Nessun punto approvato e revisionato disponibile.' : '';
        for (const p of visiblePoints) {
            const button = document.createElement('button');
            button.className = 'poi-marker';
            button.textContent = p.label;
            button.title = p.title;
            button.setAttribute('aria-label', p.title);

            if (p.id === selectedId) {
                button.classList.add('selected');
            }

            button.addEventListener('click', event => {
                event.stopPropagation();
                select(p.id, true);
            });

            layer.appendChild(button);
            buttons.set(p.id, button);

            const entry = document.createElement('button');
            entry.textContent = p.label + ' - ' + p.title;
            entry.addEventListener('click', () => select(p.id, true));

            list.appendChild(entry);
        }
    }

    // The local-only Vite config serves the original catalog outside this repository.
    // Preserve browser edits by UUID/label when adding the private baseline.
    void fetch(import.meta.env.BASE_URL + 'content/catalog.local.json')
        .then(async response => {
            if (!response.ok) return;
            const incoming = validateCatalog(await response.json() as Catalog);
            if (incoming.length === 0) return;
            const localPoints = points;
            seed = structuredClone(incoming);
            setPlaceSpatialIdentity(seed);
            points = incoming.map(original => {
                const saved = localPoints.find(point => point.id === original.id || point.label === original.label);
                return saved ? {...original, ...saved, id: original.id} : original;
            });
            points.push(...localPoints.filter(point => !points.some(item => item.id === point.id || item.label === point.label)));
            if (mode.value === 'visitor' && !new URLSearchParams(window.location.search).has('embed')) {
                mode.value = 'editor';
            }
            censusRefresh();
            refresh();
            for (const listener of timelineCatalogListeners) listener();
            mode.dispatchEvent(new Event('change'));
        })
        .catch(() => { /* Private local catalog is optional outside local development. */ });

    mode.addEventListener('change', () => {
        get('poi-editor').hidden = mode.value !== 'editor';
        get('poi-actions').hidden = mode.value !== 'editor';
        get('poi-census').hidden = mode.value !== 'census';
        get('poi-list').hidden = mode.value === 'census';
        censusPending = null;
        censusRefresh();
        moving = false;
        if (mode.value === 'visitor') {
            if (selectedId && !visitorPoints().some(p => p.id === selectedId)) clear();
            get<HTMLInputElement>('poi-occlusion').checked = false;
        }
        const selected = mode.value === 'visitor'
            ? visitorPoints().find(p => p.id === selectedId)
            : points.find(p => p.id === selectedId);
        renderPlaceCard(get('visitor-card'), selected, mode.value);
        refresh();
    });

    get('poi-new').addEventListener('click', () => {
        clear();
        message.textContent =
            'Doppio clic sul terreno per il nuovo punto';
    });

    get('poi-save').addEventListener('click', () => {
        if (storageError || !pending || !label.value.trim()) {
            message.textContent =
                'Inserire numero e posizione';
            return;
        }

        const existing = points.find(
            p => p.id === selectedId
        );

        const p: POI = {
            id: existing?.id ?? crypto.randomUUID(),
            label: label.value.trim(),
            title: title.value.trim() || 'Da identificare',
            description: description.value.trim(),
            position: [...pending],
            position_origin: existing && existing.label===label.value.trim() && existing.position.every((v,i)=>v===pending![i]) ? existing.position_origin : 'manual',
            position_status: existing && existing.label===label.value.trim() && existing.position.every((v,i)=>v===pending![i]) ? existing.position_status : 'unreviewed',
            review_status: 'unreviewed',
            source_refs: existing?.source_refs ?? []
        };

        const before = [...points];
        if (existing) {
            points = points.map(
                item => item.id === p.id ? p : item
            );
        } else {
            points.push(p);
        }

        const saved = persist();
        if (!saved) {points=before;return;}
        select(p.id);

        if (saved) {
            message.textContent =
                'Punto salvato: ' + p.label;
        }
    });

    get('poi-move').addEventListener('click', () => {
        if (!selectedId) return;

        moving = true;

        message.textContent =
            'Doppio clic sulla nuova posizione, poi Salva';
    });

    get('poi-delete').addEventListener('click', () => {
        if (!selectedId || storageError) return;

        if (!confirm('Eliminare il punto selezionato?')) {
            return;
        }

        const before = points;
        points = points.filter(p => p.id !== selectedId);

        const saved = persist();
        if (!saved) {points=before;return;}
        clear();

        if (saved) {
            message.textContent = 'Punto eliminato';
        }
    });

    get('poi-export').addEventListener('click', () => {
        const blob = new Blob(
            [JSON.stringify(catalog(), null, 2)],
            { type: 'application/json' }
        );

        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');

        a.href = url;
        a.download = 'camalanca-poi-v08.json';
        a.click();

        setTimeout(() => URL.revokeObjectURL(url), 1000);
    });

    get('poi-import').addEventListener('click', () => {
        file.click();
    });

    file.addEventListener('change', async () => {
        const selected = file.files?.[0];
        if (!selected) return;

        try {
            const incoming = validateCatalog(
                JSON.parse(await selected.text())
            );

            if (!confirm(
                'Sostituire il catalogo corrente con ' +
                incoming.length + ' punti?'
            )) return;

            const before=points;
            points = migrate(incoming);
            const saved = persist();
            if(!saved){points=before;return;}
            if (saved) storageError = '';
            clear();

            if (saved) {
                message.textContent =
                    'Importati ' + points.length + ' punti';
            }
        } catch (error) {
            message.textContent =
                'Importazione rifiutata: ' + String(error);
        } finally {
            file.value = '';
        }
    });

    function capture(p: THREE.Vector3) {
        if (mode.value === 'census') {
            if (censusLabel) { candidateOrigin='manual'; censusPending = [p.x,p.y,p.z]; censusRefresh(); }
            return;
        }
        if (mode.value !== 'editor') return;

        if (selectedId && !moving) {
            clear();
        }

        pending = [p.x, p.y, p.z];
        moving = false;

        showPosition();

        message.textContent =
            'Posizione acquisita. Compilare e salvare.';
    }

    const projected = new THREE.Vector3();

    const occlusionRay = new THREE.Raycaster();
    const screen = new THREE.Vector2();
    const anchor = new THREE.Vector3();
    let lastOcclusion = 0;
    const occluded = new Map<string, boolean>();
    // V08c.5 - Mobile hotspot decluttering
    const leaderCanvas = document.createElement('canvas');
    leaderCanvas.className = 'poi-leaders';
    leaderCanvas.setAttribute('aria-hidden', 'true');
    layer.prepend(leaderCanvas);

    function layoutMobileMarkers(w: number, h: number) {
        const mobile =
            document.documentElement.classList.contains('embedded-mode') &&
            mode.value === 'visitor' &&
            window.innerWidth <= 760;

        leaderCanvas.hidden = !mobile;
        if (!mobile || w < 40 || h < 40) return;

        if (leaderCanvas.width !== w) leaderCanvas.width = w;
        if (leaderCanvas.height !== h) leaderCanvas.height = h;

        const ctx = leaderCanvas.getContext('2d');
        if (!ctx) return;
        ctx.clearRect(0, 0, w, h);

        const markers = Array.from(buttons.values())
            .filter(b => !b.hidden)
            .map(b => ({
                button: b,
                ax: parseFloat(b.style.left),
                ay: parseFloat(b.style.top),
                x: parseFloat(b.style.left),
                y: parseFloat(b.style.top),
                r: b.classList.contains('selected') ? 16 : 13
            }))
            .filter(p => Number.isFinite(p.x) && Number.isFinite(p.y));

        const clamp = (v: number, lo: number, hi: number) =>
            Math.max(lo, Math.min(hi, v));

        for (let iteration = 0; iteration < 32; iteration++) {
            for (let i = 0; i < markers.length; i++) {
                for (let j = i + 1; j < markers.length; j++) {
                    const a = markers[i];
                    const b = markers[j];
                    let dx = b.x - a.x;
                    let dy = b.y - a.y;
                    let d = Math.hypot(dx, dy);

                    if (d < 0.001) {
                        dx = 1;
                        dy = 0;
                        d = 1;
                    }

                    const minimum = a.r + b.r + 8;
                    if (d >= minimum) continue;

                    const push = (minimum - d) / 2;
                    a.x -= dx / d * push;
                    a.y -= dy / d * push;
                    b.x += dx / d * push;
                    b.y += dy / d * push;
                }
            }

            for (const p of markers) {
                p.x = clamp(p.x, p.r + 2, w - p.r - 2);
                p.y = clamp(p.y, p.r + 2, h - p.r - 2);
            }
        }

        ctx.strokeStyle = '#ffebbe';
        ctx.fillStyle = '#ffebbe';
        ctx.lineWidth = 2;

        for (const p of markers) {
            p.button.style.left = p.x + 'px';
            p.button.style.top = p.y + 'px';

            if (Math.hypot(p.x - p.ax, p.y - p.ay) > 3) {
                ctx.beginPath();
                ctx.moveTo(p.ax, p.ay);
                ctx.lineTo(p.x, p.y);
                ctx.save();
                ctx.strokeStyle = "#222b30";
                ctx.lineWidth = 4;
                ctx.stroke();
                ctx.restore();
                ctx.stroke();

                ctx.beginPath();
                ctx.arc(p.ax, p.ay, 2, 0, Math.PI * 2);
                ctx.fill();
            }
        }
    }

    function update(camera: THREE.Camera, model: THREE.Object3D | null) {
        const now = performance.now();
        const enabled = get<HTMLInputElement>('poi-occlusion').checked;
        const check = enabled && now - lastOcclusion > 750;
        if (check) lastOcclusion = now;
        layer.hidden = !visible.checked;

        if (!visible.checked) return;

        const w = viewport.clientWidth;
        const h = viewport.clientHeight;

        for (const p of points) {
            const button = buttons.get(p.id);
            if (!button) continue;

            projected.set(...p.position).project(camera);

            const inside =
                projected.z >= -1 &&
                projected.z <= 1 &&
                Math.abs(projected.x) <= 1 &&
                Math.abs(projected.y) <= 1;

            if (inside && check && model && mode.value !== 'editor') {
                screen.set(projected.x, projected.y);
                occlusionRay.setFromCamera(screen, camera);
                anchor.set(...p.position);
                occlusionRay.far = Math.max(0, anchor.clone().sub(occlusionRay.ray.origin).dot(occlusionRay.ray.direction) - 0.008);
                occluded.set(p.id, occlusionRay.intersectObject(model, true).length > 0);
            }
            button.hidden = !inside || (enabled && mode.value !== 'editor' && occluded.get(p.id) === true);

            if (inside) {
                button.style.left =
                    ((projected.x + 1) * w / 2) + 'px';

                button.style.top =
                    ((1 - projected.y) * h / 2) + 'px';
            }
        }
        layoutMobileMarkers(w, h);
    }

    refresh();
    renderPlaceCard(get('visitor-card'), undefined, mode.value);

    if (storageError) {
        message.textContent =
            'Catalogo locale non leggibile: ' + storageError;
    }

    return { capture, update, timelineCatalog, onTimelineCatalogChange, onModeChange, hasPendingPointEdit: () => {
        if (!pending) return false;
        const existing = points.find(point => point.id === selectedId);
        if (!existing) return true;
        return pending.some((value, index) => value !== existing.position[index]) ||
            label.value !== existing.label || title.value !== existing.title || description.value !== existing.description;
    }, references: () => points.filter(p=>p.position_origin==='manual_reference' && seed.some(q=>q.id===p.id && q.label===p.label && q.position_origin==='manual_reference' && q.position.every((v,i)=>v===p.position[i]))).map(p=>({label:p.label,position:[...p.position] as XYZ})), mapTargets: () => points.map(p=>({id:p.id,label:`${p.label} — ${p.title}`,position:[...p.position] as XYZ,origin:p.position_origin??'legacy_derived_or_uncertain'})), mapCandidate(p: THREE.Vector3) {
        if (mode.value !== 'census' || !censusLabel || points.some(q=>q.label===censusLabel)) return false;
        candidateOrigin='map_derived'; censusPending = [p.x,p.y,p.z]; censusRefresh(); return true;
    } };
}
