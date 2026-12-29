import * as THREE from 'three';
import { cinematicTimeline } from './cinematicTimeline';

type CameraSetter = (position: THREE.Vector3, target: THREE.Vector3) => void;
type PreviewHost = {
    scene: THREE.Scene;
    renderer: THREE.WebGLRenderer;
    getCamera: () => THREE.Camera;
    center: () => THREE.Vector3;
    fitDistance: (direction: THREE.Vector3) => number;
    isReady: () => boolean;
    setCamera: CameraSetter;
    render: () => void;
};

declare global {
    interface Window { cdmCine?: { ready: () => boolean; frame: (index: number) => void; prepare: () => Promise<void>; codecs: () => string[] } }
}

const ease = (value: number) => { const t = THREE.MathUtils.clamp(value, 0, 1); return t * t * (3 - 2 * t); };
const blend = (a: number, b: number, t: number) => THREE.MathUtils.lerp(a, b, ease(t));
const wait = (ms: number) => new Promise<void>(resolve => setTimeout(resolve, ms));

export function mountCinematicPreview(host: PreviewHost): void {
    const root = document.documentElement;
    const style = document.createElement('style');
    style.textContent = `
      @font-face{font-family:"DM Sans";src:url("/plastico/wp-content/themes/ca-di-malanca-child/assets/fonts/dm-sans-latin.woff2") format("woff2");font-style:normal;font-weight:100 1000;font-display:swap}
      html,body,#app{width:${cinematicTimeline.width}px!important;height:${cinematicTimeline.height}px!important;min-width:${cinematicTimeline.width}px!important;min-height:${cinematicTimeline.height}px!important;margin:0!important;overflow:hidden!important;background:#222b30!important}
      body{font-family:"DM Sans",Arial,sans-serif!important}header,aside{display:none!important}main{display:block!important;width:${cinematicTimeline.width}px!important;height:${cinematicTimeline.height}px!important}
      #viewport{position:relative!important;width:${cinematicTimeline.width}px!important;height:${cinematicTimeline.height}px!important}#viewport>canvas{position:absolute!important;inset:0!important;width:${cinematicTimeline.width}px!important;height:${cinematicTimeline.height}px!important}
      #webgl-fallback,#status,#stats,.poi-layer{display:none!important}#cinematic-preview{position:absolute;inset:0;z-index:20;width:${cinematicTimeline.width}px;height:${cinematicTimeline.height}px;pointer-events:none}
      #cinema-stage{display:block;width:${cinematicTimeline.width}px;height:${cinematicTimeline.height}px}
      #cinema-status{position:absolute;top:62px;right:20px;max-width:560px;color:#f1f0eb;background:#20292ee8;padding:8px 12px;font:13px "DM Sans",Arial,sans-serif}
    `;
    document.head.append(style);
    root.dataset.cinematic = 'preview';
    host.renderer.setPixelRatio(1);
    host.renderer.setSize(cinematicTimeline.width, cinematicTimeline.height, false);

    const overlay = document.createElement('div');
    overlay.id = 'cinematic-preview';
    const canvas = document.createElement('canvas');
    canvas.id = 'cinema-stage';
    canvas.width = cinematicTimeline.width;
    canvas.height = cinematicTimeline.height;
    const context = canvas.getContext('2d', { alpha: false })!;
    const status = document.createElement('div');
    status.id = 'cinema-status';
    status.textContent = 'Caricamento modello e verifica del codec H.264…';
    overlay.append(canvas, status);
    document.querySelector<HTMLElement>('#viewport')!.append(overlay);
    window.setInterval(() => {
        if (!host.isReady()) {
            const loaderStatus = document.querySelector<HTMLElement>('#status')?.textContent?.trim();
            if (loaderStatus) status.textContent = loaderStatus;
        }
    }, 750);

    const pointPositions = new Map<string, THREE.Vector3>();
    const pointLabels = new Map<string, string>();
    const focusMarkers = new Map<string, THREE.Group>();
    function addFocusMarker(name: string, position: THREE.Vector3) {
        const group = new THREE.Group();
        const marker = new THREE.Mesh(new THREE.SphereGeometry(0.013, 16, 12), new THREE.MeshBasicMaterial({ color: 0xd7ad5b, depthTest: false }));
        marker.position.copy(position).add(new THREE.Vector3(0, 0.018, 0)); marker.renderOrder = 200; group.add(marker);
        const points = Array.from({ length: 65 }, (_, i) => new THREE.Vector3(Math.cos(i / 64 * Math.PI * 2) * 0.032, 0, Math.sin(i / 64 * Math.PI * 2) * 0.032).add(position).add(new THREE.Vector3(0, 0.013, 0)));
        const ring = new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints(points), new THREE.LineBasicMaterial({ color: 0xd7ad5b, depthTest: false, transparent: true, opacity: 0.9 })); ring.renderOrder = 199; group.add(ring);
        group.visible = false; host.scene.add(group); focusMarkers.set(name, group);
    }

    const background = '#222b30';
    const cream = '#f1f0eb';
    const ochre = '#d7ad5b';
    const red = '#a63d40';
    const startDirection = new THREE.Vector3(1, 0.72, 1.18).normalize();
    let initialDistance = 1;
    let prepared = false;

    function frame(index: number) {
        const time = THREE.MathUtils.clamp(index / cinematicTimeline.fps, 0, cinematicTimeline.durationSeconds - 0.001);
        const orbit = ease((time - 4) / 4);
        const startAngle = Math.atan2(startDirection.z, startDirection.x);
        const angle = startAngle + 0.95 * orbit;
        const height = THREE.MathUtils.lerp(startDirection.y, 0.52, orbit);
        const horizontal = Math.sqrt(Math.max(0.2, 1 - height * height));
        const direction = new THREE.Vector3(Math.cos(angle) * horizontal, height, Math.sin(angle) * horizontal).normalize();
        const caPoint = pointPositions.get('Cà di Malanca') ?? host.center();
        const puroPoint = pointPositions.get('Purocielo') ?? host.center();
        const approach = ease((time - 13) / 3.0);
        const transfer = ease((time - 17) / 3.0);
        const firstTarget = host.center().lerp(caPoint, approach);
        const target = firstTarget.lerp(puroPoint, transfer);
        const distance = blend(initialDistance, initialDistance * 0.44, (time - 13) / 7.5);
        const cameraPosition = target.clone().addScaledVector(direction, distance);
        host.setCamera(cameraPosition, target);
        const reveal = ease((time - 8) / 2.6);
        const opacity = 0.45 * reveal * (1 - ease((time - 13.5) / 0.5));
        const mapOpacity = document.querySelector<HTMLInputElement>('#map-opacity');
        if (mapOpacity) {
            const value = String(Math.round(opacity * 100) / 100);
            if (mapOpacity.value !== value) {
                mapOpacity.value = value;
                mapOpacity.dispatchEvent(new Event('input', { bubbles: true }));
            }
        }
        for (const [name, group] of focusMarkers) group.visible = time >= 13.75 && (name === 'Cà di Malanca' ? time < 17.5 : time >= 17.25);
        const focusName = time < 17.5 ? 'Cà di Malanca' : 'Purocielo';
        if (time >= 13.75) {
            const marker = Array.from(document.querySelectorAll<HTMLButtonElement>('.poi-marker')).find(item => item.title === focusName);
            if (marker && !marker.classList.contains('selected')) marker.click();
        }
        host.render();

        context.fillStyle = background;
        context.fillRect(0, 0, canvas.width, canvas.height);
        context.drawImage(host.renderer.domElement, 0, 0, canvas.width, canvas.height);
        context.save();
        context.scale(canvas.width / 1280, canvas.height / 720);
        if (time >= 13.75) {
            const camera = host.getCamera();
            for (const [name, position] of pointPositions) {
                const projected = position.clone().add(new THREE.Vector3(0, 0.02, 0)).project(camera);
                if (projected.z < -1 || projected.z > 1 || Math.abs(projected.x) > 1.08 || Math.abs(projected.y) > 1.08) continue;
                const x = (projected.x + 1) * 640, y = (1 - projected.y) * 360;
                const active = name === (time < 17.5 ? 'Cà di Malanca' : 'Purocielo');
                context.beginPath(); context.arc(x, y, active ? 12 : 7, 0, Math.PI * 2); context.fillStyle = active ? ochre : red; context.fill();
                context.lineWidth = 2; context.strokeStyle = cream; context.stroke();
                context.fillStyle = active ? background : cream; context.font = `700 ${active ? 11 : 9}px "DM Sans"`; context.textAlign = 'center'; context.textBaseline = 'middle';
                context.fillText(pointLabels.get(name) ?? '•', x, y);
                context.textAlign = 'start'; context.textBaseline = 'alphabetic';
            }
        }
        const titleAlpha = time < 21 ? 1 - ease((time - 20.35) / 0.65) : 0;
        if (time < 21) {
            const fadeIn = ease(time / 0.55);
            context.save();
            context.globalAlpha = titleAlpha * fadeIn;
            const g = context.createLinearGradient(0, 430, 0, 720);
            g.addColorStop(0, 'rgba(25,32,36,0)'); g.addColorStop(1, 'rgba(25,32,36,.88)');
            context.fillStyle = g; context.fillRect(0, 405, 1280, 315);
            if (time < 8.1) {
                context.fillStyle = red; context.fillRect(74, 553, 5, 96);
                context.fillStyle = ochre; context.font = '600 15px "DM Sans"'; context.letterSpacing = '3px'; context.fillText(time < 3 ? 'IL PLASTICO DIGITALE' : 'UN TERRITORIO DA RISCOPRIRE', 100, 581);
                context.letterSpacing = '0px'; context.fillStyle = cream; context.font = '700 43px "DM Sans"'; context.fillText(time < 3 ? 'Ca’ di Malanca' : 'La forma della memoria', 98, 629);
                context.fillStyle = '#c1c8cc'; context.font = '400 20px "DM Sans"'; context.fillText(time < 3 ? 'La memoria del territorio' : 'Paesaggio, rilievo e luoghi', 101, 662);
            }
            if (time >= 8 && time < 14.4) {
                context.fillStyle = 'rgba(34,43,48,.84)'; context.fillRect(76, 80, 352, 88);
                context.fillStyle = red; context.fillRect(76, 80, 5, 88);
                context.fillStyle = cream; context.font = '600 23px "DM Sans"'; context.fillText('Carta M05', 99, 116);
                context.fillStyle = ochre; context.font = '500 16px "DM Sans"'; context.fillText('Calibrazione V03e · proiezione sul rilievo', 99, 146);
            }
            if (time >= 13.75 && time < 21) {
                const focusName = time < 17.5 ? 'Cà di Malanca' : 'Purocielo';
                const card = document.querySelector<HTMLElement>('#visitor-card');
                const lines = Array.from(card?.children ?? []).map(node => ({ text: (node.textContent ?? '').trim(), heading: ['H2','H3'].includes(node.tagName) })).filter(item => item.text);
                const cardX = focusName === 'Purocielo' ? 826 : 64;
                context.fillStyle = 'rgba(34,43,48,.94)'; context.fillRect(cardX, 170, 390, 344);
                context.fillStyle = red; context.fillRect(cardX, 170, 5, 344);
                context.fillStyle = ochre; context.font = '600 13px "DM Sans"'; context.fillText('SCHEDA DEL BROWSER', cardX + 24, 199);
                let y = 235;
                for (const line of lines.slice(0, 7)) {
                    context.fillStyle = line.heading ? cream : '#c1c8cc';
                    context.font = line.heading ? '600 18px "DM Sans"' : '400 14px "DM Sans"';
                    const words = line.text.split(/\s+/); let row = '';
                    for (const word of words) { const next = row ? row + ' ' + word : word; if (context.measureText(next).width > 340 && row) { context.fillText(row, cardX + 24, y); y += 20; row = word; } else row = next; }
                    if (row && y < 480) { context.fillText(row, cardX + 24, y); y += line.heading ? 27 : 21; }
                    if (y > 480) break;
                }
                context.fillStyle = ochre; context.beginPath(); context.arc(820, 526, 5, 0, Math.PI * 2); context.fill();
                context.fillStyle = cream; context.font = '600 27px "DM Sans"'; context.fillText(focusName, 840, 535);
                context.fillStyle = '#c1c8cc'; context.font = '400 13px "DM Sans"'; context.fillText('Posizione indicativa sul plastico · da verificare', 819, 570);
                if (time < 17.5) { context.fillStyle = 'rgba(215,173,91,.9)'; context.font = '600 14px "DM Sans"'; context.fillText('PASSAGGIO →', 820, 602); }
            }
            context.restore();
        } else {
            const alpha = ease((time - 21) / 1.15);
            context.fillStyle = `rgba(34,43,48,${0.94 * alpha})`;
            context.fillRect(0, 0, 1280, 720);
            context.globalAlpha = alpha;
            context.fillStyle = red; context.fillRect(0, 0, 1280, 7);
            context.fillStyle = ochre; context.fillRect(96, 188, 54, 4);
            context.fillStyle = '#bac2c6'; context.font = '600 16px "DM Sans"'; context.letterSpacing = '3px'; context.fillText('MUSEO DELLA RESISTENZA', 96, 235);
            context.letterSpacing = '0px'; context.fillStyle = cream; context.font = '700 51px "DM Sans"'; context.fillText('Ca’ di Malanca', 94, 313);
            context.fillStyle = cream; context.font = '500 28px "DM Sans"'; context.fillText('Aiutaci a ricostruire la storia', 97, 389);
            context.fillText('di questi luoghi', 97, 429);
            context.fillStyle = ochre; context.fillRect(97, 470, 48, 3);
            context.fillStyle = '#b7c0c5'; context.font = '600 15px "DM Sans"'; context.letterSpacing = '2px'; context.fillText('ANTEPRIMA DEL PROGETTO', 97, 508);
            context.globalAlpha = 1;
        }
        context.restore();
    }

    async function prepare() {
        if (prepared) return;
        while (!host.isReady()) await wait(100);
        initialDistance = host.fitDistance(startDirection) * 1.13;
        await document.fonts.load('600 23px "DM Sans"');
        const catalogResponse = await fetch('/plastico/content/catalog.local.json');
        if (!catalogResponse.ok) throw new Error('Il catalogo spaziale privato non è disponibile.');
        const catalog = await catalogResponse.json() as { points?: Array<{ title: string; label: string; position: [number, number, number]; position_status: string }> };
        if (!catalog.points?.length) throw new Error('Il catalogo spaziale locale è vuoto.');
        for (const point of catalog.points) {
            const position = new THREE.Vector3().fromArray(point.position); pointPositions.set(point.title, position); pointLabels.set(point.title, point.label);
        }
        for (const name of ['Cà di Malanca', 'Purocielo']) {
            const position = pointPositions.get(name);
            if (!position) throw new Error(`Il punto ${name} non è presente nel catalogo locale.`);
            addFocusMarker(name, position);
        }
        const mode = document.querySelector<HTMLSelectElement>('#poi-mode');
        if (mode && mode.value !== 'editor') {
            mode.value = 'editor';
            mode.dispatchEvent(new Event('change', { bubbles: true }));
        }
        const select = document.querySelector<HTMLSelectElement>('#map-select')!;
        select.value = 'M05';
        select.dispatchEvent(new Event('change', { bubbles: true }));
        const deadline = performance.now() + 30000;
        while (!document.querySelector<HTMLElement>('#map-registration-state')?.textContent?.startsWith('Registrazione revisionata')) {
            if (performance.now() > deadline) throw new Error('La calibrazione canonica M05 V03e non è risultata pronta.');
            await wait(100);
        }
        const projection = document.querySelector<HTMLInputElement>('#map-terrain')!;
        while (!projection.checked) {
            projection.checked = true;
            projection.dispatchEvent(new Event('change', { bubbles: true }));
            if (projection.checked) break;
            if (performance.now() > deadline) throw new Error('La carta M05 revisionata non ha completato il caricamento per la proiezione.');
            await wait(100);
        }
        const firstMarker = Array.from(document.querySelectorAll<HTMLButtonElement>('.poi-marker')).find(item => item.title === 'Cà di Malanca');
        firstMarker?.click();
        prepared = true;
        frame(0);
    }

    const codecs = () => ['video/mp4;codecs=avc1.42E01E', 'video/mp4;codecs=avc1.640028', 'video/mp4'].filter(type => MediaRecorder.isTypeSupported(type));
    window.cdmCine = { ready: () => host.isReady(), frame, prepare, codecs };
    void prepare().then(() => { status.textContent = `Scena pronta · ${cinematicTimeline.frameCount} fotogrammi · codec: ${codecs().join(', ') || 'H.264/MP4 non disponibile'}`; }).catch(error => { status.textContent = String(error); console.error(error); });
}
