import test from 'node:test';
import assert from 'node:assert/strict';
import { apply, composeCrop, diagnose, fit } from '../src/calibration.ts';

const square = [
  {label:'A',u:.1,v:.1,x:0,z:0},
  {label:'B',u:.9,v:.1,x:8,z:0},
  {label:'C',u:.1,v:.9,x:0,z:8},
  {label:'D',u:.9,v:.9,x:8,z:8},
];

test('similarity accepts two independent points and reports LOO only when available', () => {
  const pair = fit(square.slice(0,2), 1, false);
  assert.ok(Math.abs(apply(pair,.1,.1)[0]) < 1e-8);
  assert.equal(diagnose(square.slice(0,2),1,false).looAvailable,false);
  assert.equal(diagnose(square.slice(0,3),1,false).looAvailable,true);
});

test('affine rejects collinear points and computes LOO with four references', () => {
  const collinear = [0,1,2,3].map(i=>({label:String(i),u:i/3,v:i/3,x:i,z:i}));
  assert.throws(()=>fit(collinear,1,true),/collineari/);
  const result = diagnose(square,1,true);
  assert.equal(result.looAvailable,true);
  assert.ok(result.rms < 1e-8);
});

test('crop composition preserves original image coordinates', () => {
  const transform = [2,0,1,0,3,-1];
  const crop = [.2,.1,.8,.9];
  const composed = composeCrop(transform,crop);
  const croppedUV = [.35,.4];
  const sourceUV = [crop[0]+croppedUV[0]*(crop[2]-crop[0]),crop[1]+croppedUV[1]*(crop[3]-crop[1])];
  const a=apply(composed,...croppedUV),b=apply(transform,...sourceUV);
  assert.ok(Math.hypot(a[0]-b[0],a[1]-b[1])<1e-12);
  assert.throws(()=>composeCrop(transform,[.8,0,.2,1]),/Ritaglio non valido/);
});

test('canonical M05 transform remains read-only when projection is composed', () => {
  const canonical = Object.freeze([1.25,0,.2,0,1.25,-.1]);
  const before = [...canonical];
  const projected = composeCrop(canonical,[.1,.2,.9,.8]);
  assert.deepEqual(canonical,before);
  assert.notDeepEqual(projected,canonical);
});
