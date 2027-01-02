# Incremento corrente e prossimo passo

## Prossimo passo

T13e.1 — catalogo locale dei contenuti delle località implementato: sette
riepiloghi revisionati e cinque stati vuoti in `public/content/places.json`,
legati ai 12 ID stabili del catalogo spaziale runtime. Citazioni e provenienza
risolvono i tre record di `sources.json`. Validazione di modello, ID, stati e
riferimenti; descrizioni locali Editor senza attribuzione ereditata; Visitatore
gated da posizione, riepilogo e fonti idonei. Test viewer 49/49, build e
`git -c core.whitespace=cr-at-eol diff --check` PASS; confronto deterministico
Verifica integrata nel browser PASS: Cà di Malanca mostra riepilogo e fonti,
Piano di Sopra resta vuota, e Visitatore non mostra schede finché i punti non
sono revisionati/approvati. Nel checkout non è stato trovato un campione
Me.Mo.Ri.A revisionato: il contratto di importazione, mapping e attribuzione
resta aperto e non si dichiara compatibilità. T13c.1 è verificato localmente sul
modello ma resta in attesa di accettazione visiva dell’operatore. T13d resta
aperto per la verifica della timeline con eventi revisionati realmente
disponibili; non inventare contenuti.

Implementazione locale T13d: la timeline usa il catalogo sorgente revisionato,
si aggiorna quando il catalogo arriva e al cambio modalità, accetta `map_refs`
catalogati e nasconde i riferimenti alle carte non revisionate in Visitatore.
I cambi carta si fermano se restano punti, maschere o registrazioni in modifica.
T13e aggiunge un catalogo fonti distinto, con ID stabili, citazione, provenienza
e stato separato di revisione/pubblicazione; gli eventi referenziano gli ID.
T13f registra la latenza dalla selezione all’attivazione della proiezione, con
prima misura e mediana successive. Verifica visiva locale 29/12/2026: il modello
carica; in Editor e Visitatore i messaggi di stato vuoto sono leggibili e il
cambio modalità aggiorna i controlli. La prova del punto in modifica ha trovato
un cambio carta non bloccato; il guard è stato corretto e ricontrollato, con
M01 conservata e messaggio di blocco visibile. Test mirato 2/2 e build PASS.
I cataloghi caricati dal checkout (`public/content/timeline.json` e
`sources.json`) risultano vuoti. L’operatore riferisce che alcuni record storici
sono già stati validati, ma non sono ancora stati individuati nei cataloghi
runtime usati dal viewer; la loro resa e il collegamento alla carta restano da
verificare quando saranno disponibili nel formato caricato. Le fixture non
provano quei record. T13d/T13e non sono ancora chiusi.

Avvio locale 30/12/2026: il workspace degli asset si ricava dalla radice del
drive del checkout, sotto `CaDiMalanca/plastico`; gli asset di esecuzione non
sono nella cartella di ricostruzione indicata dall’operatore su P:. Una risposta
HTTP 200 con `text/html` alla richiesta GLB era il fallback della pagina, non il
modello. Dopo aver riavviato Vite con `vite.local.config.mjs` e la variabile
`CDM_PLASTICO_PRIVATE_ROOT` impostata nella stessa sessione PowerShell,
l’operatore ha confermato nel browser che il plastico viene visualizzato. Per
diagnosi, la risposta HEAD del GLB deve avere `model/gltf-binary`.

Didascalie locali del plastico, 29/12/2026: registrati sette testi descrittivi
per Cà di Malanca, Cà di Monte Colombo, Poggio Termine di Sopra, Cà di Gostino,
Cà di Marcone, Torre di Calamello e Purocielo. Ogni scheda mostra la nota di
provenienza dalle pagine dell’archivio del sito precedente; i testi non creano
eventi della timeline. Le altre cinque località mantengono il segnaposto, in
attesa di contenuti rintracciabili. Verificati nel browser locale su tutte le
12 voci: sette didascalie con fonte e cinque segnaposto. Build PASS; nessuna
scrittura sul sito live o sul database.

Decisione editoriale per queste schede: le didascalie descrittive possono
riusare informazioni già presenti nel sito e non dipendono dall’approvazione di
record nella timeline. La verifica di eventi storici resta separata. Le fonti
usate sono le copie archiviate entro il 2024 delle pagine “Museo”, “La 36ma
Brigata Garibaldi e la Battaglia di Purocielo” e “Il sentiero dei partigiani:
un sentiero per ricordare”. La didascalia di Cà di Monte Colombo descrive
l’azione riferita dalla fonte all’area del monte, senza attribuirla alla casa.
Restano da raccogliere contenuti per Piano di Sopra, Torniolo, Scamigna,
Cannova e S. Maria di Gorgognana. Il risultato indicizzato consultato per il
sito pubblico corrente riportava “sito in costruzione”; non è stato usato come
fonte per le schede.

Revisione architetturale 30/12/2026: le sette didascalie sono ancora incorporate
in `src/placeContent.ts`; la correzione locale mostra il riepilogo con la sua
fonte nella scheda Editor quando il punto non ha una descrizione propria. La
fonte non viene attribuita a una descrizione locale salvata dall’Editor. Build
PASS; la nuova resa nel browser non è ancora ricontrollata. T13e.1 sposta i dati
in `public/content/places.json`, li lega a `poi_id` stabili e risolve le fonti
tramite `sources.json`. Nessun evento timeline o stato di approvazione spaziale
viene creato implicitamente.

Verifica Playwright locale 29/12/2026 con fixture sintetiche in memoria: i gate
T13e hanno esposto un evento valido e filtrato evento non revisionato, fonte
non approvata, riferimento fonte mancante e riferimento località mancante; il
catalogo rifiuta ID fonte duplicati. Nel rendering isolato della timeline,
Editor mostra le due carte collegate e la provenienza, Visitatore nasconde i
riferimenti alle carte, e il blocco carta mostra l’istruzione di concludere o
annullare la modifica. T15 scarica `cdm-reviewed-evidence/1.0` con la citazione
e provenienza della fixture. La fixture non è evidenza storica; questa prova
non verifica il caricamento integrato di record reali né la compatibilità con
l’importer Me.Mo.Ri.A. Nessun dato del browser è stato persistito.

La sessione video cinematografica ha usato Playwright 1.66.1 e Chromium dal
runner privato già configurato, separato da questo checkout. Per emulare un
viewport mobile, riusare runner e cache browser descritti nelle note private;
non concludere che Playwright manchi dal solo `package.json` del viewer. La
procedura pubblica e il limite dell’emulazione sono in
[Browser automation e mobile emulation](../plastico-viewer/README.md#browser-automation-and-mobile-emulation).
L’emulazione usa hardware desktop e non rappresenta una misura su telefono
fisico. Per decisione operatore il test fisico è fuori perimetro T13f; non viene
attribuito alcun PASS a un dispositivo fisico.

T13f — preview di build isolate, 29/12/2026: Playwright 1.66.1, Chrome
headless/GPU D3D11, profilo Pixel 7 (412×839, DPR 2,625, touch), asset privati
identici. Baseline `ff26f30`, candidato provvisorio `90f6e67`; lockfile
identico. Sequenza baseline/candidato/candidato/baseline, 5 s di riscaldamento
e 601 intervalli `requestAnimationFrame` grezzi in ciascuna finestra di 10 s.
Entrambi: p50 16,7 ms, p95 16,8 ms, p99 16,9 ms, FPS mediano 59,88. Caricamento
baseline 1,52/1,76 s (mediana 1,64), candidato 1,47/1,45 s (mediana 1,46,
−11%); in emulazione PASS per i criteri T13c di caricamento (regressione ≤5%)
e FPS (≥90% della baseline). SHA-256 bundle baseline
`A46A1E599135C48DAD77FDC20D4B29C1209DF1BDA1B07FBB7E7923B12916E902`, candidato
`4A9A2127214EF02D4BF67865E7FDC826FF44BA201D76AA29B24D1EB61B61D3AD`.

Sul candidato storico, M05 proiettata: p95 grezzo 16,9 ms; attivazione prima
24,8 ms, successive mediana 12,1 ms (5 campioni). Dieci cambi M05/M06 con
riattivazione su M05: zero perdita contesto WebGL, 12 texture, 11 draw calls e
2.000.151 triangoli. Byte GPU non esposti. Quattro long task fino a 279 ms
ricadono nell’avvio; nessuno durante gli intervalli attivi. p95 e latenza non
hanno soglie approvate. Questo confronto tra `ff26f30` e `90f6e67` è evidenza
storica separata e non certifica il bundle consolidato.

T13f — collaudo locale completato sul bundle consolidato isolato, non su una
release pubblicata. Base sorgente `90f6e67` più le cinque modifiche locali
preservate; patch SHA-256
`6D8B8BA60CB93FC660B33C1437304F62E7423B583E7A566560876174710290AB`. Lockfile
SHA-256 `2D9E2CDBD1D08121F337B26AE69667E4B876CC883985F3A27A41933E4DF5738E`.
Bundle produzione SHA-256
`183A756A8E94A51F7C8BFCCB972635BB7C1F591574C2C25181CE88518242A1C7` (880.618
byte). Test viewer 41/41 e build PASS; warning esistente sul chunk >500 kB.

Preview ordinaria, Playwright 1.66.1, Chrome 161.0.8219.4 headless con GPU
D3D11. Stesso bundle, stessa scena e M05, finestre RAF grezze di 10 s dopo 5 s
di riscaldamento. Desktop: 600 intervalli per stato, p95 off/on 16,7/16,7 ms,
FPS 60,00/60,00; attivazione prima 28,8 ms, successive mediana 10,3 ms (n=10).
Pixel 7 emulato (412×839, DPR 2,625, touch): 600/599 intervalli, p95 16,7/16,7
ms, FPS 60,00/59,90; massimo 16,8/33,3 ms. Latenza visualizzata: prima 34,6 ms
e un campione successivo da 61,0 ms (n=1), insufficiente per una mediana
stabile. Nessuna registrazione video durante i campioni. Dieci cambi carta
M05/M06 hanno riportato la vista a M05 proiettata;
zero perdita contesto, texture stabili a 12, 11 draw calls e 2.000.151 triangoli.
GLB e immagine M05 HTTP 200; nessun errore JavaScript.

Non è stata approvata una soglia numerica per p95 o latenza: i valori sono
misure, senza PASS numerico. I byte di memoria GPU non sono esposti; l’architetto
accetta nel perimetro locale la stabilità dei contatori osservabili e del
contesto, lasciando i byte non misurati. Osservati task di pagina all’avvio di
61, 60, 297 e 82 ms e un task da 50 ms nella fase dei cambi carta; causa non
verificata e non attribuita alla proiezione. Il test fisico è fuori perimetro
per decisione operatore. Ripetere se il bundle destinato al rilascio è diverso;
questa verifica non autorizza il rilascio pubblico.

Estensione locale T15: l’Editor può scaricare un pacchetto JSON versionato con
eventi approvati e fonti risolte, citazione e provenienza. Il download non
contatta Me.Mo.Ri.A e non scrive profili canonici. La compatibilità con un
importatore e l’attribuzione nominativa dell’approvazione non sono definite;
T15 resta parziale fino alla conferma del contratto. Nessun record storico è
stato aggiunto. Questa sessione non ha eseguito test o build.

T11: il modello è disponibile fuori Git e il controllo in sola lettura ha
confermato intestazione GLB 2.0 e lunghezza dichiarata coerenti. Nel raccolto
locale non è stato trovato il manifesto T11 né un riferimento alla tolleranza
di scala. L’operatore, autore del modello, ha dichiarato che l’associazione di
Ca’ di Malanca può usarlo liberamente. Le misure T12a restano riusabili; manca
il manifesto privato di riproducibilità. Nessun percorso o hash privato è
riportato qui.

## T13a + T13b + T13b.1 — accepted and closed 27/12/2026

The operator accepted real-card catalog and comparison M01–M07, Editor-only
provisional overlays, homologous-reference entry and similarity/affine fitting,
non-destructive crop/mask, polygon confirmation and storage, v2 JSON export,
origin-scoped localStorage, and JSON import plus replay/persistence on the second
origin. The operator also reviewed the experimental preprocessing previews. The triangular
M06 mask is a test artifact only; it is not historical interpretation or an
approved spatial registration.

Results retained: M05 V03e similarity RMS/LOO 11.3/18.8 mm. M06 similarity
82.7/196.9 mm and affine 24.7/388.7 mm from four references (two independent,
two derived). M06 remains without an approved spatial registration. The pilot
did not establish reliable automatic registration from M05 to M06. No experimental
record is promoted automatically.

Release hardening preserves canonical M05: external imports cannot approve a
registration, M05 registration imports are ignored, and M05 V03e is rebuilt from
its canonical similarity references. v2 imports require the expected catalog and
matching source hashes; polygon masks are validated. v1 compatibility remains.
Per-map masks persist and export independently from spatial transforms.

Automated checks: viewer 24/24; repository Python suite 255/255; preprocessing CLI suite 5/5; viewer production build passed; git diff --check passed. Build
reports the existing large JavaScript chunk warning. The independent read-only review found a real M05 import overwrite path; it was
corrected, and the final pass found no remaining blocker in the reviewed scope.

Non-blocking improvements recorded: persist the last selected card, and make
import completion/error feedback more visible. Residuals remain: clean `npm ci`
with trusted TLS, operator fullscreen check, and the bundle-size warning. The
operator's mask cross-origin test does not close the separate T12a calibration
persistence check.

T13a, T13b and T13b.1 are complete and operator accepted; do not reopen them.
The operator defined T13c (surface projection), T13d (timeline/card selection),
T13e (source provenance/event links), residual T11 closure from existing model
evidence, T15 (controlled Me.Mo.Ri.A integration) and T14 (WebAR after T13e).
The authoritative roadmap records dependencies and exit criteria.

The operator approved the independent architecture recommendation and resumed
T13c with GPU projection integrated into cloned Three.js materials. The repeated
raycast terrain mesh and its tests have been removed; viewer selection and
hotspot raycasts remain. Crop, mask alpha, UV orientation, canonical-M05
immutability and material restore/reuse have automated coverage. Viewer tests
pass 32/32 and the production build passes. On 27/12/2026 the operator completed
the visual check with the real local model/card and reported “tutto a posto”; the
projection did not block the browser. T13c is operator-accepted for visual
behavior. A later code review confirmed the zenithal 2D overlay regression: the projection branch had changed its plane height, depth test and draw order. These settings were restored to V08f behavior; automated tests cover the material/order and calibration-plane height, and an A/B on the real local M05 map/model showed the card visible in both baseline and candidate at the same zenithal view. This is a targeted regression correction, not a new operator acceptance. Viewer tests and build were rerun after it.

The independent architect's revised decision, explicitly approved by the operator on 27/12/2026, is GO for repository integration of functionally accepted T13c after final repository checks, and NO-GO for public release until advanced certification passes. Acquired desktop evidence: five-run load medians baseline/candidate 1.72/1.34 s (PASS, ≤+5%); FPS 54.7/51.5 (94.1%, PASS, ≥90%); triangles 2,000,151 and draw calls 11 unchanged; texture counters stable across 20 toggles. The real-model zenithal overlay regression was corrected to V08f parameters and verified by focused tests and baseline/candidate A/B; no additional operator check is required. M05 V03e is preserved, M06 remains unapproved, and Editor/Visitor gates remain intact. Viewer tests pass 32/32, build and `git diff --check` pass. No dependencies or persistent setup changes were made.

The consolidated local bundle has completed the T13f check recorded above. The earlier `ff26f30`/`90f6e67` comparison remains historical evidence and does not certify that bundle. Re-run T13f if a release bundle differs; this result does not authorize public release. T13d/T13e code checks pass; visual review and reviewed source/event records remain pending. T15 remains dependent on T13e and provenance/editorial approval. No public deployment is authorized.

## T12a — baseline funzionale V08f

Il viewer carica localmente gli asset senza copiarli nel repository. Test e
build passano; il browser ha renderizzato il modello con 2.000.151 triangoli
e 11 texture e ha mostrato 12 punti in Editor. Visitatore resta filtrato perché
i record della fonte non sono revisionati. Il caricamento locale unisce i dati
salvati senza sostituire i riferimenti canonici; la persistenza resta separata
per origin.

T12a è accettato dall’operatore. Restano da verificare installazione pulita
con TLS fidato, fullscreen e persistenza della calibrazione tra origin.
T13c è funzionalmente accettato e il candidato è autorizzato all’integrazione
dopo i check repository. I gate avanzati sono obbligatori prima del rilascio
pubblico tramite T13f, non prerequisiti per T13d, T13e o T15. T13d è in corso;
test e build passano, la verifica visiva e i dati revisionati restano aperti.

## Colori del marchio e del footer

La modifica richiesta usa il rosso della palette `#8B302C` per titolo,
sottotitolo e sfondo del footer. La copia di prova è separata dal checkout Git.
Il CSS locale include i selettori necessari per i footer interessati.

Per il rilascio del CSS confrontare il sorgente corrente, verificare la
possibilità di ripristino e controllare l’esito. Ogni verifica visiva richiede
una sessione autorizzata. Le prove precedenti valgono soltanto per il perimetro
esaminato; eventuali metodi di trasporto richiedono approvazione specifica.

## T04 — lettura paginata dell’inventario media

Il servizio legge le pagine REST in ordine e controlla totali e metadati prima di
restituire uno snapshot. Rifiuta risultati incompleti, duplicati e variazioni
dei totali. La prova usa HTTP simulato. La completezza riguarda soltanto i
record disponibili al test e non attesta i byte effettivi. Restano aperti la
verifica del backend e i gate per eventuali scritture. Nessuna operazione
remota eseguita.

## T07 — autorizzazione della creazione bozza

L’esecutore locale richiede un autorizzatore esplicito prima di registrare
l’intento e invocare il trasporto. Riceve copie del piano e dell’approvazione
insieme all’attore. Solo il valore booleano vero consente di proseguire.
Il chiamante deve verificare indipendentemente consenso, target, backup e
trasporto. Le simulazioni usano un autorizzatore fittizio.

La suite Python locale ha superato 226 test, incluso il rifiuto prima della
scrittura e l’isolamento dei dati passati all’autorizzatore. `git diff --check`
è riuscito. Nessuna operazione live eseguita. Restano aperti i gate operativi
T07 descritti sotto, inclusi i consensi separati per bozza e pubblicazione.

## Sintesi tecnica T07 — rilascio media

Il renderer di promozione supporta mapping espliciti nel manifest. Il controllo
confronta identità, stato, diritti e provenienza con il piano approvato. I
riferimenti mancanti o discordanti bloccano la preparazione.

Il pacchetto congelato comprende piano, contenuto e inventario. Il controllo
confronta il digest atteso, conservato separatamente, e rivalida le osservazioni
correnti e i riferimenti dichiarati nel contenuto. Un genitore previsto dal
manifest deve essere presente nella verifica della bozza.
Vedi [pacchetto congelato](release-freeze.md).

La suite Python locale ha superato 224 test, inclusa la simulazione di
promozione e pubblicazione con risposte perse. I test sintetici non attestano
identità, diritti o autorizzazione di scritture remote. Prima di un rilascio
restano necessari trasporto verificato, recuperabilità e consensi distinti.

## Revisione visuale e strategia media

L’operatore ha confermato la revisione visuale delle proposte esaminate. La
conferma sui diritti riguarda soltanto i materiali esaminati e non attesta i
diritti del PDF. Una prova media circoscritta ha avuto esito visivo positivo su
desktop e telefono; identità dei byte e risparmio netto restano da verificare.
La revisione successiva ha confermato le correzioni entro il perimetro esaminato.
L’approvazione non si estende ad altri materiali o revisioni, alla rimozione
degli originali o alla pubblicazione. La suite Python della sessione ha
superato 194 test. Il controllo REST non certifica l’assenza di modifiche
concorrenti future.

## Cinque incrementi offline T07–T09

1. T07 espone conteggi redatti del journal di pubblicazione per target.
2. T08 può richiedere revisione del pilota nella simulazione congiunta T07.
3. T08 offre un controllo mobile esplicito con riferimenti alle prove.
4. T09 riepiloga la copertura e gli esiti dei campioni abbinati per attività.
5. T09 verifica hash dello studio e riferimenti alle misure manuali e assistite.

I controlli usano dati forniti e non attestano autenticità dei revisori o misure
reali. Restano aperti i gate operativi T07, la revisione e pubblicazione T08 e
la raccolta di misure reali T09. Questi incrementi non hanno richiesto
operazioni live.

La suite Python completa è stata rieseguita durante il collaudo media con
182 test superati. Il collaudo della copia di prova resta distinto dai test
offline.

## T07 — collaudo congiunto offline

`release-rehearse` collega creazione della bozza e pubblicazione sullo stesso
inventario simulato, confrontando la bozza creata con la revisione fornita.
Le risposte perse sono riconciliate separatamente senza ripetere le scritture.
La suite Python completa ha superato 177 test e `git diff --check` è riuscito.
Il collaudo è locale e non attesta un trasporto condizionale operativo.
Restano aperti verifica del trasporto sul target, backup recuperabile, audit
privato durevole, revisione e consensi distinti per promozione e pubblicazione.
Nessuna operazione live è stata eseguita.

## Verifiche della sessione — ambiente locale e prove precedenti

- Le verifiche circoscritte hanno controllato identità e lettura; non attestano
  permessi di pubblicazione, isolamento SQL o capacità di scrittura.
- Gli strumenti locali e il routing REST sono stati verificati nel perimetro
  di sviluppo; questi riscontri non certificano un ambiente remoto.
- La prova locale del backend media è stata completata e ripristinata. Il
  risultato non autorizza adozione o pubblicazione.
- Il test Gutenberg verifica serializzazione e struttura; la resa visiva resta
  da controllare separatamente.
- Suite Python principale: 175 test superati. Test degli strumenti: 41
  superati e uno saltato. Contratti PHP/TT3, parser, JavaScript e controlli
  simulati superati.

Vedi [serializzazione Gutenberg](serializzazione-gutenberg.md) e
[verifiche media](architecture.md). Restano aperti il collaudo
visivo su dispositivi reali e i test di scrittura. La pubblicazione
condizionale T07 richiede ancora trasporto verificato, ripristinabilità e
consenso circoscritto. Nessuna pubblicazione è stata eseguita.

## T07 — pubblicazione revisionata in simulazione

- Riconciliazione di bozza e pagina pubblicata con inventario invariato.
- Esecutore condizionale con autorizzazione esterna e journal privato.
- Simulazione CLI con risposta persa e recupero senza nuova scrittura.
- Test di consenso negato, deriva, conflitti, retry e conservazione dell’audit.

Il trasporto condizionale e la verifica operativa del backup restano da
validare sul target. Nessuna pubblicazione live è stata eseguita.

## Quattro incrementi offline T07–T09

- T07 espone conteggi redatti del journal privato.
- T07 simula creazione e recupero dopo perdita della risposta.
- T08 può includere la revisione del pilota nel controllo della bozza di pubblicazione.
- T09 riepiloga misure di attività distinte conservando i risultati individuali.

169 test Python superati. Nessun accesso live. Restano aperti i gate
operativi di promozione, revisione umana e raccolta delle misure reali.

## Quattro incrementi locali T07–T09

- T07 verifica formato temporale e ordine degli stati nel journal.
- T07 verifica il genitore osservato della bozza prima di confermare o riconciliare la creazione.
- T08 accetta riscontri mobili per larghezza, navigazione, media e overflow.
- T09 riporta quanti campioni abbinati migliorano, restano invariati o peggiorano.

166 test Python superati su fixture. Le evidenze mobili sono riferimenti forniti
dal revisore. Restano aperti collaudo operativo, autenticità delle revisioni
e misure reali. Nessun accesso live o pubblicazione.

## T07 — esecuzione locale controllata

L’esecutore con trasporto iniettato crea soltanto nuove bozze. Verifica
osservazioni aggiornate, persiste l’intento prima della creazione e confronta
la bozza e l’inventario dopo l’operazione. Gli esiti incerti richiedono
riconciliazione esplicita. Il manifest può indicare l’immagine in evidenza
tramite l’identità del media, verificata anche sulla bozza.

162 test Python superati su fixture. Restano da verificare persistenza, autenticità delle approvazioni e completezza degli inventari. Nessun trasporto live collegato o eseguito. T07 richiede i prerequisiti e i consensi previsti.

Per la procedura concordata e le lacune di implementazione consultare
[Flusso editoriale tra gli ambienti](flusso-editoriale-ambienti.md).
Prima di ulteriori scritture verificare la baseline e ottenere consenso per il perimetro interessato.

## Ripresa T07

La riconciliazione offline di una promozione interrotta confronta bozza,
contenuto riscritto e inventario con la baseline. Il comando
`promotion-reconcile` distingue esito non applicato e bozza recuperata,
bloccando variazioni ulteriori. Suite Python con 154 test superati.
Nessuna operazione live. La completezza degli inventari e la persistenza
dell'audit richiedono ancora verifica operativa.

I successivi incrementi della roadmap restano T08 e T09, subordinati
rispettivamente a T07 e al pilota revisionato. T10 è opzionale.
T11 e T12 seguono la pista 3D separata e differita.

## Cinque incrementi locali T07–T09

- T07 verifica la sottocartella del target per gli URL dei media.
- T07 rifiuta URL media duplicati fra identità diverse.
- T08 richiede evidenze dei diritti per ciascun media e relativo hash.
- T09 supporta confronti temporali per campioni abbinati.
- T09 dispone di una fixture sintetica e di una procedura riproducibile nella guida editoriale.

Suite Python con 152 test superati e confronto sintetico eseguito. Nessuna misura editoriale reale, promozione o pubblicazione. Il pilota T08 resta subordinato a T07 e alla revisione umana.

## Ripresa media

Tre incrementi locali successivi:

- T05 limita la lettura del piano media e rifiuta chiavi JSON duplicate.
- T06 gestisce i link di navigazione con destinazioni ambigue usando il fallback
  alla home; un candidato di template richiede riconciliazione prima del rilascio.
- T07 riconosce riferimenti relativi alla radice anche in installazioni con
  percorsi annidati.

Verificati 148 test Python, parser e contratti editoriali PHP, regressione TT3
con 18 casi negativi e diff check. Nessuna operazione live. T04–T07 restano
parziali, con revisione visuale, mapping e consensi ancora da verificare.

L’anteprima locale distingue immagini e PDF tramite MIME: i PDF riusabili
diventano collegamenti, le immagini mantengono i blocchi Gutenberg. I test
sintetici non attestano l’integrazione del backend media con gli allegati
WordPress; mapping e verifica dei diritti restano da definire. La revisione
visuale ha confermato immagini e video nel visualizzatore;
la miniatura video resta grigia e rinviata. T05 può proseguire offline sui media
idonei; per T06 e T07 restano validi i prerequisiti e i consensi distinti.

La verifica visiva di immagini e documenti ha avuto esito positivo nel
perimetro esaminato; una funzione video resta incompleta. Le prove non
certificano integrazione, diritti o prestazioni del backend. T04–T07 restano
parziali, con revisione umana e criteri di adozione ancora da completare.

Suite Python con 148 test superati, parser e contratti PHP, regressione TT3 con
18 casi negativi e diff check. Nessuna pubblicazione è stata eseguita.

## Sintesi della sessione — 19/12/2026

La priorità resta completare i prerequisiti della roadmap prima di T07. La strategia di promozione è documentata in [architettura](architecture.md#strategia-di-promozione-confermata) e [deployment](deployment.md). Nessun gate operativo è stato chiuso dai test locali.

### Risultati locali

- T04: controllo della deriva URL dei media riusati e coerenza di audit e mapping del ledger.
- T05: controlli del journal su intenti irrisolti e mapping, coerenza tra piano e snapshot, validazione del bridge PHP e dei media nell’anteprima.
- T05: importazione offline degli inventari REST con paginazione e identità esplicite, confronto dei campi, pianificazione deterministica dei lotti con media condivisi e riconciliazione degli esiti parziali rispetto alla baseline. Guida e comandi in [editorial-local](editorial-local.md).
- T06: rimane parziale. Le verifiche storiche TT3 e di serializzazione non attestano editing visuale o rendering corrente sul target. Nessun tema modificato in questa sessione.
- T07: controlli offline sui riferimenti e sulle codifiche URL. La consultazione architettonica in sola lettura ha confermato il percorso di promozione e i limiti dell’esecuzione. Il lavoro operativo resta subordinato a T05, T06 e T02a.

### Verifiche e limiti

Ultima suite locale Python su fixture: 138 test superati. Il contratto PHP del bridge è stato verificato nel ciclo precedente. `git diff --check` riuscito. Nessuna nuova richiesta live, scrittura WordPress/DB, pubblicazione o deployment. Nessun commit o push. Gli esiti operativi riportati sotto provengono dalle sessioni precedenti.

### Prossimo passo

Verificare i gate T02a e T04/T05 e la recuperabilità delle evidenze prima di
eventuali scritture autorizzate. Per T06 completare revisione visuale/editoriale
e prove pertinenti. T07 resta in attesa dei prerequisiti; ogni operazione live
richiede consenso specifico.

## Gate operativi — verifica aggiornata

Riconciliazione concordata con la revisione architetturale: non
ripetere l’assessment T01, la lettura staging T03a, i controlli CI/protezione
`main` T02a o i probe staging già riusciti. Per l’esito del probe production
già eseguito consultare il record privato; non avviare run duplicate. Se il
gate richiede approvazione, la decisione spetta all’approvatore.
Il piano Register.it non include SSH/SFTP, dato confermato dall’operatore e da
non ricontrollare. FTP è il canale di propagazione scelto per staging e
produzione. La propagazione FTP deve essere automatizzata senza passaggi
manuali (D92), riusando host, percorsi e credenziale già custoditi privatamente;
non richiederli di nuovo. Restano aperti implementazione del workflow FTP,
audit/mapping durevoli, T07 end-to-end
e le sole verifiche puntuali di
isolamento/capability necessarie all’operazione. Le autorizzazioni specifiche
per scrittura, promozione e pubblicazione restano separate.

## Collaudo T03a della pagina autorizzata

T03a ha verificato la lettura circoscritta con controllo di identità. La prova
non certifica rendering, isolamento SQL o permessi di pubblicazione. Questi
limiti non annullano l’esito positivo: non ripetere la lettura già verificata.
Per un’operazione successiva verificare solo i controlli residui che le sono
necessari; i controlli GitHub T02a risultano verificati. Il piano Register.it
non offre SSH/SFTP; FTP non cifrato è il canale concordato per file/codice
tema su staging e produzione. Per D92 il trasferimento va automatizzato,
senza passaggi manuali; resta da implementare il workflow FTP.

## Ultimo ciclo locale T05–T07

1. T05 — il journal rifiuta prima dell’intento un ID già associato a un’altra fonte. Test sintetico senza modifica del journal in conflitto.
2. T06 — contratto TT3 rieseguito sul candidato e sulla copia locale documentata del parent. Parser, sei template, isolamento Home, blank ereditato e 18 casi negativi superati. Nessun file del tema modificato.
3. T07 — la riscrittura rifiuta due identità di pagina con lo stesso URL di destinazione. Test sintetico del conflitto.

127 test Python superati su 3.11 e 3.13, lint PHP e `git diff --check` superati. Restano aperti i gate live, la revisione visuale e le autorizzazioni distinte per promozione e pubblicazione. Nessuna scrittura WordPress o deployment.

## Ciclo locale precedente

1. T03a — test locali per letture circoscritte e controllo d’identità. Le verifiche remote restano soggette ai gate applicabili.
2. T02a — nota storica di preparazione locale: i test statici del probe furono rafforzati senza avviare run in quel ciclo. Le successive verifiche GitHub sono riportate nella riconciliazione operativa sopra e prevalgono per lo stato corrente.
3. T04 — la riconciliazione rifiuta anche un URL cambiato per un allegato riusato. Test su snapshot sintetici. Nessun upload eseguito.

I tre interventi sono preparazioni locali. Restano aperti i criteri operativi dei rispettivi pacchetti.

## Ripresa delle verifiche precedenti

Le verifiche precedenti hanno controllato identità e lettura in un perimetro
circoscritto. Restano separati i gate di isolamento, rendering e autorizzazione
delle scritture. Vedi il [playbook CLI](../.codex/playbooks/cli-editoriale.md).

## Ripresa corrente — 19/12/2026

La roadmap resta autorevole. Il checkout e l’installazione WordPress sono
ambienti distinti. I risultati storici valgono solo per il perimetro verificato.

| Area | Stato utile alla ripresa |
|---|---|
| REST/CLI | Verificate identità del sito e lettura circoscritta di una pagina. Le prove sintetiche restano distinte dalle verifiche live. |
| T02a | CI, protezione `main`, configurazione environment e probe staging verificati; non ripetere. D90–D92 fissano FTP, credenziale comune e nessun upload manuale. D93–D94 fissano test WordPress locale → PR/CI → dispatch con ZIP CI immutabile a staging → review → approvazione production → stesso ZIP in produzione; il workflow deve serializzare per target, confrontare baseline, rileggere backup e caricare solo differenze con verifica hash/rinomina. Implementazione e collaudo restano aperti. |
| T04/T05 | Flussi locali di pianificazione e riconciliazione disponibili; persistenza, diritti e autorizzazioni di scrittura restano gate distinti. |
| T06–T11 | Preparazioni locali per template, rilascio, pilota, misure, MCP e GLB. Restano revisione visuale/editoriale, promozione/pubblicazione, misure reali, interoperabilità MCP e modello verificato. T10 è opzionale e T11 segue un percorso separato. |

### Prossimo passo

1. Non ripetere le verifiche di identità/lettura staging già concluse. Un target diverso richiede una verifica circoscritta.
2. T01b conserva come residuo solo isolamento/capability pertinente; il probe CI non equivale a un rilascio.
3. Prima di scritture T04/T05 verificare recuperabilità, mapping, target e conflitti. Le scritture richiedono consenso circoscritto; promozione e pubblicazione restano autorizzazioni distinte.

Per REST usare il [playbook](../.codex/playbooks/wordpress-rest-sola-lettura.md). Per le prove locali usare HTTP simulato. Non includere nel repository dati di accesso, identificatori o risultati riferiti a singoli target.

### Verifiche del ciclo storico

117 test Python superati con Python 3.11 e 3.13, 4 controlli PowerShell simulati e `git diff --check` riuscito. Nessun deploy o modifica WordPress. I risultati storici sotto sono conservati come contesto.

### Stato riportato nelle sessioni precedenti

- T03 è integrato; T03a resta un candidato HTTPS GET con fallback REST e non è
  un comando CLI live. I gate di identità, isolamento e consenso restano aperti.
- T04/T05: la CLI locale supporta controllo, piano, anteprima e dry-run delle
  bozze. L’adattatore WP REST HTTPS non è collegato alla CLI; 19 test mirati
  coprono trasporto, apply e riconciliazione con HTTP simulato. Nessun upload
  live; backend, metadati, persistenza, diritti e gate operativi restano aperti.
- Verifiche offline del 15/12: 78 test Python superati per CLI, media, bozze,
  anteprima e ambienti simulati. Contratto PHP TT3, parser locale e lint superati.
  Il test JavaScript Gutenberg non è stato rieseguito perché manca la copia
  locale di jsdom 29.1.1 richiesta dal playbook; resta valido solo l’esito
  storico già documentato.
- T06: sei template sono disponibili nella baseline Git 1.1.0; il candidato
  1.1.1 non dimostra parità. Revisione visuale, demo ed editing restano aperti.
- Decisione D69: la revisione resta protetta e distinta dalla pubblicazione.
  L’accettazione del metodo non autorizza modifiche o pubblicazione.
- Le modifiche editoriali ordinarie richiedono confronto circoscritto, backup
  recuperabile e rilettura; l’isolamento SQL resta una verifica distinta.
- T01 assessment circoscritto e T03a lettura singola sono conclusi nel perimetro
  verificato. T01a/T01b conservano lacune specifiche di isolamento/capability;
  non rifare i controlli già riusciti. T02a GitHub CI/gate è verificato; il
  piano Register.it senza SSH/SFTP confermato; FTP concordato per entrambi gli
  ambienti; processo operativo e separazione credenziali restano aperti. T07/T08/T09
  sono aperti; T10–T15 non bloccano il percorso MVP.

### Work package precedenti

Avanzamento locale T09/T10/T11. Aggiunti confronto delle durate editoriali, adattatore MCP stdio per anteprime locali e controllo preliminare GLB con riferimenti di revisione. [Istruzioni e limiti](optional-tracks.md). Restano da raccogliere misure editoriali reali, verificare l’interoperabilità MCP e acquisire un modello con scala, diritti e prestazioni verificati. T10 è facoltativo e T11 rimane separato dal percorso editoriale.

Avanzamento locale T06/T07/T08. I test sintetici coprono i collegamenti dichiarati e i riferimenti di revisione. Le verifiche visuali, la revisione umana e l’eventuale pubblicazione restano distinte.

Nota storica del ciclo offline T03a/T04/T05: i test sintetici coprono letture circoscritte, riconciliazione e rifiuto di proposte malformate. La successiva lettura remota T03a circoscritta è stata verificata; non ripeterla. T04/T05 richiedono ancora verifica di persistenza, diritti e autorizzazione per le rispettive operazioni.

Il quadro T04 precedente rimane valido per i gate operativi.

**Nota storica T04 — trasporto offline verificato e gate separati aperti.** L’adattatore è coperto da test HTTP simulati per successi ed errori. Nessun upload remoto. Il riferimento ai gate T01/T01a/T01b/T02a/T03a descrive quel ciclo e non lo stato corrente; vale la riconciliazione del 30/12/2026 nella sezione Gate operativi sopra.

Prossimo passo di quel ciclo storico: colmare i gate allora aperti. Per lo stato corrente non ripetere T01, T03a o i controlli GitHub T02a già verificati; seguire i residui indicati nella riconciliazione sopra. Revisione, promozione a bozza e pubblicazione mantengono autorizzazioni distinte.

### Fonti e custodia

Le evidenze specifiche dei target e dei materiali non sono riportate qui. Questo
documento riporta stato redatto e criteri generali; per i criteri di ambiente e rilascio
consultare [ambienti](environments.md) e [deployment](deployment.md).

### Vincoli e metodo già documentati

- Le prove precedenti valgono solo per il perimetro esaminato e non estendono automaticamente autorizzazioni a nuovi rilasci, produzione o scritture editoriali. [Decisioni D34–D42](decision-log.md).
- WordPress resta autorità del pubblicato; T06/T07, diritti media, editing visuale e gate della pipeline restano aperti.
- Per i criteri generali consultare [architettura](architecture.md), [deployment](deployment.md) e [assessment](assessment.md).
- Cronologia e limiti precedenti sono nella [relazione template](template-editoriali.md), nella [serializzazione](serializzazione-gutenberg.md), nel [contratto TT3](contratto-regressione-tt3.md) e nell’[assessment](assessment.md). Prevalgono lo stato corrente e la roadmap.

La verifica manuale del provider e i risultati storici non attestano da soli
identità della sessione, rendering o permessi di pubblicazione. Riutilizzare
solo verifiche ancora pertinenti senza estenderne il perimetro.

Incremento offline T04: marcatore CDM1 e conversione dei record REST simulati in snapshot implementati. Suite Python 82 test PASS, incluso upload simulato e riuso. Restano da verificare persistenza dei campi e completezza dell’inventario. Nessuna scrittura WordPress live. I gate sopra restano aperti.

Incremento offline T04 successivo: importazione CLI di export REST paginati con verifica di totali, origine e metadati CDM1. Test sintetici per export incompleto, duplicati e drift. Nessuna verifica live. Restano persistenza backend e gate operativi.

## Incrementi offline successivi T05 e T07

Riconciliazione delle bozze implementata con confronto di snapshot e proposta.
Manifest T07 e piano di promozione in sola lettura verificano revisione,
digest di approvazione fornito, collisioni e mapping dei riferimenti.
Nessuna scrittura live. Restano da verificare autenticità dell'approvazione,
inventari aggiornati, riscrittura dei blocchi, audit e gate operativi.

## Incrementi offline T07 successivi

Riscrittura dei blocchi immagine e dei collegamenti dichiarati verificata
su contenuti sintetici. Il controllo della pubblicazione confronta hash,
identità e revisione della bozza con un'approvazione separata. Nessuna
pubblicazione eseguita. Provenienza delle evidenze, autenticità del revisore,
audit durevole e gate live restano da verificare.

## Esito revisione architetturale — nota storica superata per lo stato dei gate

Baseline del checkout `71a7644` con incrementi locali non integrati. Corretti
il recupero T04 su hash divergente, i conflitti di ID T07, la validazione dei
target e i riferimenti residui negli attributi HTML. La frase sui gate remoti
da verificare descrive quel checkpoint e non prevale sulla riconciliazione
operativa del 30/12/2026 riportata sopra.

## Ripresa dopo i controlli del trasporto

Le verifiche locali del candidato T03a passano. I limiti dei controlli live
restano distinti dalle prove locali. Il vincolo SQL condiviso è documentato
separatamente. Le istruzioni di verificare CI e protezioni GitHub sono note
storiche, superate dalla verifica T02a registrata sopra; i gate del rilascio
che restano aperti sono il workflow FTP automatizzato, audit/mapping e T07.

Correzione successiva della persistenza maschera: “Conferma e salva maschera”
scrive la maschera per carta in localStorage con identità/hash e crop, senza
creare o modificare una registrazione spaziale. Export/import JSON include
maschere autonome e convalida hash e poligono. Sono coperti round-trip mask-only
e rifiuto di hash/poligono non validi. Un’istruzione precedente indicava per
errore “Conferma e salva registrazione” per M06 senza trasformazione: il click
non ha salvato né approvato una registrazione. L’accettazione browser di questa
correzione era ancora pendente nel checkpoint storico.

