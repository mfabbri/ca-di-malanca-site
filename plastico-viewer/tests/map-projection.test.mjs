import test from 'node:test';
import assert from 'node:assert/strict';
import * as THREE from 'three';
import { apply, composeCrop } from '../src/calibration.ts';
import { configureCalibratedMapPlane, createMapOverlayMaterial, createMapPlaneMatrix, mapOverlayRenderOrder, mapTextureUvAtWorld, projectionAlpha, MapProjectionMaterialBinding, createMapProjectionUniforms } from '../src/mapProjection.ts';

test('zenithal overlay preserves V08f draw-through material and order', () => {
  const material = createMapOverlayMaterial();
  assert.equal(material.depthTest, false);
  assert.equal(material.depthWrite, false);
  assert.equal(material.transparent, true);
  assert.equal(mapOverlayRenderOrder, 90);
  material.dispose();
});

test('calibrated overlay keeps V08f elevation without changing projected X/Z UVs', () => {
  const group = new THREE.Group();
  const plane = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial());
  group.add(plane);
  const transform = [1.8, -.4, 2, .25, 1.1, -3];
  configureCalibratedMapPlane(group, plane, transform, [0, 0, 1, 1]);
  assert.equal(group.position.y, 0.34);
  const [x, z] = apply(transform, .4, .6);
  const atRelief = mapTextureUvAtWorld(new THREE.Vector3(x, 0.1, z), plane.matrixWorld);
  const aboveRelief = mapTextureUvAtWorld(new THREE.Vector3(x, 2, z), plane.matrixWorld);
  assert.ok(atRelief);
  assert.deepEqual(atRelief, aboveRelief);
  plane.geometry.dispose();
  plane.material.dispose();
});

test('projection matrix inverts the registered transform, crop and image-to-texture V orientation', () => {
  const transform = [1.8, -.4, 2, .25, 1.1, -3];
  const crop = [.2, .1, .8, .9];
  const croppedImageUv = [.35, .6];
  const composed = composeCrop(transform, crop);
  const world = apply(composed, ...croppedImageUv);
  const plane = createMapPlaneMatrix(transform, crop);
  const uv = mapTextureUvAtWorld(new THREE.Vector3(world[0], 0, world[1]), plane);
  assert.ok(uv);
  assert.ok(Math.abs(uv[0] - croppedImageUv[0]) < 1e-10);
  assert.ok(Math.abs(uv[1] - (1 - croppedImageUv[1])) < 1e-10);
});

test('projection excludes world points outside the cropped map bounds', () => {
  const transform = [2, 0, 0, 0, 2, 0];
  const plane = createMapPlaneMatrix(transform, [.25, .25, .75, .75]);
  assert.equal(mapTextureUvAtWorld(new THREE.Vector3(-.6, 0, 0), plane), null);
});

test('projection alpha respects both the map mask and operator opacity', () => {
  assert.equal(projectionAlpha(0, .45), 0);
  assert.equal(projectionAlpha(.5, .4), .2);
  assert.equal(projectionAlpha(1, 2), 1);
});

test('M05 transform remains unchanged when a projection matrix is created', () => {
  const canonical = Object.freeze([1.25, 0, .2, 0, 1.25, -.1]);
  const before = [...canonical];
  createMapPlaneMatrix(canonical, [.1, .2, .9, .8]);
  assert.deepEqual(canonical, before);
});

test('material binding clones arrays, injects stable shader hooks, and fully restores source materials', () => {
  const sourceA = new THREE.MeshBasicMaterial();
  const sourceB = new THREE.MeshStandardMaterial();
  const mesh = new THREE.Mesh(new THREE.BufferGeometry(), [sourceA, sourceB]);
  const root = new THREE.Group();
  root.add(mesh);
  const uniforms = createMapProjectionUniforms();
  const binding = new MapProjectionMaterialBinding(uniforms);
  binding.setEnabled(root, true);
  const projected = mesh.material;
  assert.ok(Array.isArray(projected));
  assert.notEqual(projected[0], sourceA);
  assert.notEqual(projected[1], sourceB);
  const shader = {
    uniforms: {},
    vertexShader: '#include <common>\nvoid main(){\n#include <project_vertex>\n}',
    fragmentShader: '#include <common>\nvoid main(){\n#include <map_fragment>\n}',
  };
  projected[0].onBeforeCompile(shader, {});
  assert.match(shader.vertexShader, /vCdmWorldPosition/);
  assert.match(shader.fragmentShader, /cdmProjectionMap/);
  assert.match(shader.fragmentShader, /step\(0\.025, vCdmWorldPosition\.y\)/);
  assert.match(shader.fragmentShader, /dFdx\(vCdmWorldPosition\)/);
  assert.match(shader.fragmentShader, /texture2D\(cdmProjectionMap/);
  assert.doesNotMatch(shader.vertexShader, /beginnormal_vertex/);
  assert.equal(shader.uniforms.cdmProjectionOpacity, uniforms.opacity);
  for (let i = 0; i < 20; i++) {
    binding.setEnabled(root, false);
    assert.equal(mesh.material[0], sourceA);
    binding.setEnabled(root, true);
    assert.equal(mesh.material[0], projected[0]);
  }
  binding.setEnabled(root, false);
  assert.equal(mesh.material[0], sourceA);
  assert.equal(mesh.material[1], sourceB);
  binding.dispose();
  sourceA.dispose();
  sourceB.dispose();
  mesh.geometry.dispose();
});
