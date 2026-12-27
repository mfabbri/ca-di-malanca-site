# Preprocessing cartografico assistito — pilot locale

Il tool crea diagnostiche riproducibili per fonti storiche raster e per la
prima pagina PDF. Non modifica gli originali e non crea una registrazione
cartografica sul plastico.

## Runtime

Python 3.13 (64 bit) e `opencv-python-headless==4.12.0.88`, fissato in
`requirements.txt`. Usare un virtualenv conservato nel workspace privato,
fuori dal checkout; non installare pacchetti nel Python globale.

## Esecuzione PowerShell

Impostare `$privateRoot` sulla root locale privata che contiene `cartografia`,
`viewer` e `tools`, poi:

```powershell
$venv = Join-Path $privateRoot 'tools\cartography-preprocess-venv'
py -3.13 -m venv $venv
& (Join-Path $venv 'Scripts\python.exe') -m pip install -r 'tools\cartography\requirements.txt'
& (Join-Path $venv 'Scripts\python.exe') -m unittest discover -s 'tools\cartography' -p 'test_*.py' -v
& (Join-Path $venv 'Scripts\python.exe') 'tools\cartography\preprocess.py' `
  --input-dir (Join-Path $privateRoot 'cartografia\originali') `
  --output-dir (Join-Path $privateRoot 'cartografia\preprocess-pilot\run-001') `
  --m05-baseline (Join-Path $privateRoot 'viewer\public\census\map.webp')
```

Output directory must be fresh or empty. The CLI writes only derived previews,
diagnostic overlays, `manifest.json` and `summary.md`. Re-run with a new run
directory to preserve prior results. PDF rasterization uses `pdftoppm` if it is
available on PATH and bounds the raster to `--max-side` pixels (default 2400).

## Interpretation contract

- CLAHE is a readability preview; Canny, Hough, quadrilateral candidates and
  ORB/RANSAC are diagnostics. They can select labels, borders or repeated
  symbols and are not trusted geographic correspondences.
- A perspective matrix is an image-space candidate only. It never writes to
  the viewer’s Three.js registration, calibration, hotspot coordinates or
  visitor content.
- The M05→existing V03e derivative comparison is same-card preprocessing
  evidence only. M06 needs independently verified homologous points and human
  review. The CLI never approves it.
- Provenance uses stable map IDs and a versioned namespace, source/derivative
  SHA-256, software/parameters and explicit `not_performed` status for spatial
  registration, historical interpretation and Me.Mo.Ri.A. No writeback.
- Keep all generated private images, manifests and operational paths outside
  Git. The tests use synthetic fixtures only.
