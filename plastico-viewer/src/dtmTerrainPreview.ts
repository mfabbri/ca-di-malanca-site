import * as THREE from 'three';

type TerrainData = {
    schema_version: string;
    vertices: number[][];
    indices: number[];
};

export function parseTerrainData(value: unknown): TerrainData {
    if (!value || typeof value !== 'object') throw new Error('Dati DTM mancanti');
    const data = value as Partial<TerrainData>;
    if (data.schema_version !== '1.0' || !Array.isArray(data.vertices)
        || !Array.isArray(data.indices) || data.indices.length % 3 !== 0
        || data.vertices.length < 3) throw new Error('Mesh DTM non valida');
    if (!data.vertices.every(v => Array.isArray(v) && v.length === 5
        && v.every(Number.isFinite))) throw new Error('Vertici DTM non validi');
    if (!data.indices.every(i => Number.isInteger(i) && i >= 0 && i < data.vertices!.length)) {
        throw new Error('Indici DTM non validi');
    }
    return data as TerrainData;
}

export function createDtmTerrainPreview(
    scene: THREE.Scene,
    disableHistoryOverlay: () => void,
) {
    const checkbox = document.querySelector<HTMLInputElement>('#dtm-terrain-preview')!;
    const status = document.querySelector<HTMLElement>('#dtm-terrain-status')!;
    const material = new THREE.MeshStandardMaterial({
        roughness: 1,
        metalness: 0,
        side: THREE.DoubleSide,
    });
    const mesh = new THREE.Mesh(new THREE.BufferGeometry(), material);
    mesh.renderOrder = 20;
    mesh.frustumCulled = false;
    mesh.visible = false;
    scene.add(mesh);
    let loaded = false;

    const texture = new THREE.TextureLoader().load(
        import.meta.env.BASE_URL + 'content/dtm-terrain-test.svg',
        result => {
            result.colorSpace = THREE.SRGBColorSpace;
            result.generateMipmaps = true;
            result.minFilter = THREE.LinearMipmapLinearFilter;
            material.map = result;
            material.needsUpdate = true;
        },
        undefined,
        () => { status.textContent = 'Texture DTM non disponibile.'; },
    );

    fetch(import.meta.env.BASE_URL + 'content/dtm-terrain-test.json')
        .then(response => {
            if (!response.ok) throw new Error(`HTTP ${response.status}`);
            return response.json();
        })
        .then(parseTerrainData)
        .then(data => {
            const positions = data.vertices.flatMap(v => [v[0]!, v[1]!, v[2]!]);
            const uvs = data.vertices.flatMap(v => [v[3]!, v[4]!]);
            mesh.geometry.dispose();
            mesh.geometry = new THREE.BufferGeometry();
            mesh.geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
            mesh.geometry.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2));
            mesh.geometry.setIndex(data.indices);
            mesh.geometry.computeVertexNormals();
            mesh.geometry.computeBoundingSphere();
            loaded = true;
            status.textContent = checkbox.checked
                ? 'Superficie DTM 3D attiva: fasce bianche riempite, quote fuori campione approssimate.'
                : 'Prova DTM pronta; attivala per mostrare il riempimento scenografico.';
        })
        .catch(error => {
            checkbox.checked = false;
            status.textContent = `Prova DTM non disponibile: ${String(error)}`;
        });

    checkbox.addEventListener('change', () => {
        if (checkbox.checked) {
            if (document.querySelector<HTMLSelectElement>('#poi-mode')?.value !== 'editor') {
                checkbox.checked = false;
                status.textContent = 'La prova DTM è disponibile solo in Editor.';
                return;
            }
            disableHistoryOverlay();
            status.textContent = 'Superficie DTM 3D attiva: fasce bianche riempite, quote fuori campione approssimate.';
        } else {
            mesh.visible = false;
            status.textContent = 'Prova DTM disattivata.';
        }
    });

    return {
        update() {
            if (document.querySelector<HTMLInputElement>('#map-on')?.checked
                || document.querySelector<HTMLInputElement>('#map-terrain')?.checked) {
                checkbox.checked = false;
            }
            mesh.visible = checkbox.checked && loaded
                && document.querySelector<HTMLSelectElement>('#poi-mode')?.value === 'editor';
        },
        dispose() {
            scene.remove(mesh);
            mesh.geometry.dispose();
            texture.dispose();
            material.dispose();
        },
    };
}
