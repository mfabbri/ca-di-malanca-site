# Roadmap autorevole — piano dopo la revisione architetturale
Aggiornamento: 27/12/2026 - accettazione operatore T13a/T13b/T13b.1 registrata; residui distinti dai gate editoriali/live.

| ID | Increment | Acceptance / exit criteria | Depends on |
|---|---|---|---|
| T00 | Repository consolidation | Roadmap unica, originali preservati, routing, playbook CLI/staging/CI-CD, esclusioni e revisione locale; documentazione integrata con PR #1, merge e7088de | — |
| T01 | Technical assessment — partial | Inspect active theme, WordPress version, site URL, REST endpoints and available operator access; document evidence, authentication/staging limits and their operational gates. Close assessment only with each limit assigned; closure does not validate targets | — |
| T01a | Staging readiness / provisioning if needed | Verify existing staging first; protected remote WordPress with shared DB and distinct table sets/prefixes per operator decision D17, separate effective user tables, writable media and application identities; verify actual SQL privilege boundaries/residual shared access; HTTPS, mobile access, theme/plugin parity, no indexing, no outbound production integrations; provision or change only with scoped approval | T01 |
| T01b | Environment access | Verify REST authentication, distinct least-privilege accounts and target isolation; document capability matrix. If credentials are missing, prepare only with specific approval and defined custody/revocation | T01a |
| T02 | Repository governance — offline scope approved | Roadmap, architecture, workflow and secrets rules accepted only for T03 offline; broader operational/CI/CD gates remain open | — |
| T02a | CI/CD foundation — configurazione verificata, probe staging riuscito, production pending | GitHub Actions CI and trusted-ref staging workflow, separate environment secrets, manual production approval gate verified against plan, deployment method validated | T01b,T02 |
| T03 | Offline CLI foundation — integrata in main | Python package, doctor, pages list/get, nonsecret configuration, target validation, timeouts, pagination; synthetic fixtures and mocked HTTP only, no live access or credentials | T02 (scoped approval) |
| T03a | Read-only staging integration — identità, capability e singola pagina di prova verificate live | Validate T03 against verified staging identity/authentication/capabilities with minimal fields and explicit live-test consent; no writes, no rendering certification | T03,T01b |
| T04 | Media management — controlli locali e trial Drive parziali | Explicit upload, MIME/size validation, alt text, captions, deduplication by tracked identity, mock tests; live writes only with scoped approval and durable audit/mapping | T03a,T02a |
| T05 | Draft management — planner e bridge locale integrati | Render and create/update draft by stable identity, dry run, conflict detection, no published overwrites, idempotency tests | T03,T04 |
| T06 | Editorial templates — codice integrato, collaudo staging parziale | Exhibition, biography, place, event/news; native Gutenberg-compatible blocks, responsive and accessible rendering verified on staging | T05 |
| T07 | Selective promotion | Protected mobile staging preview; immutable approved package, media/parent mapping, production draft verification, explicit revision-bound publish, conflict detection, audit and recovery; end-to-end staging test | T05,T06,T02a |
| T08 | Pilot exhibition | Purocielo exhibition page with reviewed texts, media permissions, sources, mobile check and human publication approval | T07 |
| T09 | AI editorial workflow | Repeatable Codex workflow, examples and measured editorial time versus manual baseline | T08 |
| T10 | MCP adapter (optional) | Reuse CLI service layer; narrow capabilities and explicit approval for live mutations | T09 |
| T11 | Digital twin | Obtain and validate scaled model of 224 × 137 cm plastico, rights and performance | separate track |
| T12 | Web 3D viewer — V08f source candidate | Browser navigation, accessible fallback including unavailable WebGL, reviewed visitor content, mobile performance and runtime asset handling | T11 |
| T12a | Functional V08f baseline — accepted by operator 26/12/2026 | Real ETC1S GLB (33.56 MiB) loads in 1.26 s; 2,000,151 triangles, 11 textures / draw calls, 12 Editor hotspots; original map overlay works; V03e calibration independently confirmed at 6 references, similarity RMS 11.3 mm / LOO 18.8 mm, affine RMS 9.7 mm / LOO 21.1 mm; no private assets or paths in Git. Residual: clean npm ci with trusted TLS, fullscreen and calibration persistence across origins | T12 |
| T13 | Historical atlas increments | Reviewed historical map catalog and registration, overlays, timeline and sources | T12a |
| T13a | Historical map catalog and import — complete, operator accepted 27/12/2026 | Real M01–M07 catalog with stable IDs, source hashes and types; private assets served in place; original/PDF consultation and readable side-by-side comparison; review state explicit; no private media in Git | T12a |
| T13b | Map registration, overlay, mask and exchange — complete, operator accepted 27/12/2026 | Editor provisional unregistered overlays; per-card homologous points and similarity/affine fits; residual/RMS/LOO; non-destructive crop/masks; zoom/pan; origin-scoped storage and v2 JSON exchange across origins. Mask-only persistence and export are separate from transforms. Imports validate catalog/hash/polygon, do not approve external records and cannot replace canonical M05 V03e. Visitor gates unchanged. Operator PASS for M01–M07 consult/compare, M06 provisional overlay, refs/fits, crop/mask, Ctrl+F5, export/import and cross-origin replay/persistence. M05 11.3/18.8 mm similarity remains canonical. M06 82.7/196.9 mm similarity and 24.7/388.7 mm affine, four refs (two independent/two derived), remains unapproved. Test triangle is not historical content. | T13a |
| T13b.1 | Assisted cartographic preprocessing pilot — complete locally and operator reviewed 27/12/2026 | OpenCV CLI processed real M01–M07 privately; reproducible before/after, contrast, edge/line/quad and feature-match diagnostics plus provenance manifest. M05 image-space candidate only. No reliable M05→M06 spatial match; no auto calibration, historical interpretation or Me.Mo.Ri.A. writeback. All originals and derivatives remain private. | T13a |
| T14 | WebAR pilot | Marker calibration, device tests, tracking accuracy and recovery measured | T11,T13 |
| T15 | Me.Mo.Ri.A integration | Export reviewed evidence with provenance, editorial approval, no coupling to canonical profile writes | T13 |

### T12a — Functional baseline and standalone startup for V08f

Make `plastico-viewer/` independently installable and runnable. Keep this work local to the source package; do not copy media with unresolved rights into the public repository.

- Install dependencies from the package lockfile, then pass `npm test` and `npm run build` in the package directory.
- Run `npm run dev` and `npm run preview` from the package directory with `CDM_PLASTICO_PRIVATE_ROOT` set in the local shell. The local-only Vite config serves original private assets in place; it must not copy them into the checkout or production build.
- Verify successful HTTP responses and correct MIME types for the real GLB, AprilTag metadata, Basis transcoder JavaScript/WASM, map, legend and census photos. Compare the served GLB bytes with the original.
- Verify rendered 3D geometry and KTX2 textures in both servers; all 12 original UUIDs and coordinates in local Editor mode; visitor filtering for unreviewed content; localStorage merge without overwrite; map calibration compatibility; embedded/fullscreen behavior and navigation.
- Completion requires the real asset/browser checks in dev and preview, passing automated tests/build, no private assets or operational paths tracked by Git, and operator acceptance of retained localStorage/calibration behavior. Interface-only or fixture-only checks do not complete T12a.

Functional restoration check 2026-12-26: local Vite middleware serves existing model/Basis/census files in place and the private V09c catalog. HTTP and browser checks passed in dev and preview: 33.56 MiB ETC1S model loaded in 1.26 seconds; model rendered with 2,000,151 triangles, 11 textures and 11 draw calls; 12 UUID-backed points appeared in Editor; visitor mode remained filtered because the source records are unreviewed. Served GLB SHA-256 matched the export and both deployment copies. The operator confirmed V08f, all 12 localities and cartographic registration; automatic calibration matched V03e at six independent references (similarity RMS 11.3 mm / LOO 18.8 mm; affine RMS 9.7 mm / LOO 21.1 mm). T12a is accepted. Residual checks: clean `npm ci` after trusted TLS is restored, fullscreen in the operator browser, and calibration persistence across different origins. T13a + T13b are the current local implementation and await operator visual acceptance.

T13a/T13b operator acceptance 27/12/2026: PASS for M01–M07 consultation/comparison, Editor provisional overlay, homologous refs and similarity/affine calculation, non-destructive crop/mask, Ctrl+F5 mask persistence, v2 export/import and cross-origin isolation/replay/persistence. Operator also reviewed real OpenCV previews. The triangle is test-only. M05 V03e similarity is 11.3/18.8 mm. M06 similarity is 82.7/196.9 mm and affine 24.7/388.7 mm from four references (two independent/two derived), with no approved spatial transform. Automated checks: 24 viewer tests, 255 repository Python tests, five pilot tests, build and diff check pass. Non-blocking improvements are persisting the selected card and more visible import feedback. Residuals: trusted-TLS clean npm ci, fullscreen and bundle-size warning.

T13b.1 pilot results: Python 3.13 isolated environment, OpenCV 4.12.0, all private real M01–M07 processed without changing sources. Outputs include CLAHE readability previews, Canny edges, Hough line overlays, quadrilateral candidates, ORB/RANSAC match images, M05 perspective candidate, summary and a versioned SHA-256 provenance manifest, all outside Git. Existing M05 derivative `map.webp` content hash is verified and the catalogue hash corrected; the prior mistyped hash is retained only as an import compatibility alias. M05 original→V03e derivative yields 1,598 ratio matches, 1,585 inliers, 1.11 px image-space reprojection RMS, about 50.7% coverage; this supports a same-card image preprocessing candidate, not a new spatial calibration. M05→M06 has 20 ratio matches and five inliers with about 5.5% target coverage; CLAHE has 16 matches, five inliers and about 1.1% target coverage. Automatic feature matching therefore did not improve M06 registration and is rejected as a spatial candidate. Edge/line and quad output is diagnostic only: a candidate does not establish a map boundary or section join. M07 PDF page one is rasterized to the configured maximum side for diagnosis. No crop/warp is accepted automatically. Pilot contract carries stable map/provenance IDs, source and derivative hashes, processing parameters, status and separated `spatialRegistration`, `historicalInterpretation`, and `me.mori.a` fields; no writeback or reviewed claim.

T13a/T13b/T13b.1 are operator accepted. T13c has not started and needs separately defined exit criteria for the remaining timeline/source objective. T14 remains blocked by partial T11 and incomplete parent T13; T15 remains dependent on T13. No later implementation increment is eligible until that scope is selected in a separate roadmap decision.

Sono disponibili strumenti locali per il controllo dei media, l'anteprima Gutenberg e la pianificazione delle bozze. Le modalità d'uso e i limiti sono nella [guida editoriale](editorial-local.md). I gate di integrazione, revisione e promozione restano applicabili.

Priority: T01–T09 including T01a, T01b and T02a. All three are MVP gates. No production publishing until T07 gates verified. T10 optional; T11–T15 are deferred and must not block publishing. T02 approval remains limited to offline T03; code availability does not grant live integration, CI/CD implementation or production deployment authorization.

## Preparazione locale del piano media

`media check`/`media plan` validano i file, identificano create/reuse e generano il piano; il collegamento ai media riusabili e `media reconcile` sono verificati offline. `camalanca.media_apply.apply_media_plan` accetta un uploader iniettato, ricontrolla i byte, persiste intent/mapping/audit atomicamente e si arresta su esiti ambigui; il percorso ledger è fornito dal chiamante e deve restare fuori dal repository. `camalanca.media_rest.WordPressMediaUploader` fornisce un adattatore HTTPS esplicito, non collegato alla CLI: verifica prima l'identità anonima del sito, poi account e capability `upload_files`, e carica multipart senza seguire redirect. Sei test unitari e un test end-to-end con HTTP simulato coprono upload, rifiuti essenziali, mapping e audit persistenti in un ledger temporaneo. Il bridge bozze locali T05 è stato verificato separatamente via WP-CLI su campione sintetico. Restano da validare la configurazione backend e dei metadati necessaria alla riconciliazione, la custodia effettiva del ledger e i gate per qualsiasi scrittura reale; i gate per staging restano invariati.

## Stato riconciliato e sequenza operativa — 13/12/2026

| Incremento | Evidenza in main / storica | Residuo per uscita |
|---|---|---|
| T00 | PR #1 unita; repository consolidato | Governance operativa T02 distinta |
| T01/T01a/T01b | Accessi e prove staging storicamente documentati | Chiudere assessment, isolamento effettivo, account e capability; non ripetere riscontri validi |
| T02/T02a | Governance offline approvata; PR #21 unita a `main` (`84cc66d`). `verify` sulla PR PASS; run `Offline CI #3` sul merge verde. Poiché `ci.yml` non accetta `workflow_dispatch`, `verify` è stato attivato tramite evento `pull_request` generato da commit vuoto `fe3b39f`, senza modifiche file. Ruleset attivo `Protect main`: PR obbligatoria, check `verify` strict, zero approvazioni PR intenzionali. Workflow [environment-gate-probe.yml](../.github/workflows/environment-gate-probe.yml) attivo, solo manuale e no-deploy | `staging`: solo branch `main`, nessun tag, admin bypass disattivato, nessun reviewer. `production`: solo `main`, nessun tag, admin bypass disattivato, reviewer `mfabbri`, `prevent_self_review=false` per decisione intenzionale dell’unico manutentore; l’approvazione production resta obbligatoria e le credenziali di approvazione restano separate da quelle di Codex. Il probe non è stato eseguito: in Actions selezionare il workflow, branch `main`, eseguire prima `staging` e poi una run separata per `production`, che attende l’approvazione `mfabbri`. Il probe verifica solo il gate GitHub e non accede al sito o effettua deploy. Restano da validare metodo di deploy e configurazione separata delle credenziali; backend audit/mapping e gate T01b/T03a restano aperti |
| T03 | PR #9, package e CLI offline, fixture e 32 metodi di test in `tests/test_editorial_cli.py` | Fondazione implementata/integrata; esiti storici nel documento CLI, nessun nuovo run o certificazione del checkout locale |
| T03a | `src/camalanca/staging.py`, `verify_staging`, 10 metodi di test simulati; usa `?rest_route=` | Non esposto come comando live della CLI; target, isolamento, custodia, capability e collaudo HTTPS reale con consenso specifico ancora da verificare |
| T04 | `media check`, `media plan`, riconciliazione offline recovered/missing/conflict; collegamento ai media `reuse`; orchestratore `apply_media_plan` con uploader iniettato, verifica byte, ledger mapping/audit atomico e recupero intent solo da snapshot aggiornato; uploader WP REST HTTPS esplicito e non collegato alla CLI; sei test unitari e uno end-to-end con HTTP simulato | Configurazione backend e metadati per riconciliazione; custodia effettiva del ledger; diritti e test Drive residui; gate T01b/T02a/T03a e consenso specifico prima di scritture staging |
| T05 | PR #10; `preview`, `draft --dry-run`, bridge `scripts/editorial/local-draft.php`; blocchi immagine da mapping media `reuse` inclusi nel contenuto hashato; flusso CLI end-to-end verificato su fixture; apply locale WP-CLI sintetico create/update, mapping/fingerprint/audit persistenti, ripetizione `unchanged` verificata | Scrittura staging non disponibile/approvata; dipendenze media T04 e gate T01b/T02a/T03a per l’integrazione remota |
| T06 | PR #11; sei template e test PHP/JS; trial storico FTP 1.1.1 | `style.css` in Git dichiara 1.1.0: non equiparare al pacchetto staging; confronto offline di manifest/baseline prima di release, revisione visuale post-trasferimento, sei demo e editing con dati reali |
| T07–T09 | Contratti di promozione, guida recovery e metriche agenti disponibili | Nessun flusso di promozione/pubblicazione end-to-end attestato; T08/T09 aperti |
| T10–T15 | Pianificati (T10 opzionale) | Non bloccano MVP editoriale |

**Priorità attiva per la chiusura dei gate:** riusare i riferimenti privati e le prove storiche già documentate di accesso staging/REST, senza rifare login o predisporre credenziali. Verificare solo le lacune correnti di isolamento, capability e validazione della specifica CLI T03a. Per T02a, il probe manuale in `.github/workflows/environment-gate-probe.yml` è preparato ma non avviato; la configurazione ambiente limita entrambi i target a `main` e impedisce bypass admin. La self-review in production è una decisione intenzionale dell’unico manutentore, non un blocker; l’approvazione production rimane obbligatoria e le credenziali di approvazione devono restare separate da quelle di Codex. Validare il metodo di deploy senza inserire credenziali. Restano invariati i gate per T04 live; non ripetere la prova T05 o riscrivere i planner già integrati.

**Percorso critico successivo:** completare i controlli residui T01/T01a/T01b e validare la CLI T03a sul target già documentato con il perimetro di sola lettura approvato; non ripetere accessi o setup già conclusi. Completare T02a e audit/mapping prima di nuove scritture staging; verificare T04 per i media realmente necessari e T06 per il template scelto (la revisione visuale dell'operatore può procedere in parallelo sulle proposte esistenti). Poi T07 (promozione selettiva a bozza, revisione e autorizzazione distinta alla pubblicazione), T08 (mostra Purocielo), T09 (misurazione del tempo editoriale). Nessuna attività MCP/3D o ulteriore tuning agenti è prerequisito. Il routing REST server resta aperto per DriveHub; il fallback del candidato T03a non lo risolve.

Le sezioni successive conservano evidenze e criteri storici; in caso di divergenza lo stato riconciliato sopra prevale per lo stato Git e la scelta del prossimo work package. I gate e i consensi circoscritti restano invariati.

## T03 — primo incremento offline verificato (evidenze storiche)

Su richiesta dell’operatore, predisposti localmente package Python 3.11+, `doctor`, `pages list/get`, configurazione di esempio senza segreti e trasporto HTTP esclusivamente simulato. Verificati 27 test: target/identità, HTTPS/origine, redirect rifiutati, errori auth/HTTP, timeout senza retry, paginazione limitata e consistente, ID duplicati, contenuto Gutenberg e comandi CLI. Eseguiti anche i tre comandi con fixture sintetiche. Nessun accesso di rete o credenziale reale; il timeout è un contratto verificato sul mock, non un collaudo di socket/TLS reali.

All'epoca codice e test erano esclusi dalla PR documentale; ora sono integrati tramite PR #9. [Riproduzione e limiti](cli-offline.md). T03a, T02a e gate di scrittura/pubblicazione restano aperti. Il blocco del tema T06 non impedisce il percorso offline.

## T04 — prova di fattibilità Google Drive

Decisione dell’operatore — proseguire con DriveHub per i flussi già verificati di foto e della singola copia PDF condivisa nel collaudo. La miniatura video resta aperta. Il video è visibile nel lightbox. Questa decisione consente di proseguire il lavoro offline dipendente dai media verificati, con gli altri gate della roadmap invariati. T04 resta parziale. Audio, ricerca temporale, revoca, cache/banda, revisione diritti e promozione richiedono le rispettive verifiche.

Il candidato offline per il routing REST DriveHub è descritto in [adattamento REST](drivehub-rest-offline.md). Restano aperti verifica dell’installazione effettiva, consenso e collaudo staging.

Stato all’08/12/2026: **Google Drive con DriveHub gratuito 1.11.10 è un candidato parzialmente collaudato sullo staging, non ancora approvato per la produzione o per tutta la libreria media.** L’operatore ha scelto di iniziare da Drive; pCloud e altri vendor non sono stati provati. Esiti e limiti storici nell’[assessment](assessment.md#prova-media-google-drive-e-drivehub--08122026); procedura nel [playbook media](../.codex/playbooks/wordpress-media-drivehub.md). Consensi distinti in [D52–D56](decision-log.md).

| Prova | Risultato acquisito | Limite |
|---|---|---|
| Link diretti Drive in immagine/lettore HTML | Foto assente e video nero nel riscontro desktop/telefono | Risposte HTTP 206 corrette non certificano la riproduzione |
| Visualizzatori Drive iniziali | PDF con zoom/download e video funzionanti secondo l’operatore | Assenza di richiesta login non prova una sessione Google assente |
| Gallerie DriveHub gratuite | Foto e video visibili su desktop/telefono | Audio e ricerca temporale del video non ancora attestati |
| PDF DriveHub privato | Avviso intenzionale “This file is kept private” | L’embed provato non visualizza il PDF con “Keep Files Private” |
| Sola copia PDF resa pubblica con consenso specifico | Visualizzazione, zoom e download riusciti su desktop/telefono; byte PDF accessibili anonimamente | Non convalida i PDF riservati; originali e altre copie non condivisi dall’agente |
| Spazio remoto plugin e cache | Misura FTP ricorsiva in sola lettura: totale 10.198.680 byte, circa 10,20 MB | Snapshot dopo i test; esclusi DB, allocazione filesystem, temporanei e banda |

Pagina di collaudo ancora privata; account Google con accesso limitato, tre copie caricate tramite DriveHub e riconciliate. Moduli foto/video privati, modulo PDF adeguato alla sola copia pubblica; condivisione automatica globale disattivata. Verificati persistenza, token video vincolato al modulo e diniego REST anonimo. Browser dell’agente escluso; visualizzazione riferita dall’operatore. Nessuna operazione produzione. Identità, mapping, hash, snapshot e audit soltanto nel registro privato `drive_storage_trial` / `drivehub_trial`.

La versione gratuita offre Gallery, List ed Embed Documents; Media Player dedicato e integrazione con la Media Library richiedono Pro. Il video provato è quello della galleria. L’accesso limitato seguito nel test richiede caricamenti tramite il plugin e non acquisisce automaticamente file preesistenti. WordPress continua a usare MySQL per contenuti, impostazioni e moduli. Anteprime su disco e streaming attraverso Register impediscono di considerare Drive un azzeramento di spazio o banda hosting.

**Primo prossimo incremento:** preparare la risoluzione persistente del routing REST sul solo staging e verificare il flusso amministrativo con accesso limitato. Le rotte pretty hanno restituito HTML 404; l’alternativa `?rest_route=` funziona. Gli adattamenti temporanei nella scheda e nella sola pagina privata non sono una riparazione server o un candidato già approvato per produzione. Il 403 del selettore Google non ha una causa accertata. Non ripetere OAuth, upload o creazioni già riusciti per il solo consolidamento documentale.

Restano criteri di uscita prima di T07:

1. Confermare audio e ricerca temporale del video su desktop/telefono, anche con un campione di dimensioni rappresentative; provare senza sessione Google mantenendo accesso allo staging.
2. Verificare rinnovo dei token e durata dei link in una sessione successiva, comportamento su revoca e indisponibilità; distinguere accesso al modulo, file diretto e cache per eventuali contenuti riservati.
3. Misurare tempi, banda e crescita cache con campioni rappresentativi e cache fredda/calda; confrontare con il riferimento WordPress senza test di carico o esaurimento quote.
4. Verificare flusso Gutenberg, immagini responsive, alt/didascalie, accessibilità e ruoli editoriali; nessuna integrazione Media Library gratuita presunta.
5. Definire e provare su copie aggiornamento/versionamento, revoca e recupero; conservare originale e versione approvata. Una modifica su Drive non deve alterare silenziosamente contenuti già pubblicati.
6. Sottoporre testi e diritti media a revisione umana e predisporre manifest, mapping e recupero per una promozione selettiva. Configurazione produzione, bozza e pubblicazione richiedono i rispettivi consensi; nessun DB push o migrazione/cancellazione dei media esistenti deriva dal test.

La fattibilità va decisa separatamente per foto, documenti pubblici/riservati e audio/video, con consumi e dipendenze documentati. Se un requisito non è soddisfatto, confrontare un altro backend sullo stesso campione prima di sceglierlo. Questo esito non completa T04 né la pipeline T03/T07.

Fonti di funzione, distinte dai risultati: [DriveHub Free/Pro](https://sovlix.com/docs/what-is-the-difference-between-drivehub-free-and-pro/), [scheda WordPress.org](https://wordpress.org/plugins/drivehub/), [scope Drive](https://developers.google.com/workspace/drive/api/guides/api-specific-auth). Caratteristiche riferite alla versione esaminata; riconvalidarle in caso di aggiornamento.

## Preparazione tema T06 — 06/12/2026

Su richiesta circoscritta dell'operatore, predisposti offline sei template editoriali, sei pattern Gutenberg e header/footer con navigazione condivisa nel child theme corrente. Conservati parent e codice della home; nessuna pagina, menu DB o installazione modificata. Contratti e parser dei blocchi verificati offline; rendering WordPress, editing Gutenberg, prova responsive e confronto visivo della home ancora da validare. Fonti storiche e diritti media pendenti: i pattern contengono segnaposto, senza corpus o fotografie importate. [Procedura, verifiche e rilascio/rollback](template-editoriali.md).

Questa preparazione non completa T05/T06 né sblocca T07: CLI, pipeline, revisione staging e autorizzazioni al rilascio restano distinte. Nessun test remoto, commit, push o deploy eseguito.

Prova locale successiva autorizzata: backup, sei bozze e ripetizione senza duplicati eseguiti; contenuti preesistenti preservati. Confronto della home locale desktop/mobile svolto, con differenza di rendering dopo attivazione del tema autorizzata separatamente. La home locale non replica quella di staging. Le sei anteprime autenticate sono state osservate a entrambi i formati, con layout senza overflow e menu mobile funzionante. Logo locale successivamente corretto su autorizzazione usando quello del pacchetto fornito, con backup e ricontrollo delle dodici anteprime. Contenuti/media editoriali ancora segnaposto, editing e rendering con dati reali da validare. T06 resta parziale. Evidenze operative custodite privatamente; nessuna operazione remota.

Verifica Gutenberg successiva: ciclo modifica/salvataggio/riapertura e ripristino esatto dei contenuti verificato sulle sei bozze tramite editor del codice; bozze, template e altri contenuti preservati. La modifica diretta dei blocchi resta non certificata: canvas visuale vuoto nel browser integrato, causa non identificata. La prova Chrome successiva è stata annullata al login; vincolo aggiornato a sole API e verifiche offline, senza browser dell’agente. T06 resta parziale; [dettagli e prossimo controllo](template-editoriali.md#verifica-successiva-di-salvataggio-gutenberg).

Riesame architetturale successivo concluso: coerenza del candidato locale verificata, senza dimostrare parità con il tema/parent del target di rilascio o validazione visuale dei blocchi. Unico prossimo incremento proposto: manifest tecnico locale via REST in sola lettura sulle sei bozze e relativi media, dopo disponibilità di autenticazione locale autorizzata, senza nuovi test di scrittura. Nessun riuso di credenziali staging o cookie browser; nuovi accessi e operazioni remote richiedono consensi distinti. [Perimetro e criteri](template-editoriali.md#riesame-architetturale-e-prossimo-incremento-api).

Manifest tecnico locale REST completato dopo approvazione specifica dell’accesso: sei bozze/hash/template, sei template effettivi, logo e 17 file del candidato verificati; contenuti preesistenti preservati. Raccolta in sola GET, account/guard locali e custodia DPAPI verificati, evidenze private. Nessun browser, staging o produzione. Non completa T03/T06 né prova l’editor visuale o la parità del tema di rilascio. Prossimo passo: confronto offline con baseline di rilascio disponibile, con gate separati per nuove letture remote e modifiche. [Esiti e limiti](template-editoriali.md#manifest-rest-locale-autenticato--completato).

Confronto offline successivo concluso: baseline del child e fonti della prova riconciliate; il pacchetto TT4 è riferimento grafico, mentre il parent TT3 del candidato è coerente con le evidenze già acquisite. Raccomandato mantenerlo, preservando blank e assenza di front-page sostitutiva, e predisporre un contratto di regressione offline. Migrazione TT4 solo come incremento separato. Nessuna nuova richiesta ai siti o modifica tema/DB. [Allineamento e limiti](template-editoriali.md#confronto-offline-con-baseline-e-parent); T06 resta parziale.

Contratto di regressione TT3 implementato: test offline per sei template/mapping/pattern, blank ereditato dal parent revisionato, assenza di override home e isolamento della front page; 18 casi negativi superati. Incremento limitato a test/fixture e documentazione, senza modifiche WordPress o accessi remoti. [Contratto e riproduzione](contratto-regressione-tt3.md). T06 resta parziale per i limiti di editing/rendering e contenuti già dichiarati.

Serializzazione JavaScript core verificata offline mantenendo TT3: 15 fixture/240 blocchi, 12 cicli modifica/ripristino e 4 casi negativi PASS, senza browser/HTTP/bootstrap/DB. Preparato privatamente un candidato ZIP del solo child, non distribuito. Prossimo incremento proponibile: prova privata in staging, subordinata a consenso, confronto/backup aggiornati e canale per i file tema verificato; demo in bozza e revisione separate. [Verifiche e gate](serializzazione-gutenberg.md). Non certifica esperienza editoriale visuale, configurazione del target o pubblicabilità; T06 resta parziale.

Preparazione staging successiva autorizzata: confronto aggiornato e backup logico via sole GET completati, senza browser o richieste alla produzione, né modifiche tema/contenuti. TT3 e conservazione della prova privata confermati; emerse divergenze sostanziali dalla baseline storica. Trasferimento bloccato: mancano un canale file verificato e il backup sorgente esatto, necessari per riconciliare il candidato preservando le personalizzazioni. Nessuna demo remota creata; T06 resta parziale. [Esiti e prossimo incremento](serializzazione-gutenberg.md#preparazione-autorizzata-in-sola-lettura--esito).

### Prossimo incremento T06: revisione della prova e demo

Riesecuzione precedente del prompt locale 1.1.0: integrazione già presente, preservata senza nuove modifiche tema/DB; hash, confronti asset/palette e controlli offline/parser/contratto TT3 nuovamente PASS. [Perimetro storico](template-editoriali.md#riesecuzione-del-prompt-di-integrazione--06122026). Successivamente l’operatore ha fornito lo ZIP originale del child staging: integrità e cinque file verificati, quattro PHP/CSS coincidenti con l’export precedente; acquisito il `theme.json` sorgente. Candidato TT3 1.1.1 riconciliato preparato privatamente: 18 file, 13 aggiunte, tre modifiche, nessuna rimozione; contratto nuova baseline e otto negativi, runtime congiunto, serializer core e lint PASS. Nessuna installazione o richiesta ai siti. [Esito corrente](template-editoriali.md#riconciliazione-offline-su-sorgenti-originali).

Seguito autorizzato D41/D42: verifica FTP e snapshot GET aggiornati completati, backup riletto e trasferimento del candidato 1.1.1 eseguito sul solo child staging. Tutti i 18 hash corrispondono; sei template dai file disponibili; Home D25, impostazioni, stili, navigazione e personalizzazioni preservati nei controlli REST. Nessuna demo o scrittura editoriale richiesta. [Metodo, esito e limiti](template-editoriali.md#prova-staging-via-ftp-autorizzata). L’eccezione FTP è riferita a questa esecuzione e non accetta altri target o rilasci.

1. Revisione manuale dell’operatore della Home D25 su desktop/mobile dopo l’aggiornamento; l’approvazione precedente conserva valore sul design ma non certifica il nuovo stato del tema. Nessun browser dell’agente.
2. Definire e autorizzare separatamente il perimetro per sei demo in bozza con backup, audit/mapping privati e controllo collisioni; nessun overwrite di pagine o menu preesistenti. Non ripetere upload o creazioni già riusciti.
3. Verificare rendering, editing visuale, precedenza Site Editor, Agenda/galleria e media del target sui nuovi template. Fonti e diritti restano da revisionare; le verifiche REST non sostituiscono il collaudo visuale.
4. Mantenere distinti CLI T03/T03a, gate T02a/T05/T07 e futura pubblicazione. Questa prova non completa la pipeline o T06 e non autorizza produzione.

### Revisione privata di Home e Associazione

Su richiesta successiva dell’operatore, predisposte due proposte in WordPress locale e poi due pagine private su staging, senza sostituire la Home assegnata o installare un tema. Correzioni editoriali e cromatiche successive applicate alle sole proposte staging; [esiti e limiti](assessment.md#revisione-privata-di-home-e-associazione). Le sei demo T06 restano un perimetro diverso. Non ricreare le proposte o riallinearle alle vecchie bozze locali per supposizione.

Prossimo incremento: revisione dell’ultima versione su desktop/mobile e accesso effettivo con gli account dei validatori. Includere le correzioni e le due nuove proposte private dell’8 dicembre: completare le informazioni di visita con l’operatore e sottoporre i contenuti storici a revisione umana. Usare il mapping privato corrente e i link di anteprima che preservano il percorso dopo login. Per ulteriori correzioni confrontare prima gli hash e conservare snapshot/audit. L’apertura della Home già confermata non approva automaticamente le revisioni successive. Promozione e pubblicazione produzione restano separate; T03/T06/T07 non sono completati da questa prova.

## Sequenza storica dopo la revisione — 05/12/2026 (superata per stato Git e priorità)

1. Verificare capacità e diagnostica con gli accessi operatore, senza ripetere riscontri acquisiti. Provider solo per limiti del pannello/documentazione, configurazioni riservate all’hosting o errori persistenti non diagnosticabili.
2. Chiudere T01 con evidenze e limiti assegnati; verificare lo staging esistente in T01a, poi identità/capability in T01b. Eventuali modifiche o nuove credenziali richiedono autorizzazione dedicata.
3. Approvazione T02 offline ricevuta: integrare separatamente il primo incremento T03 locale già verificato, senza attendere T01a/T01b/T02a o richiedere WordPress locale funzionante. Runtime Python verificato nel contesto T03. T03a richiede staging idoneo e consenso ai test live.
4. Completare T02a e persistenza audit/mapping prima delle scritture T04/T05; mantenere i gate di revisione staging, promozione e pubblicazione T07. La baseline tema blocca rilascio tema e validazione del rendering, non T03.

La roadmap definisce piano e dipendenze, non concede nuove autorizzazioni operative. Valgono i consensi circoscritti nel [decision log](decision-log.md): T03 offline approvato in D35 e prova tema conclusa in D41/D42 non autorizzano ulteriori test live, provisioning, credenziali, commit o push.

## Stato storico T00 — 05/12/2026

Documentazione consolidata nel branch della PR #1 su autorizzazione del 05/12/2026; PR #1 unita con merge e7088de; approvazione governance ancora pendente. Base del consolidamento `main`/`origin/main`: `98d5ff6`; fonte PR #1: `2dfe7b8`. Fetch riuscito con `git -c http.sslBackend=schannel fetch origin`, verifica TLS attiva; il backend OpenSSL predefinito non riconosce la CA locale. Nessuna configurazione Git persistente cambiata.

- Checkout Git: `D:\xampp\htdocs\ca-di-malanca-site`; solo child theme e documentazione, non installazione WordPress completa.
- Installazione WordPress locale documentata: `D:\xampp\htdocs\ca-di-malanca`; esistenza di `wp-includes/version.php` verificata in T00, assente nel checkout. Non prova funzionamento di PHP, DB, browser o sincronizzazione del tema.
- Nessun tema, DB, servizio, ambiente WordPress remoto o workflow modificato; nessun merge o deployment. Nessuna CLI editoriale implementata. Commit e push documentali nel branch della PR autorizzati separatamente dopo la revisione T00.
- T01 resta parziale con verifiche operatore; T01a/T01b/T02a/T03 non sbloccati dal consolidamento.

## Evidenze storiche preservate — 17–18 ottobre 2026

Fonte integrale: [roadmap storica](wordpress-git/roadmap.md); originali locali in [history](history/README.md). Non ripetere confronti solo per ricostruire risultati già registrati; ricontrollare le condizioni attuali prima di un rilascio.

- Baseline ZIP fornita dall'utente, scaricata dal live il 17/10: i tre file del child theme coincidono con `98d5ff6`, confronto ripetuto il 18/10. Provenienza e assenza di modifiche live nell'anno precedente confermate dall'utente, non verificate oggi.
- Dominio corretto `https://camalanca.org/`; vecchio riferimento `.it` errato. HTTP 500 sui PHP diretti non costituisce un controllo funzionale del tema.
- Inventario storico dei nomi e percorsi Git senza configurazioni/dump/chiavi emersi; `wp-config.php` non rilevato nei percorsi esaminati. Non equivale a scansione dei contenuti o garanzia sull'intera cronologia futura.
- SSH/SFTP client locali disponibili, git-ftp assente; pannello hosting con SSH/SFTP disabilitato, File Manager e `/www`; nessuna voce Backup/SuperBackup nello screenshot esaminato. Piano e capacità attuali da confermare.
- PHP 8.2.12 e WP-CLI eseguibili all'epoca; DB loopback, MySQL non avviato. Anomalia PHP `is_readable()` bloccava WP-CLI prima del DB; nessuna modifica ACL, importazione o avvio servizi. Stato attuale non verificato.
- Rimangono necessari backup aggiornato, rollback praticabile, candidato rivisto e autorizzazione prima di qualsiasi rilascio.

## Routing operativo

Leggere [current-next-increment](current-next-increment.md), poi solo sezioni necessarie e [indice playbook](../.codex/playbooks/README.md). Architettura per CLI/rendering; environments per isolamento; deployment per CI/CD/promozione; assessment per evidenze T01; decision-log solo per decisioni pertinenti. Questi documenti dettagliano contratti, non introducono roadmap parallele.

## Avanzamento storico T01 — 05/12/2026

**Parziale.** Perimetri pubblicabili in [assessment](assessment.md); evidenze dell’ambiente e rapporti operativi nel registro locale privato. Revisione del piano adottata: accessi operatore prima del provider, vincolo DB condiviso D17, sviluppo T03 offline separato da T03a. Restano applicabili governance e gate descritti sopra.

D18/D19 collegamento diagnostico e gestione circoscritta della credenziale conclusi; D20 inventario editoriale e D21 analisi della pagina principale con proposta privata conclusi. Nessun contenuto modificato, bozza WordPress creata o gate di scrittura superato. Dettagli di routing, account, hosting, DB, inventario e pagina non vengono pubblicati come stato operativo.

Prossimo passo: revisione della proposta privata e conferma delle informazioni pratiche e della scelta immagine/diritti. Un’eventuale bozza separata richiede autorizzazione e gate pertinenti; nessun overwrite del pubblicato o automatismo di promozione. Non ripetere predisposizione degli accessi o censimenti già disponibili; riusare indice privato e [playbook REST](../.codex/playbooks/wordpress-rest-sola-lettura.md). Il commit/push documentale autorizzato non approva governance T02 né scritture sul sito.

## T04 - riconciliazione metadati offline

Il contratto CDM1 associa l'identità al digest dei metadati nella descrizione REST. Il convertitore locale ricostruisce lo snapshot da record simulati e metadati attesi, rifiutando divergenze e duplicati. Il test di integrazione verifica upload simulato e successivo riuso. Non è una verifica dei byte remoti o della persistenza effettiva dei campi WordPress. Restano aperti i gate operativi indicati nel percorso critico.

## T04 - inventario REST importato offline

La CLI converte export espliciti in snapshot dopo controlli su paginazione, identità e metadati. I test sintetici verificano il percorso e i conflitti. La completezza dell'export e la persistenza dei metadati sul backend richiedono prove autorizzate separate. Nessun accesso live o scrittura WordPress. Procedura nella [guida editoriale](editorial-local.md).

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
di mapping prima dell'apply. T07 blocca collisioni di ID, target non canonici
e riferimenti staging residui negli attributi HTML verificati.
I test sono sintetici. Nessuna verifica live eseguita.

Il percorso critico resta T01/T01a/T01b/T03a e T02a, seguito da T04/T05/T06
per il perimetro necessario a T07. La presenza dei workflow locali conferma
la configurazione nel checkout, mentre l'effettiva applicazione dei gate
GitHub, il metodo di deployment e la custodia richiedono evidenze operative.
Riusare i riscontri privati pertinenti prima di pianificare nuove verifiche.
Nessuna autorizzazione a operazioni live deriva dai test offline.
