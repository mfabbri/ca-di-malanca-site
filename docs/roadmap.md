# Roadmap autorevole — piano dopo la revisione architetturale
Aggiornamento: 30/12/2026 — T13a/T13b/T13b.1 e T13c funzionale accettati; T13c.1 verificato localmente sul modello, accettazione operatore pendente; T13d ha una revisione visiva locale parziale, con la correzione del blocco punto/carta verificata; T13e.1 ha catalogo locale e verifica integrata completati, mentre il contratto Me.Mo.Ri.A attende un campione revisionato; gate prestazionali avanzati obbligatori prima del rilascio pubblico; nessun rilascio pubblico autorizzato.

Stato del percorso editoriale/di rilascio: T01 circoscritto, lettura staging
T03a e controlli GitHub T02a verificati e da riusare senza ripetizioni. Il
piano Register.it attuale non prevede SSH né SFTP: dato confermato
dall’operatore, non da ricontrollare. FTP è il canale di propagazione scelto
per staging e produzione. L’esito del probe production si consulta nel
registro privato; non avviare run duplicate. L’automazione del rilascio FTP,
i controlli del workflow, audit/mapping durevoli e T07 end-to-end restano da
completare. Host, percorsi e credenziale comune sono già custoditi nel
registro privato e non vanno richiesti di nuovo (D91–D92).

| ID | Increment | Acceptance / exit criteria | Depends on |
|---|---|---|---|
| T00 | Repository consolidation | Roadmap, source preservation, routing, CLI/release guidance, exclusions and local review consolidated | — |
| T01 | Technical assessment — scoped assessment documented | The available evidence and its limits are assigned to gates. Do not repeat completed inventory/access checks; this does not certify unverified targets | — |
| T01a | Environment readiness — partial, residual checks only | Existing staging and review workflow are documented. Effective SQL isolation, recovery boundaries, parity and side effects remain operation-specific gaps; no blanket re-assessment | T01 |
| T01b | Identity and capability — scoped identity/read check passed; isolation residuals open | Staging identity and scoped read were verified under T03a. Keep capability/isolation checks limited to the operation that depends on them; do not repeat the successful read | T01a |
| T02 | Repository governance — offline scope approved | Roadmap, architecture and workflow rules accepted for offline T03; broader operational gates remain open | — |
| T02a | GitHub CI and environment gates — verified; automated deployment process remains open | PR/`main` CI, branch protection and environment-gate configuration are verified; do not repeat. D90–D92 fix FTP and the shared credential, with no manual file transfer. D93 fixes local tests → PR/CI → explicit `workflow_dispatch` selecting the successful `main` CI ZIP/commit/digest for staging → staging review → GitHub production approval → automatic promotion of the same ZIP. Prefer isolated private runner, backups and private audit/recovery record. Workflow and release checks remain to be implemented | T01b,T02 |
| T03 | Offline CLI foundation — integrated in main | Python package, command validation, timeouts and pagination; synthetic fixtures and mocked HTTP only | T02 (scoped approval) |
| T03a | Read-only integration — scoped check passed | Identity, read-only capability and a single-page read were verified within the approved scope; no writes or rendering certification | T03,T01b |
| T04 | Media management — local checks and limited trial | MIME/size validation, metadata, deduplication and mocked tests; any live write requires separate approval and durable audit/mapping | T03a,T02a |
| T05 | Draft management — planner e bridge locale integrati | Render and create/update draft by stable identity, dry run, conflict detection, no published overwrites, idempotency tests | T03,T04 |
| T06 | Editorial templates — code integrated; visual review partial | Exhibition, biography, place and event/news templates; responsive and accessible rendering still needs review | T05 |
| T07 | Selective promotion | Reviewed preview, immutable approved package, media/parent mapping, draft verification, separate revision-bound publication approval, conflict detection, audit and recovery | T05,T06,T02a |
| T08 | Pilot exhibition | Purocielo exhibition page with reviewed texts, media permissions, sources, mobile check and human publication approval | T07 |
| T09 | AI editorial workflow | Repeatable Codex workflow, examples and measured editorial time versus manual baseline | T08 |
| T10 | MCP adapter (optional) | Reuse CLI service layer; narrow capabilities and explicit approval for live mutations | T09 |
| T11 | Digital twin — partial; local model container checked and creator statement recorded, evidence manifest still pending | The expected asset is available outside Git; a read-only check confirmed its GLB 2.0 header and declared byte length match. The operator states they prepared the model and authorize the Ca’ di Malanca association to use it freely. No T11 evidence manifest or scale-tolerance reference was found in the supplied model collection/documentation. T12a measurements remain reusable; the reproducibility record is still pending. No new model work unless evidence shows a gap | separate track |
| T12 | Web 3D viewer — V08f source candidate | Browser navigation, accessible fallback including unavailable WebGL, reviewed visitor content, mobile performance and runtime asset handling | T11 |
| T12a | Functional V08f baseline — accepted by operator 26/12/2026 | Real ETC1S GLB (33.56 MiB) loads in 1.26 s; 2,000,151 triangles, 11 textures / draw calls, 12 Editor hotspots; original map overlay works; V03e calibration independently confirmed at 6 references, similarity RMS 11.3 mm / LOO 18.8 mm, affine RMS 9.7 mm / LOO 21.1 mm; no private assets or paths in Git. Residual: clean npm ci with trusted TLS, fullscreen and calibration persistence across origins | T12 |
| T13 | Historical atlas increments — in progress | T13a/b/b.1 and functional T13c accepted; continue timeline/card selection and source provenance/event links. Keep spatial registration, historical interpretation and editorial approval separate. T13f is an independent pre-public-release performance certification gate and does not block T13d, T13e or T15 | T12a,T11 |
| T13a | Historical map catalog and import — complete, operator accepted 27/12/2026 | Real M01–M07 catalog with stable IDs, source hashes and types; real assets remain outside Git; original/PDF consultation, side-by-side comparison and explicit review state | T12a |
| T13b | Map registration, overlay, mask and exchange — complete, operator accepted 27/12/2026 | Editor provisional unregistered overlays; per-card homologous points and similarity/affine fits; residual/RMS/LOO; non-destructive crop/masks; zoom/pan; origin-scoped storage and v2 JSON exchange across origins. Mask-only persistence and export are separate from transforms. Imports validate catalog/hash/polygon, do not approve external records and cannot replace canonical M05 V03e. Visitor gates unchanged. Operator PASS for M01–M07 consult/compare, M06 provisional overlay, refs/fits, crop/mask, Ctrl+F5, export/import and cross-origin replay/persistence. M05 11.3/18.8 mm similarity remains canonical. M06 82.7/196.9 mm similarity and 24.7/388.7 mm affine, four refs (two independent/two derived), remains unapproved. Test triangle is not historical content. | T13a |
| T13b.1 | Assisted cartographic preprocessing pilot — complete locally and operator reviewed 27/12/2026 | OpenCV preprocessing diagnostics reviewed for M01–M07. The M05 result is an image-space candidate only; matching did not establish reliable M05→M06 spatial registration. No automatic calibration, historical interpretation or Me.Mo.Ri.A. writeback. Source materials remain outside Git | T13a |
| T13c | Cartographic projection on 3D surface — functionally accepted; integration authorized after final repository checks | Project selected map onto GLB terrain using canonical M05 V03e unchanged; preserve GLB assets and crop/masks; toggle and opacity; handle depth, z-fighting and projection bounds; preserve viewer behavior. Operator functional acceptance, transform/projection/mask/calibration-isolation/regression tests, build, and targeted real-model A/B of the restored zenithal V08f overlay pass. Five-run desktop medians: load 1.72 s baseline / 1.34 s candidate (PASS, criterion ≤+5%); FPS 54.7 / 51.5 (94.1%, PASS, criterion ≥90%). Triangles 2,000,151 and draw calls 11 unchanged; texture counters stable across 20 toggles. Do not claim unmeasured p95, exact activation latency, long-task attribution, GPU bytes or physical-mobile results. M05 V03e unchanged; M06 remains unapproved; Editor/Visitor gates preserved. Advanced performance gates moved to T13f and remain mandatory before public release. | T13b,T11 |
| T13c.1 | Multi-card map overlay compatibility — locally verified on the real model; operator acceptance pending | On the real model, verify asset loading, card switching, and card-specific overlay behavior for supported image cards M01–M06, with per-card registration/mask state isolated and visible. Distinguish provisional image overlay from terrain projection: project onto terrain only when that card has an explicit supported transform; do not imply spatial alignment for an unregistered card. Record which cards are spatially registered and which remain Editor-only provisional overlays; rendering is not spatial or historical approval. Preserve canonical M05 V03e. M07 remains consultation-only unless an approved image derivative is provided. M06 remains unapproved unless its independent spatial evidence is reviewed. Operator visual acceptance and focused regression/build checks required; repeat T13f if the release bundle changes. Local check confirmed M01 explicit saved transform (unreviewed), M02 provisional overlay, M03/M04/M06 unregistered and not projected, and canonical M05 projection; M07 is a PDF consultation link, not an image overlay. GLB and map assets returned 200 with expected MIME types. Fixed implicit M05 transform reuse and PDF error messaging; test 43/43 and build pass | T13b,T13c,T11 |
| T13d | Interactive timeline and map selection — code implemented; partial visual review completed 29/12/2026; reviewed-data states pending | Automated checks cover approved-event filtering, stable catalog IDs, empty/unreviewed states and visitor/editor policy. Local visual review confirmed readable empty states and Editor/Visitor mode changes. It found and corrected a pending-point guard gap; a new unsaved point now blocks M01→M02 and shows the existing instruction. No reviewed event records are present in the catalogs currently loaded by the viewer. The operator reports that some historical records were validated elsewhere; locating/connecting that source and visually checking event-to-card links remain pending. Do not invent or infer records | T13c,T13c.1,T13a |
| T13e | Sources and historical links — source registry implemented; reviewed records pending | Stable source IDs resolve to citation/provenance and safe optional links; reviewed events link only to resolvable sources and catalogued cards. Keep historical interpretation and editorial approval distinct. Human review of real records remains pending | T13d |
| T13e.1 | Locality content data catalog — implemented and integrated visual review passed; Me.Mo.Ri.A import sample pending | `public/content/places.json` binds seven reviewed/publishable summaries and five empty states to the 12 stable IDs in the asynchronously loaded spatial catalog. Three cited sources resolve through `sources.json`. Validation checks model identity, exact spatial ID set, duplicates and eligible source states. Editor-local descriptions do not inherit fallback-summary citations. Visitor summaries require an eligible spatial point, eligible place content and all resolved eligible sources. Place descriptions remain separate from timeline events. Viewer tests 49/49, build PASS, and a deterministic check matched all 12 IDs. Integrated browser review showed the Cà di Malanca fallback with citations in Editor, the empty Piano di Sopra state, and Visitor gating while spatial points remain unreviewed. No reviewed Me.Mo.Ri.A sample is present in the checkout, so its external-to-local mapping, approval attribution and diff-preview contract remain pending; no importer compatibility or direct profile write is claimed | T13e,T13a |
| T13f | Local performance check complete for one isolated consolidated bundle; no public release authorization | Consolidated production preview: source base `90f6e67` plus the five preserved local changes; bundle SHA-256 `183A756A8E94A51F7C8BFCCB972635BB7C1F591574C2C25181CE88518242A1C7`. Playwright 1.66.1, Chrome 161.0.8219.4, desktop and emulated Pixel 7. Same-scene M05 raw RAF p95 off/on 16.7/16.7 ms on both profiles; mobile 600/599 intervals and FPS 60.00/59.90. Desktop activation 28.8 ms first, subsequent median 10.3 ms (n=10). Ten M05/M06 changes returned to projected M05 with no WebGL context loss; 12 textures, 11 draw calls, 2,000,151 triangles; GLB and map HTTP 200, no JS errors. Startup page long tasks 61/60/297/82 ms and one 50 ms task during card changes remain unattributed. GPU bytes unavailable; architect accepts observable resource/context stability for this local check. No approved numeric p95/activation thresholds. Physical mobile is out of scope by operator decision, with no physical PASS claimed. Retest if the release bundle differs; this result does not authorize public release. Details and lock/patch digests are in current-next-increment.md. | T13c; consolidated candidate |
| T15 | Me.Mo.Ri.A integration — local reviewed-evidence export implemented; importer contract pending | Explicit Editor-only download of a versioned JSON evidence package containing only reviewed/approved events and their resolved sources, citations and provenance. No network transfer or canonical profile writes. Confirm importer schema and approval attribution before claiming Me.Mo.Ri.A compatibility; place-content import is tracked separately in T13e.1 | T13e,T13e.1 |
| T14 | WebAR pilot | Marker calibration, device tests, tracking accuracy and recovery measured after historical content integration | T11,T13e |

### T12a — Functional baseline and standalone startup for V08f

Keep `plastico-viewer/` independently installable and runnable. Do not copy media with unresolved rights into the public repository.

- Install dependencies from the package lockfile, then pass `npm test` and `npm run build` in the package directory.
- Run the package in development and preview using assets already available in the local environment; keep those assets outside Git and the production build.
- Verify model, metadata, transcoder, map and legend loading, rendered geometry/textures, Editor points, visitor filtering, local storage merge, calibration compatibility, fullscreen behavior and navigation.
- Completion requires real-model/browser checks, passing automated tests/build, no private assets or operational paths tracked by Git, and operator acceptance of local persistence/calibration behavior.

Functional restoration check 2026-12-26: model, metadata, textures and catalog loaded in development and preview. The ETC1S model (33.56 MiB) loaded in 1.26 seconds; 2,000,151 triangles, 11 textures/draw calls and 12 Editor points were observed. Visitor mode remained filtered for unreviewed records. The operator confirmed V08f and cartographic registration; automatic calibration matched V03e at six independent references (similarity RMS 11.3 mm / LOO 18.8 mm; affine RMS 9.7 mm / LOO 21.1 mm). T12a is accepted. Residual checks: clean `npm ci` with trusted TLS, fullscreen and calibration persistence across origins. T13a/T13b/T13b.1 are accepted and closed.

T13a/T13b operator acceptance 27/12/2026: PASS for M01–M07 consultation/comparison, Editor provisional overlay, homologous refs and similarity/affine calculation, non-destructive crop/mask, Ctrl+F5 mask persistence, v2 export/import and cross-origin isolation/replay/persistence. Operator also reviewed real OpenCV previews. The triangle is test-only. M05 V03e similarity is 11.3/18.8 mm. M06 similarity is 82.7/196.9 mm and affine 24.7/388.7 mm from four references (two independent/two derived), with no approved spatial transform. Automated checks: 24 viewer tests, 255 repository Python tests, five pilot tests, build and diff check pass. Non-blocking improvements are persisting the selected card and more visible import feedback. Residuals: trusted-TLS clean npm ci, fullscreen and bundle-size warning.

T13b.1 pilot results: M05 original-to-derivative matching yielded 1,598 ratio matches, 1,585 inliers and 1.11 px image-space reprojection RMS at about 50.7% coverage. This supports a same-card image preprocessing candidate, not a new spatial calibration. M05-to-M06 matching yielded 20 matches/five inliers at about 5.5% target coverage; contrast-normalized matching yielded 16/five at about 1.1%. Matching did not establish reliable M05-to-M06 spatial registration. Edge/line and shape diagnostics do not establish map boundaries or section joins. No crop/warp is accepted automatically. The pilot keeps spatial registration, historical interpretation and Me.Mo.Ri.A. writeback separate and does not create a reviewed claim.

T13a/T13b/T13b.1 remain operator accepted and closed. T13c is functionally accepted and the operator has authorized repository integration after final checks. The zenithal 2D overlay regression was corrected by restoring V08f plane height/depth/order and verified by focused tests and a targeted real-model A/B. Integration evidence passes for load medians, FPS, stable texture counters, unchanged triangles/draw calls, 32 viewer tests, build and diff check. The implementation uses direct GPU projection in cloned Three.js materials, preserves canonical M05 V03e and the source GLB, and adds no dependency. T13d now reads the reviewed source catalog at runtime, follows catalog and mode changes, validates card references, hides unreviewed map details in Visitor, and blocks card changes while a point, mask or registration edit is pending. T13e adds a separate reviewed source catalog with stable IDs, citation/provenance fields and event references; the source and event JSON catalogs in the current checkout are empty. The operator reports that some historical records were validated elsewhere, but they have not been identified in viewer runtime data. T13f local checks are complete for the consolidated bundle identified in the roadmap table; p95 and activation values have no approved numeric thresholds, GPU bytes remain unavailable, and physical-mobile testing is out of scope by operator decision. Repeat the check if the release bundle differs. Real-record visual review remains pending, so T13d/T13e are not closed. Residual T11 closure reuses available model evidence and remains unverified. T15 (controlled Me.Mo.Ri.A integration) depends on T13e and its provenance/editorial approval; T14 (WebAR pilot) follows integration of historical content and closure of T11 prerequisites. No public deployment is authorized.

Sono disponibili strumenti locali per il controllo dei media, l'anteprima Gutenberg e la pianificazione delle bozze. Le modalità d'uso e i limiti sono nella [guida editoriale](editorial-local.md). I gate di integrazione, revisione e promozione restano applicabili.

Priority: the scoped T01 assessment and verified T02a GitHub controls are complete and must not be repeated. Only the documented T01a/T01b isolation and capability residuals remain, when relevant to an operation. The Register.it transport/deploy path, durable audit/mapping and T07 end-to-end promotion remain open. No production publishing until T07 gates are verified. T10 is optional; the T11–T15 digital-twin track is separate from the editorial MVP. T13f remains mandatory before public release of the 3D viewer. Offline approval does not grant live integration or deployment authorization.

## Preparazione locale del piano media

La pianificazione, la riconciliazione e il bridge bozze locali sono verificati
su fixture e HTTP simulato. Sei test unitari e un test end-to-end coprono
successi, rifiuti, mapping e audit. Backend, metadati, persistenza e gate per
eventuali scritture restano da verificare; i requisiti di approvazione separata
non cambiano.

## Stato riconciliato e sequenza operativa — 13/12/2026

| Incremento | Evidenza in main / storica | Residuo per uscita |
|---|---|---|
| T00 | PR #1 unita; repository consolidato | Governance operativa T02 distinta |
| T01/T01a/T01b | Assessment circoscritto, identità staging e lettura singola verificati | Nessuna ripetizione dell’assessment o della lettura riuscita. Restano solo i controlli documentati di isolamento/capability necessari a operazioni che ne dipendono |
| T02/T02a | Governance offline, CI, protezione `main` e configurazione environment verificate | Riutilizzare l’esito registrato privatamente del probe production, senza ripeterlo. FTP e credenziale comune sono fissati (D90/D91), nessun upload manuale (D92). Il flusso D93 parte dai test WordPress locali, seleziona con dispatch il run CI/ZIP/commit/digest per staging e promuove lo stesso ZIP dopo review e approvazione production. Workflow, backup/audit e rollback restano da implementare/collaudare |
| T03 | PR #9, package e CLI offline, fixture e 32 metodi di test in `tests/test_editorial_cli.py` | Fondazione implementata/integrata; esiti storici nel documento CLI, nessun nuovo run o certificazione del checkout locale |
| T03a | Read-only integration candidate and 10 simulated test methods | Not exposed as a live CLI command; identity, isolation and consent gates remain |
| T04 | Offline planning and reconciliation; six unit tests and one simulated end-to-end test | Backend persistence, rights and any live-write approval remain open |
| T05 | Draft preview and dry-run bridge; synthetic create/update, mappings and unchanged replay verified | Remote integration remains gated by T04 and the applicable environment checks |
| T06 | Six templates and PHP/JS tests; historical candidate 1.1.1 compared with Git version 1.1.0 | Visual review, demonstrations and editing remain open; parity is not asserted |
| T07–T09 | Contratti di promozione, guida recovery e metriche agenti disponibili | Nessun flusso di promozione/pubblicazione end-to-end attestato; T08/T09 aperti |
| T10–T15 | Pianificati (T10 opzionale) | Non bloccano MVP editoriale |

**Priorità attiva per la chiusura dei gate:** riusare evidenze già valide senza ripetere attività concluse. Consultare il registro privato per il probe production già eseguito; non avviare altre run. Verificare solo eventuali lacune residue di isolamento/capability richieste dalla specifica operazione; mantenere approvazione, audit e mapping come gate separati prima di ogni scrittura. Implementare il rilascio FTP automatizzato per Register.it, riusando target e credenziale già custoditi privatamente (D91–D92); non introdurre passaggi manuali FTP/File Manager. T04/T05 mantengono i propri prerequisiti; non riscrivere i planner già integrati.

**Percorso critico successivo:** non riaprire l’assessment T01 né i controlli GitHub T02a già verificati, e non ripetere probe o raccolta di host/credenziali. Implementare D93–D94: legame verificabile fra prove locali, commit, ZIP CI e digest; dispatch staging; runner isolato; lock per target; preflight, backup riletto e audit privato; upload delle sole differenze in ordine di dipendenza tramite file temporanei, hash e rinomina finale; verifica e rollback; promozione dello stesso artefatto dopo review e gate production. Prima delle operazioni live restano necessari audit/mapping durevoli e i soli controlli T01a/T01b pertinenti. T04/T06/T07 mantengono le proprie dipendenze editoriali; T08/T09 seguono. T10 è opzionale; il lavoro 3D segue il proprio percorso.

Le sezioni successive conservano evidenze e criteri storici; in caso di divergenza lo stato riconciliato sopra prevale per lo stato Git e la scelta del prossimo work package. I gate e i consensi circoscritti restano invariati.

## T03 — primo incremento offline verificato (evidenze storiche)

Su richiesta dell’operatore, predisposti localmente package Python 3.11+, `doctor`, `pages list/get`, configurazione di esempio senza segreti e trasporto HTTP esclusivamente simulato. Verificati 27 test: target/identità, HTTPS/origine, redirect rifiutati, errori auth/HTTP, timeout senza retry, paginazione limitata e consistente, ID duplicati, contenuto Gutenberg e comandi CLI. Eseguiti anche i tre comandi con fixture sintetiche. Nessun accesso di rete o credenziale reale; il timeout è un contratto verificato sul mock, non un collaudo di socket/TLS reali.

All'epoca codice e test erano esclusi dalla PR documentale; ora sono integrati tramite PR #9. [Riproduzione e limiti](cli-offline.md). T03a, T02a e gate di scrittura/pubblicazione restano aperti. Il blocco del tema T06 non impedisce il percorso offline.

## T04 — prova di fattibilità media

La prova circoscritta ha mostrato immagini e video in una galleria e un
documento con visualizzazione, zoom e download; una miniatura video è rimasta
incompleta. T04 resta parziale: i risultati non attestano l’intera libreria,
diritti, integrazione, revoca o prestazioni del backend.

| Area | Risultato acquisito | Limite |
|---|---|---|
| Link diretti e visualizzatori | Risultati diversi fra modalità di visualizzazione; foto e video non sempre disponibili | La risposta tecnica non certifica la resa |
| Galleria immagini/video | Foto e video visibili nelle prove esaminate | Audio e ricerca temporale restano da verificare |
| Documenti | Una copia autorizzata è stata visualizzata, ingrandita e scaricata | Il risultato non si estende a documenti riservati o altre copie |
| Spazio usato dal backend | È stata acquisita una misura circoscritta dopo la prova | Non rappresenta il risparmio netto, database, cache o banda complessiva |

Persistenza e restrizioni di condivisione sono state verificate nel perimetro
esaminato. Nessuna modifica di produzione è stata eseguita; identità, mapping,
hash e audit operativi restano fuori dal repository. La prova non certifica
funzioni a pagamento o integrazione completa con la libreria media.

Restano da verificare audio e ricerca temporale, rinnovo/revoca dei riferimenti,
prestazioni e cache, accessibilità, diritti, versionamento e recupero. Ogni
promozione richiede revisione umana, manifest, mapping, ripristinabilità e
approvazioni separate per bozza e pubblicazione. T04 non completa T03/T07.

Le fonti tecniche pubbliche consultate all’epoca restano distinte dai risultati
del collaudo; le caratteristiche vanno riconvalidate prima di una nuova scelta.

## Preparazione tema T06 — 06/12/2026

Su richiesta dell'operatore sono stati preparati sei template editoriali, pattern Gutenberg e navigazione condivisa. Contratti e parser dei blocchi sono stati verificati offline; rendering, editing, responsive design e confronto visivo restano da validare. Fonti e diritti media sono ancora in revisione; i pattern usano segnaposto. [Criteri e verifiche](template-editoriali.md).

Questa preparazione non completa T05/T06 né sblocca T07: CLI, pipeline,
revisione e approvazioni al rilascio restano distinte.

Una prova successiva ha verificato sei bozze, comportamento ripetibile senza
duplicati e conservazione dei contenuti preesistenti. Il confronto desktop/mobile
ha rilevato una differenza di rendering; layout e navigazione sono stati
osservati senza overflow. Una correzione grafica è stata ricontrollata.
Contenuti e media restano segnaposto; editing e rendering con dati reali non
sono certificati. T06 resta parziale.

La verifica Gutenberg successiva ha coperto modifica, salvataggio, riapertura e
ripristino esatto sulle bozze di prova; i contenuti restano preservati. La
modifica diretta dei blocchi e la resa nel canvas visuale non sono certificate.
T06 resta parziale; [dettagli e limiti](template-editoriali.md).

Il riesame architetturale ha confermato coerenza del candidato locale, senza
dimostrare parità con la versione di rilascio o validazione visuale dei blocchi.
Le nuove letture e modifiche richiedono verifiche e approvazioni distinte.
 [Perimetro e criteri](template-editoriali.md).

Un inventario tecnico locale ha verificato sei bozze, sei template e i file
del candidato; i contenuti preesistenti sono rimasti invariati. Il controllo
non completa T03/T06 né prova l’editor visuale o la parità del tema di rilascio.
Nuove letture o modifiche mantengono gate separati. [Esiti e limiti](template-editoriali.md).

Confronto offline successivo concluso: baseline del child e fonti della prova riconciliate; il pacchetto TT4 è riferimento grafico, mentre il parent TT3 del candidato è coerente con le evidenze già acquisite. Raccomandato mantenerlo, preservando blank e assenza di front-page sostitutiva, e predisporre un contratto di regressione offline. Migrazione TT4 solo come incremento separato. Nessuna nuova richiesta ai siti o modifica tema/DB. [Allineamento e limiti](template-editoriali.md#confronto-offline-con-baseline-e-parent); T06 resta parziale.

Contratto di regressione TT3 implementato: test offline per sei template/mapping/pattern, blank ereditato dal parent revisionato, assenza di override home e isolamento della front page; 18 casi negativi superati. Incremento limitato a test/fixture e documentazione, senza modifiche WordPress o accessi remoti. [Contratto e riproduzione](contratto-regressione-tt3.md). T06 resta parziale per i limiti di editing/rendering e contenuti già dichiarati.

Serializzazione JavaScript core verificata offline mantenendo TT3: 15 fixture,
240 blocchi, 12 cicli modifica/ripristino e quattro casi negativi PASS.
Questo non certifica esperienza editoriale visuale o pubblicabilità; T06 resta
parziale. [Verifiche e gate](serializzazione-gutenberg.md).

Il confronto successivo ha rilevato divergenze sostanziali dalla baseline
storica; la versione non era pronta per il rilascio. T06 resta parziale.
[Esiti e prossimo incremento](serializzazione-gutenberg.md).

### Prossimo incremento T06: revisione della prova e demo

Il candidato locale 1.1.0 ha superato hash, confronti visivi e controlli
offline/parser/contratto TT3. Una versione candidata 1.1.1 è stata riconciliata
su 18 file (13 aggiunte, tre modifiche, nessuna rimozione); test di baseline,
otto casi negativi, runtime, serializer core e lint PASS. L’esito non certifica
parità di rilascio o revisione visuale. [Perimetro e risultato](template-editoriali.md).

La prova D41/D42 ha verificato una versione candidata 1.1.1 su 18 file; sei
template e le personalizzazioni esaminate sono rimasti coerenti. La revisione
visuale e le bozze restano distinte; T06 è parziale. Questo esito non autorizza
altri rilasci. [Metodo, esito e limiti](template-editoriali.md).

1. Revisione operatore aggiornata su desktop/mobile; l’approvazione precedente
   non certifica lo stato successivo del tema.
2. Verificare recuperabilità, mapping e collisioni prima di nuove bozze; nessun
   overwrite dei contenuti esistenti.
3. Verificare rendering, editing visuale, precedenza Site Editor e media sui
   nuovi template. Fonti e diritti restano da revisionare.
4. Mantenere distinti CLI T03/T03a, gate T02a/T05/T07 e futura pubblicazione. Questa prova non completa la pipeline o T06 e non autorizza produzione.

### Revisione editoriale circoscritta

Sono state preparate e revisionate proposte editoriali circoscritte; le
correzioni successive restano limitate alle revisioni esaminate. T06 e queste
proposte sono perimetri distinti. Fonti e diritti storici restano da verificare.

Prossimo incremento: revisione aggiornata su desktop/mobile, completamento delle
informazioni di visita e revisione umana dei contenuti storici. Ogni correzione
successiva richiede confronto e verifica; approvazioni precedenti non si
estendono automaticamente a nuove revisioni. Promozione e pubblicazione restano
separate; T03/T06/T07 non sono completati da questa prova.

## Sequenza storica dopo la revisione — 05/12/2026 (superata per stato Git e priorità)

1. Assegnare le evidenze e le lacune di T01 senza ripetere verifiche concluse.
2. Completare T01a/T01b per isolamento e capability; eventuali modifiche
   richiedono un’autorizzazione circoscritta.
3. T03 offline è integrato; ogni integrazione live mantiene gate separati.
4. Completare T02a e audit/mapping prima delle scritture T04/T05; mantenere
   distinti revisione, promozione, pubblicazione e rendering.

La roadmap definisce piano e dipendenze, non concede nuove autorizzazioni.
Valgono le decisioni circoscritte nel [decision log](decision-log.md): prove
offline o storiche non autorizzano nuove operazioni o pubblicazioni.

## Stato storico T00 — 05/12/2026

Documentazione consolidata e integrata tramite revisione Git autorizzata. La
governance risultava ancora pendente in quel checkpoint. Nessuna configurazione
Git persistente fu modificata.

- Il checkout Git e l’installazione locale sono ambienti distinti; il checkout
  contiene solo sorgenti e documentazione. La presenza dei file non certifica
  funzionamento dell’applicazione o sincronizzazione dei contenuti.
- Nessun tema o contenuto remoto fu modificato. La CLI editoriale non era ancora
  implementata; integrazione Git e operazioni applicative avevano autorizzazioni
  separate.
- T01 resta parziale con verifiche operatore; T01a/T01b/T02a/T03 non sbloccati dal consolidamento.

## Evidenze storiche preservate — 17–18 ottobre 2026

Fonte integrale: [roadmap storica](wordpress-git/roadmap.md); originali locali
in [history](history/README.md). Non ripetere confronti solo per ricostruire
risultati già registrati; ricontrollare le condizioni attuali prima di un rilascio.

- I file sorgente forniti dall’operatore coincidevano con la baseline di
  riferimento in confronti ripetuti. La provenienza e la cronologia precedente
  erano dichiarazioni dell’operatore, non verifiche attuali.
- I controlli storici dei sorgenti non rilevarono configurazioni o chiavi nei
  nomi esaminati; ciò non equivale a una scansione completa dei contenuti o
  della cronologia futura.
- Le capacità dell’ambiente e del trasporto non furono certificate; lo stato
  attuale è non verificato.
- Le prove locali dell’epoca rilevarono un limite di runtime prima dell’accesso
  ai dati. Non furono modificate ACL, importati dati o avviati servizi; lo stato
  attuale non è verificato.
- Rimangono necessari backup aggiornato, rollback praticabile, candidato rivisto e autorizzazione prima di qualsiasi rilascio.

## Riferimenti di progetto

Leggere [current-next-increment](current-next-increment.md), poi solo sezioni necessarie e [indice playbook](../.codex/playbooks/README.md). Architettura per CLI/rendering; environments per isolamento; deployment per CI/CD/promozione; assessment per evidenze T01; decision-log solo per decisioni pertinenti. Questi documenti dettagliano contratti, non introducono roadmap parallele.

## Avanzamento storico T01 — 05/12/2026

**Parziale.** Evidenze e limiti sono assegnati ai gate pertinenti. Sviluppo T03
offline resta separato dalle verifiche d’integrazione; D17 e i requisiti di
isolamento restano applicabili.

Le verifiche circoscritte D18/D19 e l’inventario D20, oltre all’analisi e alla
proposta D21, sono concluse. Nessun contenuto è stato modificato né è stato
superato un gate di scrittura.

Prossimo passo: revisione editoriale della proposta, conferma delle informazioni
e verifica di diritti/fonti. Ogni bozza richiede autorizzazione separata; nessun
overwrite automatico del pubblicato. Il consolidamento documentale non approva
scritture o promozioni.

## T04 - riconciliazione metadati offline

Il contratto CDM1 associa l’identità al digest dei metadati. Il convertitore
locale ricostruisce snapshot da record simulati, rifiutando divergenze e
duplicati. Il test d’integrazione verifica creazione simulata e riuso; non
verifica byte o persistenza su un backend reale.

## T04 - inventario importato offline

La CLI converte esportazioni in snapshot dopo controlli su paginazione,
identità e metadati. Test sintetici verificano il percorso e i conflitti.
Completezza e persistenza su un backend reale restano da verificare.
Procedura nella [guida editoriale](editorial-local.md).

## T05/T07 - riconciliazione e pianificazione offline

La CLI riconcilia bozze da snapshot e valida manifest e piani di promozione
con riferimenti espliciti. Test sintetici per drift, conflitti e mapping.
Nessuna promozione o pubblicazione eseguita. Procedura nella
[guida editoriale](editorial-local.md).

## T07 - riscrittura e controllo pubblicazione offline

Il renderer riscrive i riferimenti supportati usando il piano validato.
Il controllo separato della pubblicazione verifica la revisione della bozza
e l'hash proposto. Test sintetici per drift e riferimenti residui.
Nessuna scrittura live. Procedura nella [guida](editorial-local.md).

## Riconciliazione dopo la revisione architetturale

T04 blocca il recupero di intenti ambigui con hash differente e conflitti
di mapping prima dell’applicazione. T07 blocca collisioni di ID, destinazioni
non canoniche e riferimenti residui nei contenuti verificati. I test sono
sintetici; non attestano un’operazione reale.

Questo percorso critico descrive un checkpoint precedente ed è superato dallo
stato riconciliato all’inizio della roadmap: T01 circoscritto, T03a lettura e
controlli GitHub T02a già verificati non vanno ripetuti. Restano i residui
T01a/T01b pertinenti, il trasporto Register.it, audit/mapping e T07. I test
offline non autorizzano operazioni reali.

