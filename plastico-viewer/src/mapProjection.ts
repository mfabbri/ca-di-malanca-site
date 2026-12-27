import * as THREE from 'three';
import { composeCrop } from './calibration.ts';
import type { Transform } from './calibration.ts';

export type ProjectionUniform<T> = { value: T };
export type MapProjectionUniforms = {
    map: ProjectionUniform<THREE.Texture | null>;
    worldToMap: ProjectionUniform<THREE.Matrix4>;
    opacity: ProjectionUniform<number>;
};

export const mapOverlayRenderOrder = 90;

export function createMapOverlayMaterial(): THREE.MeshBasicMaterial {
    return new THREE.MeshBasicMaterial({
        transparent: true,
        opacity: 0.45,
        depthTest: false,
        depthWrite: false,
        side: THREE.DoubleSide,
    });
}

export function createMapProjectionUniforms(): MapProjectionUniforms {
    return {
        map: { value: null },
        worldToMap: { value: new THREE.Matrix4() },
        opacity: { value: 0.45 },
    };
}

/** Matrix used by the existing flat overlay; image V is top-down while texture V is bottom-up. */
export function createMapPlaneMatrix(t: Transform, crop: [number, number, number, number]): THREE.Matrix4 {
    const [a, b, c, d, e, f] = composeCrop(t, crop);
    return new THREE.Matrix4().set(
        a, -b, 0, c + (a + b) / 2,
        0, 0, 1, 0,
        d, -e, 0, f + (d + e) / 2,
        0, 0, 0, 1,
    );
}

/** Preserve the V08f screen overlay elevation while using the calibrated X/Z transform. */
export function configureCalibratedMapPlane(
    group: THREE.Group,
    plane: THREE.Mesh,
    transform: Transform,
    crop: [number, number, number, number],
): void {
    group.position.set(0, 0.34, 0);
    group.rotation.set(0, 0, 0);
    plane.matrixAutoUpdate = false;
    plane.matrix.copy(createMapPlaneMatrix(transform, crop));
    plane.matrixWorldNeedsUpdate = true;
    group.updateMatrixWorld(true);
}

export function mapTextureUvAtWorld(world: THREE.Vector3, planeWorld: THREE.Matrix4): [number, number] | null {
    const local = world.clone().applyMatrix4(planeWorld.clone().invert());
    const u = local.x + 0.5;
    const v = local.y + 0.5;
    return u >= 0 && u <= 1 && v >= 0 && v <= 1 ? [u, v] : null;
}

export function projectionAlpha(maskAlpha: number, opacity: number): number {
    return THREE.MathUtils.clamp(maskAlpha, 0, 1) * THREE.MathUtils.clamp(opacity, 0, 1);
}

const vertexPars = /* glsl */`
varying vec3 vCdmWorldPosition;
`;

const fragmentPars = /* glsl */`
uniform sampler2D cdmProjectionMap;
uniform mat4 cdmWorldToMap;
uniform float cdmProjectionOpacity;
varying vec3 vCdmWorldPosition;
`;

const projectionFragment = /* glsl */`
{
    vec4 cdmMapLocal = cdmWorldToMap * vec4(vCdmWorldPosition, 1.0);
    vec2 cdmMapUv = cdmMapLocal.xy + vec2(0.5);
    vec3 cdmPositionDx = dFdx(vCdmWorldPosition);
    vec3 cdmPositionDy = dFdy(vCdmWorldPosition);
    float cdmDxLength = length(cdmPositionDx);
    float cdmDyLength = length(cdmPositionDy);
    vec3 cdmGeometricNormal = cross(cdmDxLength > 0.0 ? cdmPositionDx / cdmDxLength : vec3(0.0), cdmDyLength > 0.0 ? cdmPositionDy / cdmDyLength : vec3(0.0));
    float cdmNormalLength = length(cdmGeometricNormal);
    float cdmUpFacing = cdmNormalLength > 1e-8 ? abs(cdmGeometricNormal.y) / cdmNormalLength : 0.0;
    float cdmInBounds = step(0.0, cdmMapUv.x) * step(cdmMapUv.x, 1.0) * step(0.0, cdmMapUv.y) * step(cdmMapUv.y, 1.0);
    vec4 cdmMapColor = texture2D(cdmProjectionMap, clamp(cdmMapUv, 0.0, 1.0));
    float cdmSurface = step(0.025, vCdmWorldPosition.y) * step(0.72, cdmUpFacing);
    float cdmAlpha = cdmMapColor.a * cdmProjectionOpacity * cdmInBounds * cdmSurface;
    diffuseColor.rgb = mix(diffuseColor.rgb, cdmMapColor.rgb, cdmAlpha);
}
`;

function patchShader(shader: Parameters<THREE.Material['onBeforeCompile']>[0], uniforms: MapProjectionUniforms) {
    if (!shader.vertexShader.includes('#include <project_vertex>') || !shader.fragmentShader.includes('#include <map_fragment>')) {
        throw new Error('Shader Three.js non compatibile con la proiezione cartografica');
    }
    shader.uniforms.cdmProjectionMap = uniforms.map;
    shader.uniforms.cdmWorldToMap = uniforms.worldToMap;
    shader.uniforms.cdmProjectionOpacity = uniforms.opacity;
    shader.vertexShader = shader.vertexShader
        .replace('#include <common>', `#include <common>\n${vertexPars}`)
        .replace('#include <project_vertex>', `#include <project_vertex>
vec4 cdmWorld = vec4(transformed, 1.0);
#ifdef USE_BATCHING
cdmWorld = batchingMatrix * cdmWorld;
#endif
#ifdef USE_INSTANCING
cdmWorld = instanceMatrix * cdmWorld;
#endif
cdmWorld = modelMatrix * cdmWorld;
vCdmWorldPosition = cdmWorld.xyz;`);
    shader.fragmentShader = shader.fragmentShader
        .replace('#include <common>', `#include <common>\n${fragmentPars}`)
        .replace('#include <map_fragment>', `#include <map_fragment>\n${projectionFragment}`);
}

export class MapProjectionMaterialBinding {
    private root: THREE.Object3D | null = null;
    private readonly clones = new Map<THREE.Material, THREE.Material>();
    private readonly bindings = new Map<THREE.Mesh, { source: THREE.Material | THREE.Material[]; projected: THREE.Material | THREE.Material[] }>();
    private readonly uniforms: MapProjectionUniforms;

    constructor(uniforms: MapProjectionUniforms) { this.uniforms = uniforms; }

    setEnabled(root: THREE.Object3D | null, enabled: boolean): void {
        if (root !== this.root) {
            this.restore();
            this.disposeClones();
            this.root = root;
        }
        if (!root || !enabled) {
            this.restore();
            return;
        }
        root.traverse(object => {
            if (!(object instanceof THREE.Mesh)) return;
            const existing = this.bindings.get(object);
            if (existing && object.material === existing.projected) return;
            const source = existing && object.material === existing.source ? existing.source : object.material;
            const projected = Array.isArray(source)
                ? source.map(material => this.cloneMaterial(material))
                : this.cloneMaterial(source);
            this.bindings.set(object, { source, projected });
            object.material = projected;
        });
    }

    dispose(): void {
        this.restore();
        this.disposeClones();
        this.root = null;
    }

    private cloneMaterial(source: THREE.Material): THREE.Material {
        let clone = this.clones.get(source);
        if (clone) return clone;
        clone = source.clone();
        const previousCompile = clone.onBeforeCompile.bind(clone);
        clone.onBeforeCompile = (shader, renderer) => {
            previousCompile(shader, renderer);
            patchShader(shader, this.uniforms);
        };
        const previousKey = clone.customProgramCacheKey.bind(clone);
        clone.customProgramCacheKey = () => `${previousKey()}|cdm-map-projection-v1`;
        clone.needsUpdate = true;
        this.clones.set(source, clone);
        return clone;
    }

    private restore(): void {
        for (const [mesh, binding] of this.bindings) {
            if (mesh.material === binding.projected) mesh.material = binding.source;
        }
        this.bindings.clear();
    }

    private disposeClones(): void {
        for (const clone of this.clones.values()) clone.dispose();
        this.clones.clear();
    }
}
