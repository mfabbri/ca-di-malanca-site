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

From the repository root in PowerShell, derive the private asset workspace from the root of the current drive, then start the viewer:

```powershell
$env:CDM_PLASTICO_PRIVATE_ROOT = Join-Path $PWD.Drive.Root 'CaDiMalanca\plastico'
Set-Location .\plastico-viewer
npm.cmd run dev
```

Open `http://localhost:5173/plastico/`. The private workspace is the `CaDiMalanca\plastico` directory at the root of the drive containing this checkout (for example, when the checkout is on `D:`, the workspace resolves to `D:\CaDiMalanca\plastico`). The local Vite config expects the exported model at `export/webhd_v08/CaDiMalanca_Plastico_v08_WebHD_etc1s_final.glb`, Basis files under `viewer/public/basis`, census media under `viewer/public/census`, historical maps under `cartografia/originali`, and the spatial catalog at `deployment/v09c_review/src/catalogSeed.ts`. It serves those files directly; it does not copy them into this repository or the build output. Keep the environment variable and private asset files local.

If the page says “Modello non disponibile”, stop the existing Vite process with Ctrl+C and restart it from the commands above in the same PowerShell window. Confirm that the asset middleware is active by checking the GLB response from a second PowerShell window:

```powershell
(Invoke-WebRequest -Method Head 'http://127.0.0.1:5173/plastico/models/CaDiMalanca_Plastico_v08_WebHD_etc1s_final.glb').Headers['Content-Type']
```

The response must be `model/gltf-binary`. If it is `text/html`, the running server is not serving the private asset route; do not treat the page's HTTP 200 as a successful model load.

For a production-bundle preview, keep the same PowerShell session (and therefore the variable), run `npm run build`, stop the dev server with Ctrl+C, then run `npm.cmd run preview`. Open `http://127.0.0.1:4173/plastico/`.

T13d timeline events and source records are loaded separately from this repository's `public/content/timeline.json` and `public/content/sources.json`; they are not read from the private asset workspace. A visible model therefore does not imply that historical records are present or approved in the local timeline catalogs.

In the viewer, M05 retains the canonical V03e similarity calibration. Other cards can be previewed in Editor while unregistered; they are not treated as aligned until the operator saves a spatial transform. Per-card masks can be saved independently without asserting alignment. Export registrations and masks to versioned JSON to carry them between origins; localStorage remains origin scoped. Imported registrations are unreviewed, M05 registration imports are ignored, and source image hashes are validated. M05's `map.webp` is the established calibration derivative and the original JPEG is available separately. Original scans are not altered; no PDF raster derivative is created.

## Browser automation and mobile emulation

The cinematic video workflow already provisioned Playwright 1.66.1 and its
Chromium browser in a private runner outside this repository. The final video
used headless Chrome with the workstation's D3D11 GPU path. Do not infer that
Playwright is missing just because it is absent from this package's
`package.json`, and do not install a second copy or browser into this checkout.

For a browser check, reuse the existing private runner and browser cache from
the cinematic demo's private operator notes/session. Set
`PLAYWRIGHT_BROWSERS_PATH` to that runner's `browsers` directory, then invoke
its local Playwright CLI or Node scripts. Keep the runner root and private
asset root out of Git, logs, and public documentation. If the private notes or
runner cannot be located, stop and ask the operator instead of installing or
guessing a replacement.
An import failure from another Node runtime or working directory is a module
resolution failure; it is not evidence that the configured runner is absent.
Run Node scripts from the runner root and use Playwright's named ESM exports,
for example `import { chromium, devices } from 'playwright'`. An error such as
`does not provide an export named 'default'` points to the import form or module
resolution; it does not mean that Playwright or its browser is missing.

PowerShell discovery and version check (the private asset root must already be
set in this shell):

```powershell
$runnerRoot = Join-Path $env:CDM_PLASTICO_PRIVATE_ROOT 'demo/tools/cinema-runner'
$env:PLAYWRIGHT_BROWSERS_PATH = Join-Path $runnerRoot 'browsers'
$playwrightCli = Join-Path $runnerRoot 'node_modules/.bin/playwright.cmd'
& $playwrightCli --version
```

Start the viewer with the existing local Vite workflow and private assets, then
run any Playwright script from `$runnerRoot` so Node resolves its local
`playwright` package. A reproducible mobile-like Chromium context can be
created with `browser.newContext({ viewport: { width: 390, height: 844 },
deviceScaleFactor: 3, isMobile: true, hasTouch: true })`; record these exact
settings with the result. The values define an emulation profile, not a named
or measured physical phone.

For responsive/mobile emulation, create a fresh Playwright browser context
with an explicit device descriptor or explicit viewport, device scale factor,
mobile mode, and touch support. Record the chosen profile and browser version
with the results. The named Playwright `Pixel 7` descriptor uses a 412×839
viewport, DPR 2.625, mobile mode, and touch; record the actual values reported
by the context rather than relying only on the descriptor name.

For T13f, first consolidate the available viewer changes in one isolated
candidate, build it once, and record the production bundle digest. Measure M05
projection off/on on that same bundle, with the same scene and profile. A
historical baseline-versus-candidate comparison is separate evidence and does
not certify a later consolidated bundle. If the bundle changes after sampling,
build and measure the new bundle again. Use the configured preview command
`npm run preview` with its default port 4173; do not append a bare port number,
which Vite can interpret as a positional root directory.

Before sampling, open the preview route `http://127.0.0.1:4173/plastico/` and
confirm the page, GLB, and M05 image return HTTP 200. Do not add `?embed=1` to
the performance URL. In a fresh context, wait for the canvas and model-ready
state (`#webgl-fallback` hidden and `#stats` showing triangles), then select
Editor, switch to top view, open `.map-overlay-panel`, select M05, enable the
map overlay and terrain projection, and confirm the first activation sample
appears before measuring. Retain the bundle digest, browser version, viewport,
DPR, touch setting, warmup and raw frame interval count. The in-page frame p95
is only a rolling 120-frame display; collect a separate fixed-window raw RAF
sample for the recorded p95. Page-wide long-task observations are not
automatically attributable to the projection. Texture counters and context
loss checks do not expose GPU memory bytes. Do not run a frame
capture/recording while measuring frame times or activation latency, because
video capture changes the workload.

Emulation can check layout, touch-oriented interaction, rendering fallback,
and comparative timing under the desktop's emulated viewport. It still runs on
desktop hardware and must never be labelled as a physical-device measurement.
For the current T13f scope, physical-mobile testing is excluded by operator
decision (D87); do not report a physical-device PASS. If a future release uses
a different bundle, repeat the applicable checks against that bundle. The
T13f local result does not itself authorize public release.
