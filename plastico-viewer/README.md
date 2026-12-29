# Plastico viewer source

Code-only consolidation of the V09c viewer. The repository intentionally does not include the model, census scans, photos, map, legend, deployment manifest, credentials, or operator backups.

Media, relation, event and source catalogs are empty safe placeholders. Timeline v2 events use stable source IDs; `content/sources.json` stores citation, provenance, source URL and separate review/publication state. Historical map metadata is versioned in `src/historyMaps.ts`; it contains stable IDs, original SHA-256 values, source kind and review state, but no private files. A runtime release needs a separately reviewed asset package, verified rights and spatial review, a fresh manifest, the administrator-only WordPress gateway, an accessible fallback, and measured mobile performance. Do not deploy this source-only package as a replacement for the current staging build.

The visitor catalog only displays positions with spatial and editorial review plus explicit approval. Editor and census data stay local to the browser. The historical timeline accepts only reviewed, approved events with source references. Tests use synthetic records and are not historical evidence.

## Local checks

```powershell
npm ci
npm test
npm run build
```

`npm run build` validates the source bundle. The 3D model and other runtime assets are intentionally absent from this repository.

## Local functional viewer

Set `CDM_PLASTICO_PRIVATE_ROOT` in the local PowerShell session to the existing private plastico workspace, then run `npm run dev`. After `npm run build`, stop dev and run `npm run preview` to check the production bundle. The local Vite config serves the original GLB, Basis files, census media, historical maps M01–M07 and catalog directly from that workspace; it does not copy them into this repository or the build output. The environment variable and its value must remain local.

In the viewer, M05 retains the canonical V03e similarity calibration. Other cards can be previewed in Editor while unregistered; they are not treated as aligned until the operator saves a spatial transform. Per-card masks can be saved independently without asserting alignment. Export registrations and masks to versioned JSON to carry them between origins; localStorage remains origin scoped. Imported registrations are unreviewed, M05 registration imports are ignored, and source image hashes are validated. M05's `map.webp` is the established calibration derivative and the original JPEG is available separately. Original scans are not altered; no PDF raster derivative is created.
