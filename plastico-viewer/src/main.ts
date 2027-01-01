import { createMapOverlay } from './mapOverlay';
import './style.css';
import { createMeasurements } from './measurements';
import { createHotspots } from './hotspots';
import { mountTimeline } from './timeline';
import { ActivationLatencyTracker } from './activationLatency';
import { markWebglUnavailable, markModelUnavailable, markModelReady, startAccessibleShell } from './viewerFallback';
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { KTX2Loader } from 'three/addons/loaders/KTX2Loader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { mountCinematicPreview } from './cinematicPreview';
import { createDtmTerrainPreview } from './dtmTerrainPreview';

const BASE =
    import.meta.env.BASE_URL + 'models/';

const PREFIX = 'CaDiMalanca_Plastico_v08_WebHD';

const models = [
    { name: 'ETC1S + Meshopt', file: PREFIX + '_etc1s_final.glb', size: 33.56 },
];

document.querySelector<HTMLDivElement>('#app')!.innerHTML = `
    <header>
        <div class="brand">
            <div class="eyebrow">MUSEO DELLA RESISTENZA</div>
            <h1>Ca' di Malanca</h1>
            <div class="subtitle">Plastico digitale | V08f</div>
        </div>
        <button id="fullscreen" class="version" hidden>Schermo intero</button>
    </header>
    <main>
        <section id="viewport">
            <div id="webgl-fallback" role="status" aria-live="polite">La vista 3D non è ancora disponibile. L’elenco località e la timeline restano utilizzabili.</div>

            <div id="status">Inizializzazione...</div>
            <div id="stats"></div>
        </section>
        <aside>
            <h2>Esplora il plastico</h2>
            <div id="webgl-controls" hidden>
            <div id="model-tools"><label for="model">Modello</label>
            <select id="model">
                ${models.map((m, i) =>
                    `<option value="${i}">
                        ${m.name} - ${m.size} MiB
                    </option>`).join('')}
            </select></div>
            <h3>Inquadratura</h3>
            <button id="perspective">Prospettiva</button>
            <button id="top">Vista zenitale</button>
            <button id="reset">Ripristina vista</button>
            <label for="lighting">Visualizzazione</label>
            <select id="lighting"><option value="original">Texture originale</option><option value="relief">Rilievo illuminato</option></select>
            <label class="check"><input type="checkbox" id="dtm-terrain-preview">Superficie 3D DTM — prova locale</label>
            <p class="note">DTM 5×5 m · fasce bianche riempite con rilievo scenografico · quote fuori campione interpolate.</p>
            <p class="note" id="dtm-terrain-status" role="status">Prova DTM in caricamento.</p>
            <details id="technical" hidden><summary>Strumenti tecnici</summary>
            <h3>Livelli informativi</h3>
            <label class="check">
                <input type="checkbox" id="tags">
                Riferimenti AprilTag
            </label>
            <label class="check">
                <input type="checkbox" id="grid">
                Griglia metrica
            </label>
            <h3>Coordinate selezionate</h3>
            <pre id="coords">Doppio clic sulla superficie</pre>
            </details><h3>Navigazione</h3>
            <p class="mouse-navigation">Mouse sinistro: rotazione<br>
            Rotella: zoom<br>
            Mouse destro: spostamento</p>
            <p class="touch-navigation">Un dito: rotazione<br>Due dita: zoom e spostamento</p>
            <p class="note" id="coordinate-note">
                Coordinate locali in metri.
                Georeferenziazione e AR da validare.
            </p>
            </div>
            <details class="timeline"><summary>Timeline storica</summary><div id="timeline-content"></div></details>
        </aside>
    </main>
`;

const viewport = document.querySelector<HTMLElement>('#viewport')!;
const status = document.querySelector<HTMLElement>('#status')!;
const stats = document.querySelector<HTMLElement>('#stats')!;
const coords = document.querySelector<HTMLElement>('#coords')!;
const selector = document.querySelector<HTMLSelectElement>('#model')!;
const fallback = document.querySelector<HTMLElement>('#webgl-fallback')!;
const statusElements = { fallback, status, stats, webglControls: document.querySelector<HTMLElement>('#webgl-controls')!, fullscreen: document.querySelector<HTMLButtonElement>('#fullscreen')! };
const embeddedMode = new URLSearchParams(window.location.search).get('embed') === '1';
document.documentElement.classList.toggle('embedded-mode', embeddedMode);
let selectTimelineMap = (_mapId: string) => false;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x293238);

const perspectiveCamera = new THREE.PerspectiveCamera(
    42, 1, 0.01, 100
);

const orthoCamera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.01, 100);
let camera: THREE.PerspectiveCamera | THREE.OrthographicCamera = perspectiveCamera;

const { points: hotspots, renderer } = startAccessibleShell(
    () => createHotspots(viewport, document.querySelector<HTMLElement>('aside')!),
    points => { void mountTimeline(document.querySelector<HTMLElement>('#timeline-content')!, import.meta.env.BASE_URL, {
        getCatalog: () => points.timelineCatalog(),
        subscribeCatalogChange: listener => points.onTimelineCatalogChange(listener),
        subscribeModeChange: listener => points.onModeChange(listener),
        canSelectMap: () => document.querySelector<HTMLSelectElement>('#poi-mode')?.value === 'editor',
        canExportEvidence: () => document.querySelector<HTMLSelectElement>('#poi-mode')?.value === 'editor',
        selectMap: mapId => selectTimelineMap(mapId),
    }); },
    () => new THREE.WebGLRenderer({ antialias: true }),
    () => {
        markWebglUnavailable(statusElements);
        const mode = document.querySelector<HTMLSelectElement>('#poi-mode')!;
        mode.value = 'visitor';
        mode.dispatchEvent(new Event('change'));
        mode.disabled = true;
    },
);

const mode = document.querySelector<HTMLSelectElement>('#poi-mode')!;
if (embeddedMode) {
    mode.value = 'visitor';
    mode.dispatchEvent(new Event('change'));
    mode.disabled = true;
}

if (renderer) {
renderer.setPixelRatio(
    Math.min(window.devicePixelRatio, 2)
);

renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.NoToneMapping;

viewport.prepend(renderer.domElement);

const controls = new OrbitControls<THREE.PerspectiveCamera | THREE.OrthographicCamera>(
    camera, renderer.domElement
);

controls.enableDamping = true;
controls.minDistance = 0.08;
controls.maxDistance = 15;

scene.add(new THREE.AmbientLight(0xffffff, 1.8));

const light = new THREE.DirectionalLight(
    0xffffff, 1.5
);

light.position.set(2, 4, 3);
scene.add(light);

const grid = new THREE.GridHelper(
    4, 40, 0x888888, 0x555555
);

grid.position.y = -0.04;
grid.visible = false;
scene.add(grid);

const ktx2 = new KTX2Loader()
    .setTranscoderPath(import.meta.env.BASE_URL + 'basis/')
    .setWorkerLimit(2)
    .detectSupport(renderer);

const loader = new GLTFLoader();
loader.setKTX2Loader(ktx2);
loader.setMeshoptDecoder(MeshoptDecoder);

let current: THREE.Object3D | null = null;
let loading = false;
let loadMs = 0;

const center = new THREE.Vector3(0, 0.10, 0);
let radius = 1.6;
let topMode = false;
const lighting = document.querySelector<HTMLSelectElement>('#lighting')!;
const originalMaterials = new Map<THREE.Mesh, THREE.Material | THREE.Material[]>();
const flatMaterials = new Map<THREE.Material, THREE.MeshBasicMaterial>();
function restoreMaterials() {
    mapOverlay.releaseProjectionMaterials();
    originalMaterials.forEach((mat, mesh) => { mesh.material = mat; });
    originalMaterials.clear();
    flatMaterials.forEach(mat => mat.dispose());
    flatMaterials.clear();
}
function applyLighting() {
    restoreMaterials();
    if (!current || lighting.value !== 'original') return;
    function flat(mat: THREE.Material) {
        let result = flatMaterials.get(mat);
        if (!result) {
            const source = mat as THREE.MeshStandardMaterial;
            result = new THREE.MeshBasicMaterial({ map: source.map ?? null,
                color: source.color ?? 0xffffff, side: mat.side,
                transparent: mat.transparent, opacity: mat.opacity,
                alphaTest: mat.alphaTest, vertexColors: source.vertexColors });
            flatMaterials.set(mat, result);
        }
        return result;
    }
    current.traverse(obj => {
        if (!(obj instanceof THREE.Mesh)) return;
        originalMaterials.set(obj, obj.material);
        obj.material = Array.isArray(obj.material) ? obj.material.map(flat) : flat(obj.material);
    });
}
lighting.addEventListener('change', applyLighting);


function aspect() { return Math.max(1, viewport.clientWidth) / Math.max(1, viewport.clientHeight); }
// V08b.1 adaptive framing
const framingBounds = new THREE.Box3();
const framingFill = 0.84;

function framingCorners(): THREE.Vector3[] {
    const points: THREE.Vector3[] = [];
    if (framingBounds.isEmpty()) return points;

    for (const x of [framingBounds.min.x, framingBounds.max.x])
        for (const y of [framingBounds.min.y, framingBounds.max.y])
            for (const z of [framingBounds.min.z, framingBounds.max.z])
                points.push(new THREE.Vector3(x, y, z));

    return points;
}

function fitPerspectiveDistance(direction: THREE.Vector3): number {
    const corners = framingCorners();
    if (!corners.length) return radius * 3;

    const backward = direction.clone().normalize();
    const right = new THREE.Vector3()
        .crossVectors(new THREE.Vector3(0, 1, 0), backward)
        .normalize();
    const up = new THREE.Vector3()
        .crossVectors(backward, right)
        .normalize();

    const tanV = Math.tan(
        THREE.MathUtils.degToRad(perspectiveCamera.fov / 2)
    ) * framingFill;

    const tanH = tanV * aspect();
    let distance = 0.1;

    for (const point of corners) {
        const p = point.clone().sub(center);
        const depth = p.dot(backward);

        distance = Math.max(
            distance,
            depth + Math.abs(p.dot(right)) / tanH,
            depth + Math.abs(p.dot(up)) / tanV,
            depth + perspectiveCamera.near * 2
        );
    }

    return distance;
}

function fitOrthoHalfHeight(a: number): number {
    if (framingBounds.isEmpty())
        return radius * 1.20 / Math.min(1, a);

    const size = framingBounds.getSize(new THREE.Vector3());

    return Math.max(
        size.z / 2,
        size.x / (2 * a),
        0.05
    ) / framingFill;
}

function frameView(top: boolean) {
    topMode = top;
    controls.enableDamping = false;
    controls.update();
    camera = top ? orthoCamera : perspectiveCamera;
    controls.object = camera;
    controls.enableRotate = !top;
    controls.target.copy(center);
    camera.zoom = 1;
    if (top) {
        camera.position.copy(center).add(new THREE.Vector3(0, radius * 3, 0.0001));
    } else {
        const direction = new THREE.Vector3(1, 0.85, 1).normalize();
        camera.position.copy(center).add(
            direction.multiplyScalar(fitPerspectiveDistance(direction))
        );
    }
    resize();
    controls.update();
    controls.enableDamping = true;

        // V08b.4 optical centering
    perspectiveCamera.clearViewOffset();

    if (!top && !framingBounds.isEmpty()) {
        perspectiveCamera.updateMatrixWorld(true);

        const points = framingCorners().map(
            p => p.clone().project(perspectiveCamera)
        );

        const xs = points.map(p => p.x);
        const ys = points.map(p => p.y);

        const cx = (Math.min(...xs) + Math.max(...xs)) / 2;
        const cy = (Math.min(...ys) + Math.max(...ys)) / 2;

        const w = Math.max(1, viewport.clientWidth);
        const h = Math.max(1, viewport.clientHeight);

        perspectiveCamera.setViewOffset(
            w, h,
            cx * w / 2,
            -cy * h / 2,
            w, h
        );
    }

    // V08b.2 framing diagnostics
    if (!framingBounds.isEmpty()) {
        camera.updateMatrixWorld(true);

        const projected = framingCorners()
            .map(p => p.clone().project(camera));

        const xs = projected.map(p => p.x);
        const ys = projected.map(p => p.y);

        console.table({
            viewportWidth: viewport.clientWidth,
            viewportHeight: viewport.clientHeight,
            boundsX: framingBounds.max.x - framingBounds.min.x,
            boundsY: framingBounds.max.y - framingBounds.min.y,
            boundsZ: framingBounds.max.z - framingBounds.min.z,
            radius: radius,
            cameraDistance: camera.position.distanceTo(center),
            targetDistance: controls.target.distanceTo(center),
            cameraZoom: camera.zoom,
            perspectiveFov: perspectiveCamera.fov,
            perspectiveAspect: perspectiveCamera.aspect,
            projectedWidthPct:
                (Math.max(...xs) - Math.min(...xs)) * 50,
            projectedHeightPct:
                (Math.max(...ys) - Math.min(...ys)) * 50,
            projectedCenterX:
                (Math.max(...xs) + Math.min(...xs)) / 2,
            projectedCenterY:
                (Math.max(...ys) + Math.min(...ys)) / 2
        });
    }
}
function perspective() { frameView(false); }
function topView() { frameView(true); }

function disposeModel(root: THREE.Object3D) {
    const geometries = new Set<THREE.BufferGeometry>();
    const materials = new Set<THREE.Material>();
    const textures = new Set<THREE.Texture>();

    root.traverse(obj => {
        if (obj instanceof THREE.Mesh) {
            geometries.add(obj.geometry);

            const list = Array.isArray(obj.material)
                ? obj.material : [obj.material];

            for (const mat of list) {
                materials.add(mat);

                for (const value of Object.values(mat)) {
                    if (value instanceof THREE.Texture) {
                        textures.add(value);
                    }
                }
            }
        }
    });

    geometries.forEach(g => g.dispose());
    textures.forEach(t => t.dispose());
    materials.forEach(m => m.dispose());
}

async function loadModel(index: number) {
    if (loading) return;

    loading = true;
    selector.disabled = true;

    const model = models[index];
    const start = performance.now();

    status.hidden = false;
    status.textContent = 'Caricamento ' + model.name;

    try {
        const gltf = await loader.loadAsync(
            BASE + model.file,
            event => {
                if (event.total > 0) {
                    const percent = Math.round(
                        event.loaded / event.total * 100
                    );

                    status.textContent =
                        'Download: ' + percent + '%';
                }
            }
        );

        const first = !current;
        restoreMaterials();
        if (current) {
            scene.remove(current);
            disposeModel(current);
        }

        current = gltf.scene;

        // Preserve the original metric coordinate system.
        scene.add(current);
        current.updateMatrixWorld(true);

        const box = new THREE.Box3()
            .setFromObject(current, true);

        framingBounds.copy(box);
        box.getCenter(center);
        radius = Math.max(0.1, box.getBoundingSphere(new THREE.Sphere()).radius);
        applyLighting();
        if (first) frameView(topMode);
        console.log('Model:', model.name);
        console.log('World bounds:', box.min, box.max);

        loadMs = performance.now() - start;

        status.textContent =
            model.name + ' | ' + model.size +
            ' MiB | ' + (loadMs / 1000).toFixed(2) + ' s';
        markModelReady(statusElements);
        status.hidden = embeddedMode;

    } catch (error) {
        console.error(error);
        markModelUnavailable(statusElements, 'Modello 3D non caricato. Elenco località e timeline restano disponibili.');
    } finally {
        loading = false;
        selector.disabled = false;
    }
}

const tagReferences = new Map<string, THREE.Vector3>();
const tagGroup = new THREE.Group();
tagGroup.visible = false;
scene.add(tagGroup);

interface TagReference {
    name: string;
    gltf_world_m: [number, number, number];
}

function createLabel(text: string) {
    const canvas = document.createElement('canvas');
    canvas.width = 256;
    canvas.height = 96;

    const ctx = canvas.getContext('2d')!;

    ctx.fillStyle = '#283238';
    ctx.fillRect(0, 0, 256, 96);

    ctx.font = 'bold 48px Arial';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillStyle = '#ffffff';
    ctx.fillText(text, 128, 48);

    const texture = new THREE.CanvasTexture(canvas);

    const sprite = new THREE.Sprite(
        new THREE.SpriteMaterial({
            map: texture,
            depthTest: false
        })
    );

    sprite.scale.set(0.13, 0.049, 1);
    sprite.renderOrder = 100;

    return sprite;
}

async function loadTags() {
    const response = await fetch(
        BASE + 'apriltags_reference.json'
    );

    if (!response.ok) {
        throw new Error('AprilTag JSON: ' + response.status);
    }

    const data = await response.json();

    if (data.markers.length !== 12) {
        throw new Error('Expected 12 AprilTags');
    }

    for (const tag of data.markers as TagReference[]) {
        const position = new THREE.Vector3(
            ...tag.gltf_world_m
        );

        tagReferences.set(tag.name, position.clone());
        const marker = new THREE.Mesh(
            new THREE.SphereGeometry(0.009, 12, 8),
            new THREE.MeshBasicMaterial({
                color: 0xe9b44c,
                depthTest: false
            })
        );

        marker.position.copy(position);
        marker.renderOrder = 99;
        tagGroup.add(marker);

        const label = createLabel(
            tag.name.split('_').pop()!
        );

        label.position.copy(position);
        label.position.y += 0.035;
        tagGroup.add(label);
    }

    measurements.setTags(tagReferences);
    console.log('AprilTags loaded:', data.markers.length);
}

const measurements = createMeasurements(scene, document.querySelector<HTMLElement>('aside')!, () => models[Number(selector.value)].file);
const raycaster = new THREE.Raycaster();
const pointer = new THREE.Vector2();
const activationLatency = new ActivationLatencyTracker();
const mapOverlay = createMapOverlay(scene, document.querySelector<HTMLElement>('aside')!, topView, () => topMode,
    (x,z) => {
        if (!current || loading || measurements.active()) return null;
        const ray = new THREE.Raycaster(new THREE.Vector3(x, 2, z), new THREE.Vector3(0,-1,0));
        return ray.intersectObject(current,true)[0]?.point ?? null;
    }, p => hotspots.mapCandidate(p), hotspots.references, hotspots.mapTargets, () => current, hotspots.hasPendingPointEdit);
const dtmTerrainPreview = createDtmTerrainPreview(
    scene,
    () => {
        const mapOn = document.querySelector<HTMLInputElement>('#map-on');
        if (mapOn?.checked) {
            mapOn.checked = false;
            mapOn.dispatchEvent(new Event('change', { bubbles: true }));
        }
        const mapTerrain = document.querySelector<HTMLInputElement>('#map-terrain');
        if (mapTerrain?.checked) {
            mapTerrain.checked = false;
            mapTerrain.dispatchEvent(new Event('change', { bubbles: true }));
        }
        mapOverlay.disableProjection();
    },
);
selectTimelineMap = mapId => {
    if (document.querySelector<HTMLSelectElement>('#poi-mode')?.value !== 'editor') return false;
    return mapOverlay.selectCard(mapId);
};
const terrainToggle = document.querySelector<HTMLInputElement>('#map-terrain')!;
terrainToggle.addEventListener('change', () => {
    if (terrainToggle.checked) activationLatency.begin(performance.now());
    else activationLatency.cancel();
});
mode.addEventListener('change', () => {
    if (mode.value !== 'editor') activationLatency.cancel();
});

if (new URLSearchParams(window.location.search).get('cinema') === '1') {
    mountCinematicPreview({
        scene, renderer, getCamera: () => camera, center: () => center.clone(),
        fitDistance: direction => fitPerspectiveDistance(direction),
        isReady: () => current !== null && !loading,
        setCamera: (position, target) => {
            camera = perspectiveCamera;
            controls.object = perspectiveCamera;
            controls.enableDamping = false;
            controls.enableRotate = true;
            controls.enablePan = false;
            controls.enableZoom = false;
            controls.target.copy(target);
            perspectiveCamera.aspect = 16 / 9;
            perspectiveCamera.clearViewOffset();
            perspectiveCamera.position.copy(position);
            perspectiveCamera.updateProjectionMatrix();
            controls.update();
        },
        render: () => {
            controls.update();
            mapOverlay.update();
            renderer.render(scene, camera);
            hotspots.update(camera, current);
        },
    });
}

const selectedPoint = new THREE.Mesh(
    new THREE.SphereGeometry(0.008, 12, 8),
    new THREE.MeshBasicMaterial({
        color: 0xff3333,
        depthTest: false
    })
);

selectedPoint.visible = false;
selectedPoint.renderOrder = 100;
scene.add(selectedPoint);

renderer.domElement.addEventListener(
    'dblclick', event => {
        if (!current || loading || document.querySelector<HTMLSelectElement>('#poi-mode')!.value === 'visitor') return;

        const rect =
            renderer.domElement.getBoundingClientRect();

        pointer.x =
            ((event.clientX - rect.left) / rect.width) * 2 - 1;

        pointer.y =
            -((event.clientY - rect.top) / rect.height) * 2 + 1;

        raycaster.setFromCamera(pointer, camera);

        const hits = raycaster.intersectObject(
            current, true
        );

        if (hits.length === 0) return;

        const p = hits[0].point;
        if (measurements.active()) { measurements.capture(p); return; }
        hotspots.capture(p);

        selectedPoint.position.copy(p);
        selectedPoint.visible = document.querySelector<HTMLSelectElement>('#poi-mode')!.value !== 'visitor';

        coords.textContent =
            'glTF Y-up (m)\n' +
            'X: ' + p.x.toFixed(5) + '\n' +
            'Y: ' + p.y.toFixed(5) + '\n' +
            'Z: ' + p.z.toFixed(5) + '\n\n' +
            'Blender Z-up (m)\n' +
            'X: ' + p.x.toFixed(5) + '\n' +
            'Y: ' + (-p.z).toFixed(5) + '\n' +
            'Z: ' + p.y.toFixed(5);
    }
);

selector.addEventListener('change', () => {
    measurements.clear();
    selectedPoint.visible = false;
    coords.textContent = 'Doppio clic sulla superficie';
    void loadModel(Number(selector.value));
});

document.querySelector('#perspective')!
    .addEventListener('click', perspective);

document.querySelector('#top')!
    .addEventListener('click', topView);

document.querySelector('#reset')!
    .addEventListener('click', () => frameView(topMode));

document.querySelector<HTMLInputElement>('#tags')!
    .addEventListener('change', event => {
        tagGroup.visible =
            (event.target as HTMLInputElement).checked;
    });

document.querySelector<HTMLInputElement>('#grid')!
    .addEventListener('change', event => {
        grid.visible =
            (event.target as HTMLInputElement).checked;
    });

function resize() {
    const width = Math.max(1, viewport.clientWidth);
    const height = Math.max(1, viewport.clientHeight);

    renderer!.setSize(width, height, false);
    perspectiveCamera.clearViewOffset();
    perspectiveCamera.aspect = width / height;
    perspectiveCamera.updateProjectionMatrix();
    const half = fitOrthoHalfHeight(width / height);
    orthoCamera.left = -half * width / height;
    orthoCamera.right = half * width / height;
    orthoCamera.top = half;
    orthoCamera.bottom = -half;
    orthoCamera.updateProjectionMatrix();
}

// V08c.4 - Responsive camera framing
let observedAspect = aspect();
let resizeTimer: number | undefined;

new ResizeObserver(() => {
    const nextAspect = aspect();

    const aspectChanged =
        Math.abs(nextAspect / observedAspect - 1) > 0.02;

    observedAspect = nextAspect;

    if (!aspectChanged) {
        renderer!.setSize(
            Math.max(1, viewport.clientWidth),
            Math.max(1, viewport.clientHeight),
            false
        );
        return;
    }

    resize();

    window.clearTimeout(resizeTimer);

    resizeTimer = window.setTimeout(() => {
        if (!framingBounds.isEmpty()) {
            frameView(topMode);
        }
    }, 120);

}).observe(viewport);
resize();
perspective();

let frames = 0;
let lastStats = performance.now();
let lastFrameAt = performance.now();
const frameTimes: number[] = [];
let projectionLongTaskMax = 0;
let projectionLongTaskSupported = false;
if (typeof PerformanceObserver !== 'undefined' && PerformanceObserver.supportedEntryTypes.includes('longtask')) {
    projectionLongTaskSupported = true;
    new PerformanceObserver(entries => {
        if (!document.querySelector<HTMLInputElement>('#map-terrain')?.checked) return;
        for (const entry of entries.getEntries()) projectionLongTaskMax = Math.max(projectionLongTaskMax, entry.duration);
    }).observe({ type: 'longtask', buffered: false });
}
document.querySelector<HTMLInputElement>('#map-terrain')?.addEventListener('change', event => {
    if ((event.currentTarget as HTMLInputElement).checked) projectionLongTaskMax = 0;
});

renderer.setAnimationLoop(() => {
    const frameNow = performance.now();
    frameTimes.push(frameNow - lastFrameAt);
    lastFrameAt = frameNow;
    if (frameTimes.length > 120) frameTimes.shift();
    controls.update();
    const projectionActive = mapOverlay.update();
    dtmTerrainPreview.update();
    renderer.render(scene, camera);
    hotspots.update(camera, current);
    if (!terrainToggle.checked) activationLatency.cancel();
    else if (projectionActive) activationLatency.complete(performance.now());

    frames++;

    const now = performance.now();

    if (now - lastStats >= 1000) {
        const fps = frames * 1000 / (now - lastStats);
        const sortedFrameTimes = [...frameTimes].sort((a, b) => a - b);
        const frameP95 = sortedFrameTimes[Math.floor((sortedFrameTimes.length - 1) * 0.95)] ?? 0;
        const projectionInput = document.querySelector<HTMLInputElement>('#map-terrain');
        const projectionTasks = projectionInput?.checked
            ? ` | Long task pagina (proiezione attiva) max: ${projectionLongTaskSupported ? projectionLongTaskMax.toFixed(1) + ' ms' : 'n/d'}`
            : '';
        const activation = activationLatency.summary();
        const activationStats = activation.firstMs === null
            ? ''
            : ` | Attivazione proiezione: prima ${activation.firstMs.toFixed(1)} ms; successive mediana ${activation.subsequentMedianMs?.toFixed(1) ?? 'n/d'} ms (n=${activation.subsequentCount})`;

        stats.textContent =
            'FPS: ' + fps.toFixed(1) +
            ' | Frame p95: ' + frameP95.toFixed(1) + ' ms' +
            ' | Triangoli: ' +
            renderer.info.render.triangles.toLocaleString('it-IT') +
            ' | Draw calls: ' +
            renderer.info.render.calls +
            ' | Texture: ' +
            renderer.info.memory.textures + projectionTasks + activationStats;

        frames = 0;
        lastStats = now;
    }
});

function syncMode() {
    const editor = mode.value !== 'visitor';
    document.querySelector<HTMLElement>('aside')!.classList.toggle('visitor-mode', !editor);
    for (const selector of ['.map-overlay-panel', '.measure-panel', '#model-tools', '#coordinate-note']) {
        document.querySelector<HTMLElement>(selector)!.hidden = !editor;
    }
    if (!editor) {
        mapOverlay.disableProjection();
        document.querySelector<HTMLInputElement>('#map-on')!.checked = false;
        document.querySelector<HTMLInputElement>('#measure-active')!.checked = false;
        measurements.clear();
    }
    document.querySelector<HTMLElement>('#technical')!.hidden = !editor;
    stats.hidden = !editor;
    if (!editor) {
        grid.visible = tagGroup.visible = selectedPoint.visible = false;
        for (const id of ['grid', 'tags']) document.querySelector<HTMLInputElement>('#' + id)!.checked = false;
    }
}
mode.addEventListener('change', syncMode);
syncMode();
const fullscreenButton = statusElements.fullscreen;
let fullscreenFailed = false;
const standaloneFallback = () => {
    if (window.self !== window.top) {
        const link = document.createElement('a');
        link.href = window.location.href;
        link.target = '_blank';
        link.rel = 'noopener noreferrer';
        link.click();
    } else {
        viewport.scrollIntoView({block: 'start'});
    }
};
function syncFullscreenLabel() {
    fullscreenButton.textContent = document.fullscreenElement ? 'Esci da schermo intero' :
        !fullscreenFailed && document.fullscreenEnabled && typeof document.documentElement.requestFullscreen === 'function' ? 'Schermo intero' :
        window.self !== window.top ? 'Apri in nuova finestra' : 'Vai al plastico';
}
fullscreenButton.addEventListener('click', async () => {
    if (fullscreenFailed || !document.fullscreenEnabled || !document.documentElement.requestFullscreen) {
        standaloneFallback();
        return;
    }
    try {
        if (document.fullscreenElement) await document.exitFullscreen();
        else await document.documentElement.requestFullscreen();
    } catch (error) {
        console.warn('Fullscreen non disponibile:', error);
        if (window.self !== window.top) {
            fullscreenFailed = true;
            syncFullscreenLabel();
        } else standaloneFallback();
    }
});
document.addEventListener('fullscreenchange', syncFullscreenLabel);
syncFullscreenLabel();
void loadTags().catch(error => {
    console.error('AprilTag error:', error);
});

void loadModel(0);





}
