import * as THREE from 'three';

export function createMeasurements(scene: THREE.Scene, sidebar: HTMLElement, modelFile: () => string) {
    const panel = document.createElement('details');
    panel.className = 'measure-panel';
    panel.innerHTML = `<summary>Misurazioni metriche</summary>
      <label class="check"><input type="checkbox" id="measure-active">Modalità misurazione</label>
      <p>Doppio clic su A e B. Un terzo doppio clic avvia una nuova misura.</p>
      <label>AprilTag A</label><select id="measure-a"></select>
      <label>AprilTag B</label><select id="measure-b"></select>
      <button id="measure-tags" disabled>Misura tra AprilTag</button>
      <pre id="measure-result" aria-live="polite">Seleziona due punti</pre>
      <button id="measure-clear">Azzera misura</button>
      <button id="measure-export" disabled>Esporta misura JSON</button>
      <p class="note">Metri del plastico, non del territorio. Distanza rettilinea, non lungo il terreno.</p>`;
    sidebar.prepend(panel);
    const activeBox = panel.querySelector<HTMLInputElement>('#measure-active')!;
    const aSelect = panel.querySelector<HTMLSelectElement>('#measure-a')!;
    const bSelect = panel.querySelector<HTMLSelectElement>('#measure-b')!;
    const result = panel.querySelector<HTMLElement>('#measure-result')!;
    const exportButton = panel.querySelector<HTMLButtonElement>('#measure-export')!;
    const tagsButton = panel.querySelector<HTMLButtonElement>('#measure-tags')!;
    const mode = sidebar.querySelector<HTMLSelectElement>('#poi-mode')!;
    const group = new THREE.Group();
    scene.add(group);
    const geom = new THREE.SphereGeometry(0.008, 12, 8);
    const matA = new THREE.MeshBasicMaterial({color: 0xff5555, depthTest: false});
    const matB = new THREE.MeshBasicMaterial({color: 0x55ccff, depthTest: false});
    const aMarker = new THREE.Mesh(geom, matA);
    const bMarker = new THREE.Mesh(geom, matB);
    const lineGeom = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(), new THREE.Vector3()]);
    const line = new THREE.Line(lineGeom, new THREE.LineBasicMaterial({color: 0xffdd66, depthTest: false}));
    line.frustumCulled = false;
    group.add(aMarker, bMarker, line);
    for (const obj of group.children) { obj.visible = false; obj.renderOrder = 101; }
    let a: THREE.Vector3 | null = null;
    let b: THREE.Vector3 | null = null;
    let tagNames: string[] | null = null;
    let tags = new Map<string, THREE.Vector3>();
    function clear() {
        a = b = null; tagNames = null;
        for (const obj of group.children) obj.visible = false;
        result.textContent = 'Seleziona due punti'; exportButton.disabled = true;
    }
    function values() {
        if (!a || !b) return null;
        const d = b.clone().sub(a);
        const horizontal = Math.hypot(d.x, d.z);
        return {distance_3d_m: d.length(), horizontal_m: horizontal, delta_height_m: d.y,
            slope_percent: horizontal > 1e-9 ? 100*d.y/horizontal : null,
            slope_degrees: d.length() > 1e-9 ? THREE.MathUtils.radToDeg(Math.atan2(d.y, horizontal)) : null};
    }
    function show() {
        if (!a) return;
        aMarker.position.copy(a); aMarker.visible = true;
        if (!b) { result.textContent = 'A acquisito (rosso). Seleziona B.'; return; }
        bMarker.position.copy(b); bMarker.visible = true;
        lineGeom.setFromPoints([a,b]); line.visible = true;
        const v = values()!;
        const fmt = (n: number | null) => n === null ? 'n.d.' : n.toFixed(5);
        result.textContent = `A: ${tagNames?.[0] ?? 'rosso'}\nB: ${tagNames?.[1] ?? 'azzurro'}\n3D: ${fmt(v.distance_3d_m)} m\nOrizz.: ${fmt(v.horizontal_m)} m\nΔh B-A: ${fmt(v.delta_height_m)} m\nPendenza: ${fmt(v.slope_percent)} %\nAngolo: ${fmt(v.slope_degrees)}°`;
        exportButton.disabled = false;
    }
    function capture(p: THREE.Vector3) {
        if (!a || b) { clear(); a = p.clone(); } else b = p.clone();
        show();
    }
    function setTags(refs: Map<string, THREE.Vector3>) {
        tags = refs;
        for (const select of [aSelect,bSelect]) {
            select.replaceChildren();
            for (const name of tags.keys()) select.add(new Option(name,name));
        }
        bSelect.selectedIndex = Math.min(1, tags.size-1);
        tagsButton.disabled = tags.size < 2;
    }
    activeBox.addEventListener('change', () => {
        if (!activeBox.checked) clear();
    });
    mode.addEventListener('change', () => { activeBox.checked = false; clear(); });
    tagsButton.addEventListener('click', () => {
        const p = tags.get(aSelect.value), q = tags.get(bSelect.value);
        if (!p || !q || aSelect.value === bSelect.value) { clear(); result.textContent = 'Scegli due marker diversi'; return; }
        activeBox.checked = true; activeBox.dispatchEvent(new Event('change'));
        clear(); a = p.clone(); b = q.clone(); tagNames = [aSelect.value,bSelect.value]; show();
    });
    panel.querySelector('#measure-clear')!.addEventListener('click', clear);
    exportButton.addEventListener('click', () => {
        if (!a || !b) return;
        const data = {schema_version:'1.0', model_id:'camalanca-plastico-v08', model_file:modelFile(), coordinate_system:'gltf_y_up', units:'meters', review_status:'unreviewed', method:tagNames ? 'apriltag_centers' : 'surface_raycast', tag_names:tagNames, a:a.toArray(), b:b.toArray(), ...values()};
        const url = URL.createObjectURL(new Blob([JSON.stringify(data,null,2)], {type:'application/json'}));
        const link = document.createElement('a'); link.href=url; link.download='camalanca-measurement-v08.json'; link.click(); setTimeout(() => URL.revokeObjectURL(url),1000);
    });
    return {active: () => activeBox.checked, capture, clear, setTags};
}
