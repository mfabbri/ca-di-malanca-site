# Plastico viewer source

Code-only consolidation of the V09c viewer. The repository intentionally does not include the model, census scans, photos, map, legend, deployment manifest, credentials, or operator backups.

The empty catalog, media, relation, and timeline data are safe placeholders. A runtime release needs a separately reviewed asset package, verified rights and spatial review, a fresh manifest, the administrator-only WordPress gateway, an accessible fallback, and measured mobile performance. Do not deploy this source-only package as a replacement for the current staging build.

The visitor catalog only displays positions with spatial and editorial review plus explicit approval. Editor and census data stay local to the browser. The historical timeline accepts only reviewed, approved events with source references. Tests use synthetic records and are not historical evidence.

## Local checks

```powershell
npm ci
npm test
npm run build
```

`npm run build` validates the source bundle. The 3D model and other runtime assets are intentionally absent from this repository.

## Local functional viewer

Set `CDM_PLASTICO_PRIVATE_ROOT` in the local PowerShell session to the existing private plastico workspace, then run `npm run dev`. After `npm run build`, run `npm run preview` to check the production bundle. The local Vite config serves the original GLB, Basis files, census media and catalog directly from that workspace; it does not copy them into this repository or the build output. The environment variable and its value must remain local.
