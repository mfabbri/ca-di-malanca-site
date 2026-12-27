# Incremento corrente e prossimo passo

## T13a + T13b + T13b.1 — accepted and closed 27/12/2026

The operator accepted real-card catalog and comparison M01–M07, Editor-only
provisional overlays, homologous-reference entry and similarity/affine fitting,
non-destructive crop/mask, polygon confirmation and storage, v2 JSON export,
origin-scoped localStorage, and JSON import plus replay/persistence on the second
origin. The operator also reviewed the real OpenCV pilot previews. The triangular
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

Automated checks: viewer 24/24; repository Python suite 255/255; private pilot
CLI suite 5/5; viewer production build passed; git diff --check passed. Build
reports the existing large JavaScript chunk warning. The independent read-only review found a real M05 import overwrite path; it was
corrected, and the final pass found no remaining blocker in the reviewed scope.

Non-blocking improvements recorded: persist the last selected card, and make
import completion/error feedback more visible. Residuals remain: clean `npm ci`
with trusted TLS, operator fullscreen check, and the bundle-size warning. The
operator's mask cross-origin test does not close the separate T12a calibration
persistence check.

T13a, T13b and T13b.1 are complete and operator accepted. T13c has not started.
The parent T13 roadmap still includes timeline/source work and has no detailed
T13c exit criteria. T14 also depends on T11, which remains partial; T15 depends
on completion of T13. No later implementation increment is eligible until a
separate roadmap decision defines the remaining T13 scope.

## T12a — baseline funzionale V08f

Il package locale ora serve in development e preview gli asset privati esistenti
senza copiarli nel repository. Test e build passano; i controlli HTTP hanno
confermato GLB, Basis JS/WASM, mappa, legenda, foto e catalogo reale. Il browser
ha renderizzato il modello con 2.000.151 triangoli e 11 texture e ha mostrato
12 punti in Editor. Visitatore resta filtrato perché i record della fonte sono
non revisionati. UUID, coordinate, chiave localStorage e chiave calibrazione
sono conservati; il caricamento locale unisce i dati salvati senza sostituirli.

T12a è accettato dall’operatore. Restano da verificare un `npm ci` pulito dopo
il ripristino del TLS npm fidato, fullscreen nel browser dell’operatore e la
persistenza della calibrazione tra origin differenti. Per development e
preview impostare localmente `CDM_PLASTICO_PRIVATE_ROOT` e avviare `npm run dev`
e `npm run preview` in `plastico-viewer/`. Il prossimo work package funzionale
è il collaudo visuale operatore e l’accettazione T13a + T13b; T13c resta
bloccato fino a tale accettazione.

## Colori del marchio e del footer

La modifica richiesta usa il rosso della palette `#8B302C` per titolo,
sottotitolo e sfondo del footer. La copia XAMPP è distinta dal checkout Git.
Nella Home il footer usa `legal-footer`; la regola per `cdm-footer`
da sola non lo raggiunge. Il CSS locale include entrambi i selettori.

Per il rilascio del CSS confrontare il sorgente corrente, verificare un backup
per file e controllare l’hash dopo la sostituzione. Manifest, esito e audit
operativi restano nel registro privato. La verifica visiva richiede una
sessione staging autorizzata.

Per riprendere gli accessi FTP usare la custodia indicizzata nel registro
privato. I vecchi helper possono puntare a una configurazione storica.
Il consenso al trasporto in chiaro va circoscritto al rilascio autorizzato.

## T04 — lettura paginata dell’inventario media

Il servizio locale `WordPressMediaInventory` verifica identità e capability,
legge le pagine REST in ordine di ID e controlla totali e metadati prima di
restituire lo snapshot al pianificatore. Rifiuta scritture, pagine incomplete,
duplicati e variazioni dei totali. La prova usa solo HTTP simulato.
La completezza riguarda gli allegati visibili all’account e non attesta i byte.
Restano aperti la verifica del backend reale, la custodia del ledger e i gate
per gli accessi e le scritture live. Nessuna operazione live eseguita.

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

## Sintesi tecnica T07 — rilascio e DriveHub

Il renderer di promozione supporta mapping DriveHub espliciti nel manifest.
L’inventario di destinazione deve concordare su ID, hash del file, stato attivo
e riferimenti alle prove di accesso e recupero. Diritti e provenienza sono
vincolati al manifest approvato. Gli shortcode semplici vengono riscritti con
gli ID di destinazione. Sintassi non supportata, mapping mancanti o inutilizzati
e riferimenti discordanti bloccano il piano.

Il pacchetto congelato comprende piano, contenuto e inventario. Il controllo
richiede un hash atteso conservato separatamente e rivalida le osservazioni
correnti con tipi rigorosi per gli ID. Il controllo dei riferimenti staging
negli attributi Gutenberg gestisce anche prefissi URL maiuscoli. Un genitore
previsto dal manifest deve essere presente nella verifica della bozza.
Vedi [pacchetto congelato](release-freeze.md).

La suite Python locale ha superato 224 test, inclusa la simulazione di
promozione e pubblicazione con risposte perse. Il controllo delle evidenze
fornite non autentica i revisori, non misura i byte remoti e non autorizza
scritture. Per gli esiti staging e le revisioni effettive consultare il registro
privato dell’operatore. Non ripetere sostituzioni già riconciliate.

Prima di un rilascio restano necessari riscontri aggiornati su identità,
diritti, accesso e recuperabilità, trasporto condizionale verificato, audit
durevole e consensi distinti per creazione della bozza e pubblicazione.
Il prossimo passo operativo è verificare questi gate nel perimetro autorizzato.

## Revisione visuale e strategia media

L’operatore ha confermato link, grafica e testi delle quattro proposte.
Ha dichiarato utilizzabili dall’associazione le immagini provenienti dal
vecchio sito. La dichiarazione riguarda le immagini esaminate e non attesta
i diritti del PDF. Le revisioni approvate sono state rilette e associate
privatamente agli snapshot. Il mapping storico divergente resta conservato.

Il backup cifrato dei contenuti e dei file staging nel perimetro è stato
riletto con verifica SHA-256. Il PDF esterno è escluso dal backup binario.
L’operatore ha caricato le copie delle immagini in una nuova cartella DriveHub.
Nomi e dimensioni corrispondono alle copie locali. Nei permessi consultati
non risultano accessi pubblici. L’identità SHA-256 dei byte su Drive resta
da verificare. Il mapping privato associa le immagini ai punti d’uso.

La prova DriveHub sulla Home privata è stata verificata dall’operatore su
desktop e telefono. Le fotografie sono visibili; il logo era già corretto.
La resa delle copie usa un adattamento circoscritto per evitare la barra
della galleria. La conferma visiva riguarda la prova effettuata.

Le quattro pagine editoriali staging sono state poi confermate dall’operatore.
Il confronto REST aveva rilevato revisioni diverse dalla precedente base.
Dopo la conferma sono stati rimossi i blocchi di lavorazione dalla pagina
Associazione, conservando lo stato privato. La rilettura ha verificato la
correzione e l’invarianza delle altre tre pagine. La nuova base è registrata
privatamente insieme al backup recuperabile e all’audit cifrato.

Per lo stato delle sostituzioni media consultare l’ultima riconciliazione nel
registro privato. Confrontare il candidato con il contenuto corrente prima di
qualsiasi scrittura per evitare sostituzioni duplicate. Rimozione degli
originali e pubblicazione richiedono decisioni separate. Il risparmio netto
hosting resta da misurare su un perimetro comparabile, includendo cache e anteprime.
Il collaudo FTP storico copre due directory e non misura il delta netto totale.
Conservare mapping, hash e journal nel registro privato.

Il controllo locale delle note usa blocchi espliciti e hash della revisione.
Il flusso REST ha salvato il backup prima della scrittura e verificato il
contenuto riletto. La rimozione ha incluso i dati provvisori del blocco RUNTS,
che richiedono verifica prima di un eventuale reinserimento pubblico.
La suite Python della sessione ha superato 194 test. Il controllo REST non
certifica l’assenza di modifiche concorrenti future.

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
182 test superati. Il collaudo staging della copia privata resta distinto
dai test offline.

## T07 — collaudo congiunto offline

`release-rehearse` collega creazione della bozza e pubblicazione sullo stesso
inventario simulato, confrontando la bozza creata con la revisione fornita.
Le risposte perse sono riconciliate separatamente senza ripetere le scritture.
La suite Python completa ha superato 177 test e `git diff --check` è riuscito.
Il collaudo è locale e non attesta un trasporto condizionale operativo.
Restano aperti verifica del trasporto sul target, backup recuperabile, audit
privato durevole, revisione e consensi distinti per promozione e pubblicazione.
Nessuna operazione live è stata eseguita.

## Verifiche della sessione — ambiente locale e lettura staging

- Il controllo staging autorizzato in sola lettura ha verificato identità HTTPS,
  autenticazione REST e capability `edit_pages`. Non ha letto pagine né
  verificato permessi di pubblicazione, isolamento SQL o scritture.
- WordPress locale 7.2, PHP 8.3, WP-CLI, Python 3.13 e Node 22 sono stati
  verificati. Il database e gli URL locali risultavano loopback. Il routing
  REST locale ha risposto correttamente nel processo WP-CLI.
- Il test DriveHub locale autorizzato ha completato backup privato,
  attivazione temporanea, verifiche e ripristino. Il plugin è stato
  riconfermato inattivo. Il backup resta in custodia privata.
- Il test Gutenberg ora gestisce le impronte note degli errori CSS di jsdom.
  La verifica riguarda serializzazione e struttura. La resa visiva resta
  da controllare separatamente.
- Suite Python principale con 175 test superati. Test degli strumenti con
  41 superati e uno saltato. Contratti PHP/TT3, DriveHub simulato,
  JavaScript e controlli PowerShell simulati superati.

Vedi [serializzazione Gutenberg](serializzazione-gutenberg.md) e
[verifiche DriveHub](drivehub-rest-offline.md). Restano aperti il collaudo
visivo su dispositivi reali e i test di scrittura sul target autorizzato.
La pubblicazione condizionale T07 richiede ancora un trasporto verificato,
backup recuperabile e consenso circoscritto. Nessuna scrittura staging o
produzione è stata eseguita nella sessione.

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

162 test Python superati su fixture. Restano da verificare custodia e
serializzazione operative del journal, autenticità delle approvazioni e
completezza degli inventari. Nessun trasporto live collegato o eseguito.
Il collaudo operativo T07 richiede i prerequisiti e i consensi previsti.

Per la procedura concordata e le lacune di implementazione consultare
[Flusso editoriale tra gli ambienti](flusso-editoriale-ambienti.md).
Le identità, le revisioni effettive e le ricevute di allineamento restano
nel registro privato. Prima di ulteriori scritture verificare la baseline
e ottenere il consenso per il target interessato.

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

## Ripresa DriveHub

Tre incrementi locali successivi

- T05 limita la lettura del piano media e rifiuta chiavi JSON duplicate.
- T06 gestisce i link di navigazione con destinazioni ambigue usando il fallback alla home. Il candidato child già preparato per staging richiede riconciliazione prima di un eventuale rilascio.
- T07 rileva anche i riferimenti staging relativi alla radice quando staging è in una sottocartella.

Verificati 148 test Python, parser e contratti editoriali PHP, regressione TT3 con 18 casi negativi e diff check. Nessuna operazione live. T04–T07 restano parziali, con revisione visuale, mapping e consensi operativi ancora da verificare.

Incremento locale T05 — l’anteprima distingue immagini e PDF tramite MIME. I PDF riusabili diventano collegamenti, le immagini mantengono i blocchi Gutenberg. I test sintetici non attestano un’integrazione dei moduli DriveHub con gli allegati WordPress. Restano da definire il mapping e la verifica dei diritti per l’uso operativo.

L’operatore conferma la foto visibile e il video nel lightbox. La miniatura video resta grigia e viene rinviata. Proseguire con i flussi verificati di foto e PDF nel perimetro T04, mantenendo aperti i criteri residui. T05 può proseguire offline sui media idonei. Per T06 e T07 restano validi i prerequisiti e i consensi distinti della roadmap.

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

Verificare il perimetro necessario per i gate T02a e T04/T05, inclusi custodia e recuperabilità di audit/mapping, prima di proporre scritture circoscritte autorizzate. Per T06 riusare le demo e le evidenze private esistenti, completando la revisione visuale/editoriale e le prove pertinenti. Non ripetere accessi già verificati. T07 resta in attesa dei prerequisiti. Per ogni operazione live serve consenso specifico.

## Gate operativi — verifica aggiornata

- T02a: verifica GitHub in sola lettura completata. Ruleset attivo, check obbligatorio e strict, nessun bypass rilevato. Entrambi gli ambienti limitati a main, bypass amministrativo disabilitato. Production richiede un revisore e consente la self-review prevista dalla decisione operativa.
- Il probe senza deploy è riuscito per staging. Il run production è stato avviato e risulta ancora pending, senza job o approvazioni pendenti esposti dall’API all’ultima lettura. Non è stato approvato dall’agente. Verificare l’esito dalla sessione dell’operatore.
- Nessun segreto risulta configurato negli ambienti o nel repository. Metodo di deploy, custodia separata delle credenziali e backend operativo di audit/mapping restano da definire e verificare. Nessun deploy eseguito.
- T01b: la documentazione e le sessioni precedenti confermano l’accesso REST e il vincolo del database condiviso. Le evidenze reperite lasciano aperti routing effettivo e privilegi SQL. Non è stato reperito un rapporto successivo che attesti la chiusura. Nessuna nuova query SQL eseguita. Per la normale editoria REST non ripetere i grant a ogni modifica.

Il gate complessivo resta aperto. Per le operazioni che dipendono dall’isolamento occorre l’evidenza privata pertinente. Le scritture richiedono i controlli circoscritti e il consenso già previsti.

## Collaudo T03a della pagina autorizzata

La lettura HTTPS della sola pagina principale di prova staging è riuscita con Python 3.13 nel contesto autorizzato esterno alla sandbox. Il mapping privato è stato confrontato con il target indipendente e la fonte attesa. Identità, account, capability `edit_pages` e contenuto raw della pagina sono stati verificati. Il comando restituisce solo esiti redatti.

Non sono state elencate altre pagine né effettuate scritture editoriali. Il controllo non certifica rendering, isolamento SQL o permessi di pubblicazione. Restano aperti i gate T02a e T01b pertinenti alle operazioni successive.

## Ultimo ciclo locale T05–T07

1. T05 — il journal rifiuta prima dell’intento un ID già associato a un’altra fonte. Test sintetico senza modifica del journal in conflitto.
2. T06 — contratto TT3 rieseguito sul candidato e sulla copia locale documentata del parent. Parser, sei template, isolamento Home, blank ereditato e 18 casi negativi superati. Nessun file del tema modificato.
3. T07 — la riscrittura rifiuta due identità di pagina con lo stesso URL di destinazione. Test sintetico del conflitto.

127 test Python superati su 3.11 e 3.13, lint PHP e `git diff --check` superati. Restano aperti i gate live, la revisione visuale e le autorizzazioni distinte per promozione e pubblicazione. Nessuna scrittura WordPress o deployment.

## Ciclo locale precedente

1. T03a — aggiunto `staging-page-check` per una sola pagina identificata, con target indipendente e consenso live esplicito. Test su HTTP simulato. La lettura live resta da autorizzare.
2. T02a — rafforzati i test statici del probe per destinazioni, concorrenza e assenza di deployment. Nessuna run GitHub avviata. Gate remoti e metodo di deploy restano da verificare.
3. T04 — la riconciliazione rifiuta anche un URL cambiato per un allegato riusato. Test su snapshot sintetici. Nessun upload eseguito.

I tre interventi sono preparazioni locali. Restano aperti i criteri operativi dei rispettivi pacchetti.

## Ripresa del controllo staging

Il riferimento locale è risolvibile tramite `CDM_SESSION_INDEX` nel processo. Verificarne l’esistenza senza esporre il percorso. La CLI lo usa come alternativa a `--session-index`. Il target richiede ancora verifica indipendente tramite il vincolo dell’helper privato. Vedi il [playbook CLI](../.codex/playbooks/cli-editoriale.md).

Il controllo autorizzato `staging-check` è riuscito con Python 3.13 nel contesto esterno alla sandbox. Nella sandbox il processo Python ha restituito I/O codice 13 durante la richiesta iniziale; PowerShell ha verificato sito e account anche nel contesto iniziale. Il controllo Python esterno ha verificato sito, account e `edit_pages`. Nessuna pagina letta o scritta. Resta distinto il collaudo T03a della lettura di una pagina autorizzata.

## Ripresa corrente — 19/12/2026

La roadmap resta autorevole. Il checkout Git contiene modifiche locali e file non tracciati da preservare. Verificare la root con `git rev-parse --show-toplevel` e lo stato con `git status --short --branch`. Il checkout e l’installazione WordPress XAMPP sono distinti. Non usare la root Git come `wp --path`.

| Area | Stato utile alla ripresa |
|---|---|
| REST | Il controllo PowerShell ha verificato sito e account. L’indice anonimo può rispondere `401 rest_not_logged_in`. La password applicazione custodita è stata importata localmente. Non ripetere creazione, rotazione o login senza una lacuna concreta. |
| CLI | `staging-check` verifica sito, account e `edit_pages` con GET. Il collaudo live dell’identità è riuscito nel contesto autorizzato esterno alla sandbox. `doctor` e `pages list/get` restano su fixture. |
| T02a | Configurazione GitHub verificata, probe staging riuscito e production pending all’ultima lettura. Metodo di deploy e custodia restano aperti. |
| T04/T05 | Ledger media vincolato al target e journal bozze con intenti e riconciliazione locali. Backend operativo, custodia, diritti e autorizzazioni di scrittura restano aperti. Nessuna scrittura staging eseguita in questa sessione. |
| T06–T11 | Preparazioni locali per template, rilascio, pilota, misure, MCP e GLB. Restano revisione visuale/editoriale, promozione/pubblicazione, misure reali, interoperabilità MCP e modello verificato. T10 è opzionale e T11 segue un percorso separato. |

### Prossimo passo

1. Riusare il controllo di identità e della pagina di prova già riuscito. Per eventuali nuove verifiche autorizzate seguire la [diagnosi del contesto Python](../.codex/playbooks/cli-editoriale.md#diagnosi-del-diniego-io-python-su-windows). Ogni altra pagina richiede un perimetro separato.
2. Verificare dalla sessione operatore l’esito del probe production. Restano da validare metodo di deployment e custodia dei segreti. Il probe non esegue deploy. T01b e isolamento SQL conservano evidenze e limiti distinti.
3. Prima di scritture T04/T05 verificare backup recuperabile, mapping/audit persistenti, target e conflitti. Le scritture richiedono consenso circoscritto. Promozione e pubblicazione restano autorizzazioni distinte.

Per REST usare il [playbook](../.codex/playbooks/wordpress-rest-sola-lettura.md). Per le prove locali usare HTTP simulato. Il registro privato indicizzato contiene credenziale, target e riferimenti operativi. Non copiarne percorsi, account, URL, ID, hash o contenuti in Git. Consultare solo le voci pertinenti e riusare i risultati ancora validi.

### Verifiche del ciclo storico

117 test Python superati con Python 3.11 e 3.13, 4 controlli PowerShell simulati e `git diff --check` riuscito. L’importazione DPAPI è stata verificata senza esporre il segreto. Nessun nuovo accesso live Python, deploy o modifica WordPress. I risultati storici sotto sono conservati come contesto.

## Contesto delle sessioni precedenti

Aggiornato al 16/12/2026 - baseline Git `71a7644`; stato codice e gate redatti. La [roadmap](roadmap.md) resta il piano autorevole; lo stato distingue codice integrato, risultati verificati e controlli ancora aperti.

### Stato riportato nelle sessioni precedenti

- Il controllo PowerShell di identità REST può usare l’indice autenticato quando la discovery anonima restituisce `401 rest_not_logged_in`. La procedura e il troubleshooting sono nel [playbook REST](../.codex/playbooks/wordpress-rest-sola-lettura.md). Il controllo verifica sito e account, senza chiudere T03a Python o i gate di capability e isolamento.

- T03 integrato; T03a candidato HTTPS GET con fallback `?rest_route=`, non comando CLI live. Gate identità/isolamento/custodia/consenso aperti.
- T04/T05: la CLI locale supporta `media check`, `media plan --dry-run`, anteprima e draft dry-run; il bridge WP-CLI è verificato su bozza sintetica. L'adattatore WP REST HTTPS introdotto in questo incremento non è collegato alla CLI; 19 test mirati coprono trasporto, apply e plan/reconciliation con HTTP simulato. Nessun upload/apply live. Restano backend e metadati per la riconciliazione, custodia del ledger, diritti e gate operativi. DriveHub trial parziale (routing server, audio/seek, accesso/revoca, cache/banda, editing, diritti). [Criteri](roadmap.md#t04--prova-di-fattibilità-google-drive).
- Avanzamento T04/T05 (13/12): il flusso CLI end-to-end passa su fixture sintetiche. `media reconcile` marca creazioni persistite come recuperate, elenca elementi mancanti e fallisce su drift o riuso scomparso. WP-CLI locale ha verificato una nuova bozza e il suo aggiornamento senza duplicazione, con mapping, fingerprint e due audit persistiti; il piano successivo non applicato risulta `unchanged`. Nessun accesso o write staging/produzione; dettagli identificativi e snapshot restano locali.
- Verifiche offline 15/12: 78 test Python superati per CLI, media, bozze, anteprima e staging simulato. Contratto TT3 PHP, parser locale e lint superati. Il test JavaScript Gutenberg non è stato rieseguito perché manca la copia locale di jsdom 29.1.1 richiesta dal playbook. Resta valido l'esito storico documentato, senza attestare una nuova verifica.
- T06: sei template in Git 1.1.0; trial staging 1.1.1 D41/D42, parità non dimostrata. Revisione visuale post-trasferimento, demo ed editing aperti; non ricreare proposte già esistenti. Home/Associazione/approfondimenti privati: ultima revisione, accessi validatori, orari/periodo, fonti e diritti pendenti. [Evidenze](assessment.md#revisione-privata-di-home-e-associazione).
- Decisione D69: niente upgrade del controllo accessi staging; i revisori accedono con i propri account e consultano manualmente una pagina alla volta dalla console WordPress. Modalità accettata. La diagnosi dei preview frontend resta nel registro privato e non blocca questo flusso. [Dettagli e limiti](environments.md).
- Operazioni editoriali ordinarie: usare le API REST dello staging documentato con controlli mirati al record, backup, confronto e audit; non richiedere connessioni DB dirette o nuove verifiche dei grants per ogni modifica. Il controllo SQL resta separato per le operazioni che dipendono dall’isolamento. Dati e risultati operativi restano nel registro privato. [Procedura e decisione](environments.md).
- T01/T01a/T01b/T03a restano parziali e richiedono le prove pertinenti prima di integrazione live. La base CI T02a e integrata; metodo di deployment, gestione separata dei segreti e verifica dei gate restano controlli distinti. T07/T08/T09 sono aperti; T10-T15 non bloccanti.

### Work package precedenti

Avanzamento locale T09/T10/T11. Aggiunti confronto delle durate editoriali, adattatore MCP stdio per anteprime locali e controllo preliminare GLB con riferimenti di revisione. [Istruzioni e limiti](optional-tracks.md). Restano da raccogliere misure editoriali reali, verificare l’interoperabilità MCP e acquisire un modello con scala, diritti e prestazioni verificati. T10 è facoltativo e T11 rimane separato dal percorso editoriale.

Avanzamento locale T06/T07/T08. Il child aggiunge gestione del testo lungo e del focus in colori forzati. La riscrittura T07 limita la sostituzione ai collegamenti degli elementi `a`. Il controllo offline T08 verifica i riferimenti di revisione legati al manifest, senza attestare l’approvazione umana. [Procedura pilota](pilot-readiness.md). Il collaudo visuale staging, la promozione e la pubblicazione restano aperti.

Avanzamento locale T03a/T04/T05. Il candidato staging e l’adattatore media gestiscono l’indice REST protetto con controllo di identità e capability. La riconciliazione bozze rifiuta proposte malformate anche con digest coerente. Suite Python e diagnostica PowerShell superate su fixture. Le prove live del candidato e degli upload restano aperte. Il prossimo controllo utile è T03a sul perimetro autorizzato, dopo verifica delle evidenze T01b pertinenti. T04/T05 live richiedono approvazione circoscritta e audit recuperabile.

Il quadro T04 precedente rimane valido per i gate operativi.

**T04 - trasporto offline verificato e gate operativi aperti.** L'adattatore WP REST HTTPS verifica l'identità del sito, l'account e la capability `upload_files`, quindi invia multipart senza seguire redirect. I test HTTP simulati coprono successo, mismatch identità/capability, redirect, URL risposta non coerenti e metadati rifiutati prima della rete. Nessun upload live. Restano da verificare backend e metadati per la riconciliazione, custodia effettiva del ledger, diritti e gate T01/T01a/T01b/T02a/T03a.

Prossimo passo gate: riusare evidenze già archiviate e colmare i controlli T01/T01a/T01b/T03a e i gate T02a pertinenti prima delle scritture staging. Il metodo di deployment e la custodia dei segreti restano da validare. Revisione staging, promozione a bozza e pubblicazione production mantengono autorizzazioni distinte.

### Fonti e custodia

I dettagli operativi e le evidenze sensibili restano nel registro privato; questo documento riporta solo stato redatto e criteri generali.

Nel registro privato `session-index.json`, fuori checkout/webroot, riusare i riferimenti per il proprio perimetro:

| Voce | Uso e autorità |
|---|---|
| `homepage_trial` | Manifest, mapping e artefatti D25; approvazione visuale del design precedente al trasferimento. Non è il manifest del child installato |
| `theme_trial_preparation` | Confronto ed export logico REST precedenti: evidenza storica, non backup esatto del filesystem né stato corrente |
| `theme_source_reconciliation` | ZIP sorgenti dell’operatore, parent header, candidato riconciliato e piani; il manifest aggiornato conserva il precedente. Non rifare la riconciliazione |
| `theme_transport_check` | Sola negoziazione TLS iniziale rifiutata, senza autenticazione: non è il risultato della prova FTP successiva |
| `theme_ftp_trial` | **Esito corrente della prova child:** manifest completato, backup, audit cumulativo/ricostruito e snapshot prima/dopo; revisione visiva post-trasferimento pendente |
| `association_review` | **Proposte editoriali correnti:** mapping e hash aggiornati, collegamenti di anteprima, fonti e revisioni, riscontri di accesso e consegna privata corrente. Le bozze locali e gli HTML iniziali non sono sincronizzati con le successive revisioni staging |
| `drive_storage_trial` | Confronto iniziale Drive e mapping della pagina privata di collaudo; non ricreare pagina o campioni |
| `drivehub_trial` | Plugin/versione, moduli correnti, stato della sola copia PDF pubblica, riscontri operatore, misura FTP e audit privati; gli stati intermedi non sostituiscono i mapping aggiornati |

Il registro conserva inoltre credenziale REST, inventario/analisi precedenti e archivio documentale privato. Recuperare dalla chat soltanto il riferimento mancante; non enumerare credenziali o chiedere nuovamente schermate. Nel Git pubblico decisioni, metodo, progressi e limiti; percorsi concreti, configurazioni reali, hash operativi, raw, ID, audit e materiale non approvato restano privati.

### Vincoli e metodo già documentati

- Browser dell’agente escluso. D41 riguarda la sola prova child conclusa; la successiva misura FTP media ha un consenso distinto in D56, limitato alla lettura di due directory staging. Nessuna estensione automatica a rilasci, produzione o scritture editoriali. [Decisioni D34–D42](decision-log.md).
- WordPress resta autorità del pubblicato; T06/T07, diritti media, editing visuale e gate della pipeline restano aperti. Nessun ripristino dell’intero DB condiviso; D17 e gli accessi già verificati non vanno ridiscussi senza una lacuna concreta.
- Per il metodo usare [prova child staging](../.codex/playbooks/wordpress-prova-child-staging.md), [rilascio](../.codex/playbooks/wordpress-modifica-rilascio.md), [REST in lettura](../.codex/playbooks/wordpress-rest-sola-lettura.md) e [homepage D25](../.codex/playbooks/wordpress-homepage-rest.md) secondo il perimetro. Una correzione locale dei rapporti non giustifica nuove letture live o scritture remote.
- Cronologia e limiti precedenti sono nella [relazione template](template-editoriali.md), nella [serializzazione](serializzazione-gutenberg.md), nel [contratto TT3](contratto-regressione-tt3.md) e nell’[assessment](assessment.md). Non riprendere come attuali i loro prossimi passi storici; prevalgono questo stato e la roadmap.

La procedura per la ricognizione manuale del pannello provider è nel [playbook staging/CI-CD](../.codex/playbooks/staging-ci-cd.md). In questa sessione non sono state modificate impostazioni, file o contenuti. Le schermate di login e di contenuto non permettono di concludere se la seconda fosse anonima, perché lo stato della sessione browser non è stato registrato. Riutilizzare le prove REST storiche dell’[assessment](assessment.md), senza ripetere accessi o predisposizione credenziali.

Incremento offline successivo T04: marcatore CDM1 e conversione dei record REST simulati in snapshot implementati. Suite Python 82 test PASS, incluso upload simulato e riuso. Restano da verificare su backend autorizzato persistenza dei campi, completezza inventario e custodia ledger. Nessun accesso live o scrittura WordPress. I gate operativi sopra restano aperti.

Incremento offline T04 successivo: importazione CLI di export REST paginati con verifica di totali, ID, origine e metadati CDM1. Test sintetici per export incompleto, duplicati e drift. La completezza dipende dai permessi e dagli header acquisiti; nessuna verifica live. Restano custodia ledger, persistenza backend e gate operativi.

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

## Esito revisione architetturale

Baseline del checkout `71a7644` con incrementi locali non integrati.
Corretti il recupero T04 su hash divergente, i conflitti di ID T07,
la validazione dei target e i riferimenti staging residui negli attributi HTML.
I workflow CI e probe sono presenti nel checkout. Il loro stato remoto
e la custodia effettiva restano da verificare con le evidenze private.
T01/T01a/T01b/T03a e T02a mantengono i gate aperti prima delle operazioni live.
Il prossimo passo è riconciliare le evidenze già disponibili e isolare le
sole verifiche mancanti, con consenso specifico per eventuali accessi live.

## Ripresa dopo i controlli del trasporto

Le verifiche locali del candidato T03a passano. Il controllo REST live non è
stato completato per limiti del runtime. L'impostazione di rete Work risulta
abilitata secondo l'operatore, mentre il processo ha segnalato rete disabilitata.
La causa specifica del disallineamento resta da accertare. Nessuna modifica
a DNS, credenziali o WordPress. Procedura di diagnosi in [environments](environments.md).

Riusare il registro privato indicizzato prima di qualsiasi ulteriore controllo.
Il vincolo SQL condiviso resta documentato separatamente. La verifica GitHub
in sola lettura ha confermato CI e ruleset richiesto al momento del controllo.
I gate environment, il metodo di deployment e la custodia richiedono ancora
verifiche pertinenti. Il probe non è stato avviato.


Correzione successiva della persistenza maschera: “Conferma e salva maschera” ora scrive la maschera per carta in localStorage con identità/hash e crop, senza creare o modificare una registrazione spaziale. Export/import JSON include anche maschere autonome e convalida hash e poligono. Sono stati aggiunti test di round-trip mask-only e rifiuto di hash/poligono non validi. La precedente istruzione che indicava “Conferma e salva registrazione” era errata per M06 senza trasformazione: il click non ha salvato né approvato una registrazione. Nuova accettazione browser della maschera e del round-trip ancora necessaria.
