# Decision log
2026-12-26 — ripristino funzionale del viewer V08f
- D75: Development e preview leggono modello, Basis, materiali del censimento e
  catalogo di calibrazione dagli artefatti privati già esistenti, senza copie
  nel checkout. Il model_id e le chiavi localStorage storiche sono conservati;
  il catalogo locale si unisce agli eventuali record salvati senza sostituirli.
- I 12 record di riferimento risultano non revisionati e restano disponibili
  solo in Editor locale; il filtro Visitatore continua a richiedere revisione,
  approvazione e fonti. Entrambi i server hanno renderizzato modello e texture.
- D75 precede il collaudo operatore registrato in D76.
- D76: Il collaudo operatore del 26/12/2026 accetta la baseline V08f e la
  registrazione automatica corrisponde a V03e su sei riferimenti indipendenti:
  similarità RMS 11,3 mm / LOO 18,8 mm; affine RMS 9,7 mm / LOO 21,1 mm.
  Restano `npm ci` con TLS fidato, fullscreen nel browser operatore e
  persistenza tra origin. Prossimo work package T13a + T13b, non avviato.
- D77: Il successivo collaudo operatore conferma la consultazione/sovrapposizione
  M06 e il calcolo: similitudine RMS/LOO 82,7/196,9 mm; affine 24,7/388,7 mm;
  quattro riferimenti (due indipendenti, due derivati). Il risultato è
  inaffidabile alla luce di etichette sovrapposte, discontinuità tra sezioni e
  possibile deformazione fotografica. Nessuna registrazione M06 è approvata.
  M05 similitudine resta 11,3/18,8 mm; il suo asset V03e e la calibrazione non
  sono stati cambiati. È autorizzato un pilot locale di preprocessing assistito
  separato dalla registrazione spaziale; i risultati privati sono diagnostici,
  non approvano carte o contenuti storici. T13a/T13b restano in attesa di
  accettazione operatore; T13c non è iniziato.
- D78: Il pilot assistito usa OpenCV 4.12 in un virtualenv Python 3.13 privato
  e ha processato M01–M07. M05 originale→derivata V03e: 1.598 ratio match,
  1.585 inlier, RMS di reproiezione immagine 1,11 px e copertura circa 50,7%;
  è emessa una preview di omografia immagine, senza toccare la calibrazione.
  M05→M06: 20 match, 5 inlier, copertura target circa 5,5%; CLAHE ha 16 match,
  5 inlier e copertura circa 1,1%. Nessun miglioramento spaziale è misurato.
  Hash di tutti i sette originali e del derivative M05 invariati. Esito
  diagnostico e manifest sono privati, senza asset/coordinate reali in Git.
  Cinque test Python e 18 test viewer, build, passano; verifica UI operatore
  di maschere/crop/export/import resta separata dall’accettazione automatica.

2026-12-05 — proposed decisions (pending PR review)
- D01: Retain WordPress as published-content authority; separate editorial production from deployment.
- D02: CLI first, MCP adapter optional later; prefer direct REST over browser automation.
- D03: Native Gutenberg-compatible rendering and reusable editorial templates, subject to active theme assessment.
- D04: Default dry-run and drafts; explicit approval for live writes and revision-bound publication; no automatic overwrite of published content in MVP.
- D05: Small testable increments; no secrets or real archival corpus in Git; mocked tests first.
- D06: Purocielo exhibition as pilot; historical sources and media rights reviewed by humans.
- D07: Museum digital twin and WebAR separate deferred track; integration only with reviewed Me.Mo.Ri.A exports.
- D08: Python 3.11+ proposed, verify actual runtime in T01; no framework or dependency choice frozen before assessment.

2026-12-05 — staging extension requested by operator; implementation pending
- D09: Protected, Internet-accessible staging is a mandatory MVP gate; local DEV is not a substitute. Prefer native Register.it staging if verified suitable; separate installation fallback.
- D10: Environment isolation, separate identities and secrets; no database push from staging to production.
- D11: GitHub Actions for remote CI and controlled deployment, subject to hosting and GitHub plan validation. Untrusted PRs never receive deployment secrets.
- D12: Selective release manifest promotion with environment-specific IDs, production draft and separate explicit publish. Existing published pages remain read-only in MVP.
- D13: Production approval must be technically enforced; if GitHub environment reviewers unavailable, use separately authorized operator-controlled execution rather than a weaker automatic gate.

2026-12-05 — revisione documentale richiesta dall’operatore dopo review architetturale; nessuna autorizzazione operativa
- D14: Verificare prima con accessi operatore e documentazione contrattuale; provider solo per capacità non determinabili, configurazioni riservate all’hosting o errori persistenti non diagnosticabili con gli strumenti disponibili.
- D15: Separare T03 offline (approvazione T02 del perimetro, HTTP simulato) da T03a read-only su staging (T01b e consenso ai test live). Il runtime Python sarà verificato in T03, aggiornando la collocazione proposta in D08. T02a e persistenza audit/mapping restano gate prima delle scritture T04/T05; nessun gate di produzione rimosso.
- D16: T01 documenta evidenze e limiti assegnati ai gate, senza certificare target non verificati. Eventuali nuove identità/password richiedono un’azione specificamente autorizzata con target, ruolo minimo, custodia e revoca. Verificare lo staging esistente prima di proporre provisioning; baseline tema richiesta prima di rilascio/rendering, non del client offline.

2026-12-05 — vincolo database condiviso richiesto esplicitamente dall’operatore; revisione del piano, nessuna autorizzazione di scrittura
- D17: Assumere un solo database per staging e produzione con prefissi distinti, sostituendo il precedente requisito DB separato e la relativa richiesta al provider. Restano da verificare tabelle effettive incluse users/usermeta, media scrivibili separati, identità applicative, privilegi SQL e assenza di effetti esterni. I prefissi non isolano privilegi, guasti o ripristini dell’intero DB. Non dichiarare completati T01a/T01b; non autorizzare automaticamente scritture o ripristini. La separazione logica va documentata e verificata secondo environments/deployment; nessuna modifica a sito, DB, credenziali, acquisti, commit o push.

2026-12-05 — collegamento REST staging richiesto dall’operatore; autorizzazione circoscritta
- D18: Autorizzata una password applicazione nel profilo staging esistente, custodia locale DPAPI fuori checkout/webroot e test REST GET con validazione target e identità, senza redirect/fallback a produzione. Nessuna modifica ai contenuti, nuovo account/ruolo, provisioning, commit o push. Il test diagnostico T01 può precedere preview mobile e chiusura dei gate operativi; non certifica isolamento o capability di scrittura né completa T01a/T01b/T03a. La password eredita i permessi del profilo; il client consente soltanto GET. Segreti, helper privati e stato operativo dettagliato restano fuori dal repository pubblico; esiti pubblicabili solo redatti. Alla decisione, generazione/salvataggio e verifica erano pendenti; esito successivo concluso con successo in D18/D19 secondo l’assessment. Non riaprire la predisposizione della credenziale.

2026-12-05 — sostituzione credenziale richiesta e autorizzata esplicitamente dall’operatore
- D19: Autorizzata la revoca della sola voce applicazione dedicata creata in D18, il cui segreto non è stato acquisito, e una sola sostituta nello stesso profilo staging. Prima confermare la rimozione, poi creare e custodire privatamente con DPAPI; test GET già autorizzato in D18. Consentito instradamento temporaneo nel client della sola scheda browser verso il routing REST alternativo noto, senza modifiche persistenti al sito. Nessuna revoca cumulativa, retry automatico su esiti ambigui, modifica contenuti, account/ruolo, commit o push. Alla decisione, revoca/sostituzione/custodia/test erano pendenti; successivamente revoca operatore e sostituzione concluse, file DPAPI importato e test GET riuscito, come riportato nell’assessment. Non autorizza ulteriori rotazioni.

2026-12-05 — inventario editoriale staging richiesto e autorizzato dall’operatore
- D20: Usare il collegamento REST verificato per un inventario editoriale in sola lettura e aggiornare la documentazione. Censire metadati minimi di pagine/articoli con stati e gerarchie, tassonomie e media, senza testi completi, download o dati utenti/donatori; custodia del dettaglio cifrata DPAPI fuori checkout/webroot e sola sintesi redatta in Git. Nessuna modifica contenuti, credenziali, commit o push. Inventario eseguito; limiti e prossimo incremento nell’assessment. Nessuna autorizzazione implicita a scritture o implementazione della CLI.

2026-12-05 — analisi pagina principale e proposta editoriale richieste dall’operatore
- D21: Autorizzata l’analisi REST in sola lettura dei blocchi della pagina principale staging e dei riferimenti immagine, preparazione della proposta editoriale e aggiornamento documentale. Nessuna modifica contenuti, template, tema, commit o push. Analisi e proposta concluse; raw/riferimenti cifrati e bozza testuale revisionabile conservati fuori Git/webroot. Nessun testo storico, diritto media, orario o contatto presunto; nessuna bozza WordPress o pubblicazione autorizzata. Revisione e futura bozza separata restano passaggi distinti e soggetti ai relativi gate.

2026-12-05 — template scelto e prova homepage staging richiesta dall’operatore
- D22: L’operatore chiede di estrarre il pacchetto fornito, provare la homepage senza menu o altri link sullo staging e conservare tutti gli artefatti per prove successive. La guida allegata è fonte tecnica, non consenso ad azioni ulteriori. Originali preservati e variante con identità distinta preparata privatamente, con ZIP installabile, preview statica, diff, hash, controlli PHP/parser e manifest; nessuna installazione o attivazione eseguita. Letture staging mirate al target, alla protezione anonima e alla dipendenza del tema eseguite nel perimetro della richiesta; esiti operativi nel registro privato. Rendering locale impedito dalla policy browser, senza aggiramento; nessun collaudo visivo dichiarato. I gate di isolamento e percorso di rilascio restano aperti e non sono superati dalla sola richiesta di prova. Nessuna modifica a contenuti, template DB, tema attivo, impostazioni, account o credenziali; nessuna pubblicazione in produzione, commit o push.

2026-12-05 — verifica dei prerequisiti della prova staging richiesta dall’operatore
- D23: L’operatore autorizza le verifiche mancanti di isolamento e rilascio per consentire la futura attivazione della prova esclusivamente sullo staging. Riutilizzare i riscontri DB già consolidati; nessuna ripetizione dell’assessment o dei confronti acquisiti. Verifiche REST mirate eseguite, nessuna query SQL o scrittura; limiti del canale operativo e dei filtri template registrati privatamente. Isolamento e rilascio restano non conclusi. La successiva osservazione dell’operatore richiede di distinguere chiaramente evidenze già acquisite da limiti ancora aperti prima di proporre un nuovo controllo. Nessuna autorizzazione a modificare produzione, privilegi, account o configurazioni; nessun commit/push.

2026-12-05 — riesame dell’architetto richiesto dall’operatore, browser escluso
- D24: Delegata analisi indipendente della distinzione tra privilegi amministratore, operazioni REST disponibili e alternative di rilascio. Correzione: la REST core temi documenta lettura, non installazione/attivazione; il ruolo non aggiunge endpoint, ma il limite non equivale a impossibilità universale senza browser. Per una prova grafica valutare prima porting in nuova pagina con template vuoto, media/font e CSS circoscritto via REST, preservando tema attivo e pagina pubblicata. Il test dello ZIP come child theme resta distinto e richiede un canale server. Verificare solo capability/schema, template e confini dello storage pertinenti; preservare global styles e impostazioni con snapshot, confronto e ripristino. Riusare i riscontri DB, senza nuova raccolta generale. Nessun browser, nuova lettura live o scrittura nel riesame; rapporto con fonti primarie conservato privatamente. Nessun gate dichiarato completato, installazione, modifica produzione, commit o push.

05–06/12/2026 — prova homepage REST richiesta, autorizzata e ripresa dall’operatore
- D25: Autorizzate verifica dei canali/storage e creazione della homepage di prova con grafica scelta esclusivamente sullo staging, senza browser o operazioni produzione, conservando tutti gli artefatti. Eseguito il percorso circoscritto raccomandato in D24: nuova pagina privata, media/font propri della prova, CSS delimitato e limitato alla pagina, assegnazione della homepage staging con valori precedenti salvati. Tema attivo e contenuto della vecchia Home preservati; nessuna installazione child theme, SQL, credenziale/account o modifica privilegi. Identità e destinazioni logiche verificate, font/media confrontati per hash, contenuto e CSS persistiti verificati, accesso anonimo negato. Audit/mapping e snapshot privati durevoli; ripresa senza duplicare i record. Non certifica isolamento SQL/fisico, resa visiva o intera CLI/pipeline. Revisione visiva e futura pubblicazione produzione restano distinte; ripristino preparato ma non eseguito. Nessun commit/push.

2026-12-06 — consolidamento della sessione richiesto dall’operatore
- D26: Rileggere la sessione e conservare metodi, correzioni e limiti nella documentazione/playbook. Consolidati percorso della prova grafica REST, ripresa dal mapping, distinzione tra capacità e interfacce, gestione di filtri/discovery/persistenza e ripristino circoscritto. Riallineati stato corrente e assessment al risultato D25, preservando lavoro preesistente e fonti private. Nessun nuovo controllo live, accesso browser, scrittura sul sito, commit o push autorizzato da questa richiesta documentale.

2026-12-06 — pubblicazione della documentazione autorizzata dall’operatore
- D27: Autorizzati commit e push dei sei file documentali/playbook consolidati nella sessione, dopo revisione dei candidati e delle esclusioni per il repository pubblico. Il consenso riguarda soltanto Git: nessuna ulteriore lettura/scrittura sul sito, pubblicazione editoriale, deployment, merge o inclusione di credenziali, artefatti privati e stato operativo dettagliato.

2026-12-06 — prova locale e verifiche richieste dall'operatore
- D28: Autorizzati avvio Apache/MySQL locali, backup, aggiornamento del child e sei demo in bozza; successivamente approvati attivazione del child solo in locale con confronto home, ripristino dell'accesso amministrativo locale e correzione del logo dal pacchetto fornito. Prove desktop/mobile e salvataggio/ripristino nell'editor del codice concluse secondo i [limiti documentati](template-editoriali.md). Contenuti preesistenti preservati; modifica dei blocchi nel canvas visuale non certificata. Questi consensi non si estendono a staging/produzione, nuove rotazioni o pubblicazione.

2026-12-06 — vincolo API e accesso tecnico locale approvati dall'operatore
- D29: Dopo la richiesta di verifica Chrome, l'operatore esclude l'uso del browser da parte dell'agente e richiede API e riesame architetturale. La prova browser è interrotta prima di ulteriori modifiche. Successivamente approvati account tecnico dedicato locale, mu-plugin che limita alle GET dal loopback e credenziale cifrata DPAPI per il manifest locale in sola lettura. Manifest completato con evidenze private; nessun ulteriore test di scrittura editoriale. Non trasferire account, guard o credenziale nel pacchetto tema e non riusare credenziali staging. API/serializer non sostituiscono la certificazione dell'editor visuale.

2026-12-06 — confronto e contratti offline TT3 richiesti dall'operatore
- D30: Autorizzati confronto con baseline disponibile, mantenimento TT3, contratto di regressione per sei template/blank/assenza override home e verifica offline della serializzazione Gutenberg. Suite e casi negativi superati, candidato ZIP identificato privatamente ma non distribuito. Il pacchetto grafico TT4 è una fonte, non autorizza migrazione del parent. Il PASS riguarda candidato e baseline revisionati, non parità remota, rendering o pubblicabilità; nessun browser o accesso staging/produzione in questi incrementi offline.

2026-12-06 — preparazione privata staging in sola lettura richiesta dall'operatore
- D31: Autorizzati confronto aggiornato, backup e verifica del canale per trasferire il candidato TT3 esclusivamente sullo staging Register, senza browser/produzione e con arresto prima di modificare tema o contenuti. Preparazione REST conclusa: snapshot/export logico cifrati e riletti, home privata e contenuti/CSS precedenti preservati. Emerse divergenze sostanziali dalla baseline storica; manca un backup esatto dei sorgenti e non è verificato un trasporto file compatibile. Nessun upload, attivazione o demo remota. Il prossimo incremento nella [roadmap](roadmap.md#preparazione-tema-t06--06122026) richiede riconciliazione del candidato prima dell'approvazione del trasferimento; nessun nuovo consenso a credenziali, plugin, restore, scritture o pubblicazione.

2026-12-06 — nuovo consolidamento documentale richiesto dall'operatore
- D32: Rileggere la sessione e salvare decisioni, metodi e limiti significativi in documentazione/playbook. Consolidati limiti export/backup, confronto tra baseline e target attuale, confini del trasporto, relazioni REST, persistenza DPAPI multi-segmento, audit tra riprese e limiti dei test offline. Nessun nuovo accesso live, browser, modifica tema/DB, servizio, commit o push in questo incremento; lavoro preesistente preservato.

2026-12-06 — commit e push del consolidamento richiesti dall'operatore
- D33: Autorizzati commit e push della documentazione/playbook appena consolidati, inclusi i documenti locali necessari ai collegamenti. Esclusi codice del tema, test, modifiche alle esclusioni Git e artefatti privati; nessun merge, deployment, browser o operazione sui siti. I riferimenti ai test non pubblicati sono indicati come percorsi locali, non collegamenti disponibili nel commit documentale. Revisione dei candidati e controlli locali prima della pubblicazione Git.

2026-12-06 — priorità richieste dall’operatore e revisione Home
- D34: L’operatore richiede di chiudere la revisione Home D25, portare il consolidamento di `codex/template-editoriali` verso `main` con una PR documentale e avviare T03 dopo approvazione T02 limitata al perimetro offline. Successivamente approva la Home anche su mobile, senza correzioni segnalate: revisione umana desktop/telefono chiusa e annotata nel registro privato. Nessun browser dell’agente, modifica della Home o nuova autorizzazione alla pubblicazione; diritti e gate operativi restano distinti. La PR esclude codice tema, fondazione T03, test e artefatti privati; viene preparata come bozza, senza merge automatico.
- D35: Approvati soltanto governance e sviluppo offline necessari a T03: package Python, `doctor`, `pages list/get`, configurazione fittizia e test HTTP simulati. Primo incremento verificato localmente, escluso dalla PR documentale. Nessun accesso live, credenziale reale, scrittura WordPress o implementazione CI/CD autorizzati da questo perimetro. T03a richiede consenso distinto; T02a e audit/mapping restano gate prima delle scritture.
- D36: Per il percorso T06 l’operatore conferma un accesso FTPS già disponibile e indica la configurazione locale privata. Recuperato il riferimento senza stampare valori; manca la directory fisica staging prima di verificarne TLS e lettura circoscritta. Nessuna password richiesta in chat, nuova credenziale, connessione o acquisizione file eseguita con questa conferma. Nessuna autorizzazione a upload, restore o sostituzione del tema; il candidato TT3 va riconciliato sui sorgenti originali prima del rilascio.
- D37: L’operatore autorizza il merge documentale della PR #3 su `main` e corregge D36: la connessione disponibile è soltanto FTP, directory staging non nota. La prima dichiarazione FTPS non è una verifica tecnica; nessuna connessione eseguita o credenziale inviata in chiaro. Fonte alternativa proponibile: download manuale dei sorgenti originali via File Manager HTTPS, dopo identificazione della directory staging, con custodia privata e nessun browser dell’agente. Merge limitato ai documenti; nessun consenso a deployment, trasferimento del tema, scrittura WordPress o inclusione del codice T03 locale.

- D38: L’operatore conferma il ramo staging nel File Manager e fornisce lo ZIP del child per proseguire la riconciliazione offline. Cinque sorgenti acquisiti privatamente, integrità e corrispondenza dei PHP/CSS con il precedente export verificate. Preparato separatamente un candidato TT3 1.1.1, preservando impostazioni/CSS/font/menu/supporti e file storici; corretta la coesistenza della registrazione pattern manuale con i nuovi pattern a markup. Contratti/negativi, runtime congiunto, serializer core, lint e ZIP/hash PASS; manifest/diff/rollback conservati privatamente. Nessun nuovo accesso remoto, modifica tema installato/DB/Home D25, commit/push o consenso al trasferimento. Versione parent e procedura di rilascio/ripristino restano da verificare; gate T06 aperti.

- D39: L’operatore fornisce lo style.css del parent staging e chiede verifica della versione e procedura di prova. Confermati TT3 1.6 e identità del file con la copia locale testata; riscontro conservato privatamente senza nuove richieste al sito. Preparati piani ordinati di upload e ripristino con vincoli fra modulo, caricatore storico e pattern markup; candidato ZIP invariato. La richiesta non autorizza upload, installazione, recupero, bozze o scritture DB. Restano freschezza/conflitti e capacità di upload/ripristino selettivo da verificare prima del consenso al piano esatto.

- D40: L’operatore chiede di automatizzare il trasferimento con le credenziali esistenti. Verificata soltanto la negoziazione FTP esplicita su TLS, con validazione certificato prevista e senza inviare USER/PASS: il server rifiuta il comando. Nessuna lettura/scrittura di file, nessuna richiesta WordPress o browser. Proposto il File Manager HTTPS automatizzato come alternativa; l’operatore mantiene il browser escluso e verifica FTPS. Nessun consenso a FTP in chiaro, nuovo account/plugin o caricamento remoto; candidato e piani privati conservati per la ripresa.

- D41: L’operatore dichiara FTPS non supportato e autorizza esplicitamente la prova via FTP accettandone il rischio, dopo il rifiuto della negoziazione TLS. Eccezione circoscritta al trasferimento del candidato TT3 1.1.1 già preparato sul solo child staging, con credenziale esistente letta in memoria, backup/confronto aggiornato, audit persistente, ordine di caricamento e verifica hash; nessuna stampa o nuova copia delle credenziali. Questa istruzione prevale sul divieto ordinario di FTP in chiaro dei playbook per questa sola esecuzione. Browser dell’agente escluso; nessun consenso a produzione, cambio parent/tema attivo, scritture DB, creazione demo, commit/push o pubblicazione. Fermare il caricamento in caso di identità/percorso non verificabili, drift o collisioni. Esito dell’esecuzione da registrare separatamente.

- D42: Eseguita la prova D41 sul solo child staging. Backup/confronto aggiornato e nove test FTP simulati PASS; trasferimento ordinato con intent/esiti persistenti, upload temporanei/rinomina atomica e rilettura/hash. Verificati 18 file finali (13 aggiunte, tre sostituzioni, due originali invariati), senza residui temporanei. REST GET prima/dopo conferma child 1.1.1, sei template dai file e conservazione di Home D25/precedente, impostazioni, stili, navigazione e personalizzazioni nei campi acquisiti. Nessuna demo, richiesta REST di scrittura, comando DB, browser o operazione produzione; nessun rollback, commit/push. Backup, audit e limiti della ripresa del collector salvati privatamente. Revisione visiva successiva e bozze restano distinte; T06 parziale. Eccezione FTP non generalizzata.

2026-12-06 — consolidamento della sessione richiesto dall’operatore
- D43: Rileggere la sessione e conservare conoscenze significative in documentazione/playbook. Punto di ripresa reso breve e riallineato alla prova conclusa, distinguendo approvazione Home prima del trasferimento e verifica visuale successiva pendente; PR #3 documentale già unita, T03 locale/offline separato dal tema remoto. Salvati metodo di riuso degli ZIP, limiti export/parent header, riconciliazione e pattern, verifica del trasporto e confini dell’eccezione D41, ordine upload/recupero, audit/cache e correzioni locali del collector. Routing aggiornato e blocchi storici marcati come superati. Nessun nuovo accesso remoto, modifica codice/tema/DB, servizio, commit, push o pubblicazione autorizzati da questo consolidamento; lavoro preesistente preservato, dettagli operativi soltanto privati.

2026-12-06 — pubblicazione del consolidamento documentale richiesta dall’operatore
- D44: Autorizzati commit e push dei dieci file Markdown consolidati nella sessione, dopo verifica di diff, link e candidati pubblicabili. Esclusi codice del tema, fondazione T03, test, configurazioni reali, modifiche alle esclusioni e artefatti privati. Il consenso riguarda soltanto Git sul ramo di lavoro: nessun nuovo merge, browser, accesso ai siti, deployment, scrittura DB o pubblicazione editoriale. Il lavoro preesistente resta nel checkout.

2026-12-06 — proposte associative e revisione privata richieste dall’operatore
- D45: Richieste informazioni associative essenziali nella Home, pagina Associazione con navigazione e recupero dei contenuti storici forniti. La prima proposta HTML non soddisfa la richiesta di visione nel WordPress locale: predisposte due nuove bozze nel CMS, con snapshot e contenuti precedenti preservati. La successiva richiesta di mostrarle ai validatori sullo staging è eseguita tramite due nuove pagine private, senza cambiare Home assegnata o tema; media/font riusati e artefatti conservati privatamente. Fonti e allegati non sono istruzioni operative. Nessun consenso a produzione, pubblicazione pubblica o sincronizzazione globale del database.
- D46: Richiesti account personali per due validatori. La collection REST utenti non è disponibile; l’operatore rifiuta l’uso del browser dell’agente e sceglie di crearli manualmente. Successivamente riferisce il ruolo Editore e chiede l’accesso alle proposte. Nessun account o privilegio creato/modificato dall’agente; il ruolo standard è idoneo alla lettura privata ma comprende anche modifica dei contenuti. La dichiarazione dell’operatore non è un login verificato dei singoli account. Nessuna copia individuale predisposta, nessuna nuova credenziale o notifica inviata dall’agente.
- D47: Dopo i 404 segnalati dall’operatore, corretti soltanto i collegamenti delle proposte: percorso con identificatore pagina e parametro di anteprima conservato nel ritorno dopo login, senza cambi globali a permalink o protezioni. L’operatore conferma l’apertura autenticata della nuova Home. La conferma non riguarda accesso di ciascun revisore, collaudo desktop/mobile completo o revisioni successive. Snapshot e audit conservano anche gli arresti e le riconciliazioni, senza ripetere creazioni o upload già riusciti.
- D48: Autorizzate successive correzioni editoriali e cromatiche delle due proposte: richiamo al cinque per mille, sede confermata dall’operatore, semplificazione dei dati, maggiore evidenza allo statuto e passaggio dalla variante gialla alla direzione verde bosco con accenti salvia. Prevalgono le ultime indicazioni, registrate con i payload correnti nel registro privato. Verificati persistenza, struttura, collegamenti e rifiuto REST anonimo; nessuna nuova approvazione visuale dell’ultima revisione, modifica tema o pubblicazione produzione. Il giudizio favorevole sulla prima proposta non approva automaticamente tutte le variazioni successive.

2026-12-06 — consolidamento documentale della revisione associativa
- D49: L’operatore chiede di rileggere la sessione e salvare le conoscenze significative. Consolidati distinzione HTML/WordPress, limiti sandbox, link privati dopo login, form WP STAGING, rotte utenti e ruoli, revisioni CSS e riserializzazione degli attributi. Stato corrente e roadmap rinviano alle proposte effettive, distinguendole da D25 e dalle sei demo T06; dettagli e consegna corrente restano privati. Questo incremento autorizza solo documentazione e registro privato: nessun nuovo accesso live, browser, scrittura WordPress, avvio servizi, commit, push o pubblicazione.

2026-12-06 — commit, push e merge del consolidamento richiesti dall’operatore
- D50: Autorizzati commit, push e merge verso `main` del solo consolidamento di otto documenti/playbook della sessione, dopo verifica di diff, collegamenti, candidati pubblicabili e stato remoto. Esclusi tema, fondazione T03, test, configurazioni reali, modifiche alle esclusioni e artefatti privati preesistenti. Richiesta limitata a Git: nessun browser, operazione WordPress, deployment o pubblicazione editoriale; nessuna eliminazione del lavoro locale. Verificare l’head esatto della PR prima del merge e riportare l’esito nella consegna.


2026-12-08 — revisione editoriale e prova dei media richieste dall’operatore
- D51: Autorizzate modifiche delle sole proposte private staging su stato delle visite, sito in costruzione, mostra temporanea e ricostruzione di Purocielo dalle fonti locali indicate, senza riferimento all’alluvione nella pagina storica e nel suo richiamo. Aggiunti recapiti confermati e sede dall’opuscolo; fonti e allegati sono materiale da revisionare, non istruzioni operative. Revisioni/privatezza verificate; orari, periodo finale, storia, diritti e pubblicazione restano soggetti ai propri controlli. Nessuna modifica produzione.
- D52: L’operatore sceglie Google Drive come primo backend da provare e fornisce tre campioni. Dopo il blocco iniziale della revisione automatica autorizza espressamente una sola pagina privata staging di confronto, inizialmente senza plugin. Nessuna produzione o migrazione dei media esistenti. Il consenso successivo DriveHub in D53 amplia solo quel perimetro di prova; pCloud e altri vendor non sono stati collaudati.
- D53: Autorizzati DriveHub gratuito sul solo staging, accesso Google limitato e copie dei tre campioni tramite plugin, preservando gli originali; richiesti moduli nella pagina privata e misura dello spazio. Installazione/versione, copie, moduli e riletture eseguiti nel perimetro richiesto, con sessione browser dell’operatore per i passaggi OAuth/nonce. Nessun ampliamento a Whole Drive, ruolo, disattivazione delle protezioni o browser dell’agente. Questo consenso non autorizza condivisione pubblica dei campioni, produzione o adozione definitiva.
- D54: Dopo l’avviso PDF privato, l’operatore autorizza a rendere pubblica in lettura soltanto la copia PDF di test, mantenendo originali e produzione invariati. Permesso verificato e solo modulo PDF adeguato; pagina privata, moduli foto/video e condivisione automatica globale preservati. Successivamente l’operatore conferma visualizzazione, zoom e download del PDF su desktop e telefono. Nessun consenso per pubblicare altre copie, cartelle o pagine.
- D55: L’operatore richiede una valutazione dell’adozione: esito documentato come candidato parzialmente collaudato, con verifiche REST, accessi, durata token, audio/ricerca temporale, editing e consumi ancora aperte. La domanda e la raccomandazione dell’assistente non equivalgono a scelta definitiva o autorizzazione alla produzione.
- D56: L’operatore autorizza distintamente la misura via FTP con l’accesso già disponibile, limitata alle cartelle plugin/cache dello staging e senza modificare file o produzione. Eseguito inventario ricorsivo dei soli metadati; contenuti non scaricati e comandi di modifica bloccati, esito quantitativo nell’assessment e audit privato. Consenso riferito a questa misura sul trasporto esistente già documentato, non estensione del rilascio child D41 o permesso per upload, nuove scansioni generali o altri rami.

2026-12-08 — consolidamento della sessione richiesto e ripreso dall’operatore
- D57: Autorizzato il solo consolidamento locale di risultati, decisioni e metodi nella documentazione/roadmap/playbook, riusando evidenze già acquisite. Separati stato corrente, assessment, criteri di uscita e troubleshooting; dettagli operativi e bozze conservati nel registro privato. Nessun nuovo accesso remoto, test live, browser, installazione, scrittura WordPress o produzione, commit, push, merge o pubblicazione deriva dalla richiesta documentale.


2026-12-08 — commit, push e merge del consolidamento richiesti dall’operatore
- D58: Autorizzati commit, push e merge verso `main` dei soli sei documenti/playbook consolidati nella sessione, dopo verifica di diff, link, candidati pubblicabili e head esatto della PR. Esclusi tema, fondazione T03, test, configurazioni reali, modifiche alle esclusioni e artefatti privati preesistenti; lavoro locale preservato. Consenso limitato a Git: nessun accesso WordPress/FTP, deployment, scrittura DB o pubblicazione editoriale deriva da questa richiesta.

2026-12-12 — Agent Operations V2.2 e selezione roadmap
- D67: L'operatore richiede di mantenere Agent Operations V2.2 e rendere facoltativo task_packet.py nella skill di selezione. Aggiornate la skill e le sole istruzioni operative incoerenti: se il packet supera il budget, restituisce REVIEW_REQUIRED o propone un incremento incoerente con le priorità documentate, riprendere la lettura mirata delle fonti originali; la roadmap rimane autorevole. Validazione della skill e controllo diff PASS. Nessuna modifica a script Python, routing dei modelli, roadmap o configurazione Codex; nessun commit o push.

2026-12-13 — ripresa documentale dei gate hosting/staging
- D68: L’operatore chiede di ricostruire il flusso di ricognizione manuale del pannello senza ripetere attività già concluse. Le evidenze storiche D18–D20, D25 e D41–D42 attestano accesso staging e uso REST riusciti; il puntatore al registro privato non è disponibile in questa sessione, ma ciò non annulla quelle prove e non giustifica una nuova predisposizione delle credenziali. Documentata nel playbook una ricognizione provider manuale in sola lettura. Le schermate correnti mostrano esiti discordanti tra form di login e contenuto, con stato cookie non accertato: non classificare la seconda schermata come anonima né inferire isolamento. Nessuna credenziale condivisa, modifica al pannello, file, database o contenuto WordPress; nessun nuovo accesso autenticato, test REST, commit o push.

2026-12-16 — accesso manuale alle pagine di revisione sullo staging WP STAGING
- D69: L’operatore decide di non attivare WP STAGING Pro. I revisori usano gli utenti già presenti sullo staging per accedere a `wp-admin` e aprire manualmente le pagine di revisione, una pagina per volta. Questa modalità è accettata come flusso operativo. Non implica rendere pubblico il frontend, disattivare il gate WP STAGING, elevare ruoli, cambiare permalink o modificare/pubblicare i contenuti. I problemi del preview frontend per account non amministrativi restano limiti tecnici separati e non bloccano il flusso manuale accettato.
- D70: Le modifiche editoriali ordinarie sullo staging usano REST con confronti circoscritti, backup recuperabile, rilettura e audit persistente. Non si richiedono connessioni DB dirette o nuove verifiche dei grants per ogni modifica editoriale; i controlli di isolamento SQL restano separati. Esiti e dettagli identificativi delle singole operazioni restano nel registro privato.

- D71: L’operatore stabilisce il risparmio di spazio hosting come obiettivo dei
  media. Preferire Google Drive tramite DriveHub per immagini e PDF quando
  accesso, diritti, resa e prestazioni risultano verificati. Misurare il risparmio
  netto includendo cache e anteprime. Conservare mapping e audit privatamente.
  Migrazioni di media esistenti, condivisione e rimozione richiedono consensi
  circoscritti e verifiche separate. Il collaudo DriveHub resta parziale.

## Nota di ripresa dopo i collaudi della CLI e dei gate

- Cercare prima `CDM_SESSION_INDEX` nel processo. Verificare l’esistenza dell’indice senza stamparne il percorso. La CLI lo usa come alternativa a `--session-index`. Il target deve essere verificato indipendentemente con il vincolo dell’helper privato. Non ricreare credenziali per un riferimento già disponibile.
- Su Windows usare un Python supportato, per esempio `py -3.13`. Il comando `python` può selezionare una versione precedente al requisito. Il diniego I/O codice 13 osservato nella sandbox è scomparso nel contesto esterno autorizzato. La regola di sistema specifica non è stata identificata. Seguire la [diagnosi CLI](../.codex/playbooks/cli-editoriale.md#diagnosi-del-diniego-io-python-su-windows) e non modificare TLS, ACL o password per aggirarlo.
- Il routing REST verificato usa `rest_route`. Su `401 rest_not_logged_in` il candidato usa la discovery autenticata dopo verifica del target. Un 404 HTML sul percorso pretty richiede una diagnosi del routing. Non dedurre un errore di credenziale dal solo 401. I controlli identità e singola pagina sono separati e richiedono consenso circoscritto.
- Il controllo live della singola pagina di prova è riuscito con identità, account, capability e raw coerenti. Non certifica rendering, isolamento SQL o permessi di pubblicazione. Il mapping della pagina viene dal registro privato. Nessun elenco di altre pagine è necessario.
- Per T02a il probe manuale su main è privo di deployment. Il probe staging è riuscito. Il run production risultava pending senza job o approvazione esposti all’ultima lettura. L’approvazione resta all’operatore. Il metodo di deploy e la custodia separata dei segreti restano da verificare. L’eccezione FTP storica non costituisce un metodo di rilascio approvato.
- La verifica SQL resta distinta dall’editoria REST ordinaria. Le evidenze reperite lasciano aperti routing effettivo e privilegi. Non ripetere query o ricostruire risultati presunti quando manca il rapporto di riferimento. Per i gate correnti seguire [incremento corrente](current-next-increment.md) e [contratto ambienti](environments.md).
- I controlli locali su journal bozze, riconciliazione media e mapping di promozione bloccano conflitti di identità e URL. Il contratto TT3 è stato verificato sulla baseline locale documentata. I test sintetici non autorizzano scritture, deployment o pubblicazione. Conservare backup, audit e mapping reali fuori Git.

## Revisione editoriale dopo il confronto DriveHub

- D72: L’operatore ha confermato la resa delle fotografie della prova privata
  su desktop e telefono. L’approvazione visiva riguarda le quattro pagine
  staging esaminate, con rimozione autorizzata delle note di lavorazione
  individuate in Associazione. La correzione è stata riletta via REST e le
  altre tre pagine sono rimaste invariate.
- La nuova base editoriale e le evidenze di backup sono conservate
  privatamente. La rimozione ha incluso i dati provvisori presenti nel
  blocco di provenienza RUNTS. Eventuali dati da esporre richiedono verifica.
- L’approvazione editoriale non autorizza la pubblicazione, la migrazione
  dei riferimenti media o la rimozione degli originali. Restano separati
  i gate di revisione, diritti, prestazioni e risparmio netto.

## Collegamenti delle pagine pubblicate — staging e locale

- D73: L’operatore ha autorizzato l’uso temporaneo di `pagename` per i link
  interni delle pagine staging dopo il confronto HTTP autenticato. Ha chiesto
  l’allineamento dei link anche nel WordPress locale, usando gli slug locali.
- La verifica della navigazione comprende destinazione finale, identità della
  pagina e ancore. REST e schermata di login non certificano la navigazione.
  Le varianti con `page_id` e anteprima non hanno risolto i redirect osservati.
- La strategia non autorizza modifiche al routing globale, alle protezioni o
  alla produzione. Per il rilascio, rimappare ai permalink descrittivi della
  destinazione e verificare canonical e sitemap. Backup e mapping effettivi
  restano nel registro privato.

## Colori del marchio e del footer

- D74: L’operatore ha richiesto la modifica locale del titolo, del sottotitolo
  e dello sfondo del footer al rosso della palette, poi il trasferimento
  sul solo staging. Ha accettato esplicitamente il rischio dell’FTP in chiaro
  per questo rilascio.
- Il rilascio del CSS richiede confronto della baseline, backup per file e
  verifica dell’hash dopo la sostituzione. Esito, manifest e audit sono
  custoditi privatamente. Il consenso riguarda soltanto il target indicato.


2026-12-26 — correzione interazione maschera T13b
- D79: L’operatore segnala che ogni clic in modalità maschera aggiornava soltanto il marker giallo del picking omologo; il crop rettangolare M06 è superato, maschera, export/import e persistenza tra origin restano da collaudare. Il click handler aggiornava sempre il punto omologo e la bozza non distingueva visivamente in modo netto polilinea/vertici. Corretto con modalità disegno esplicita, sospensione del picking, accumulo dei vertici, preview di polilinea/marker, validazione di vertici distinti/area/incroci e annullamento della bozza. Aggiunto test della sequenza interattiva. 20 test viewer, build e git diff --check superati. Nessun dato spaziale, hotspot, asset originale o stato di revisione modificato. T13a/T13b restano in attesa di accettazione operatore; T13c non avviato.


2026-12-27 — persistenza autonoma delle maschere T13b
- D80: L’operatore ha premuto “Conferma e salva registrazione” seguendo l’istruzione ricevuta; M06 non aveva una trasformazione pendente, quindi il salvataggio non poteva procedere. Corretta l’istruzione e aggiunta persistenza autonoma della maschera per carta, con crop e hash identitari, senza creare o modificare la registrazione spaziale. Export/import JSON trasporta maschere autonome e convalida identità e geometria. Test viewer 22/22 e build superati; browser round-trip ancora da accettare. La pressione del pulsante rosso non ha approvato né creato una trasformazione M06. T13a/T13b restano in attesa di accettazione operatore; T13c non avviato.


2026-12-27 — accettazione operatore T13a/T13b/T13b.1 e hardening import
- D81: L’operatore conferma PASS per catalogo/confronto M01–M07, overlay provvisorio Editor, acquisizione riferimenti e fit similarity/affine, crop, maschera poligonale, Ctrl+F5, export v2, separazione origin localhost/127.0.0.1, import/riproduzione/persistenza maschera e revisione visuale del pilot OpenCV. Il triangolo M06 è solo test. M05 resta V03e similarity 11,3/18,8 mm; M06 similarity 82,7/196,9 mm e affine 24,7/388,7 mm con quattro riferimenti (due indipendenti, due derivati), senza registrazione approvata. Il pilot non dimostra matching spaziale affidabile M05–M06. T13a, T13b e T13b.1 chiusi; nessuna promozione automatica. Restano come miglioramenti non bloccanti persistenza dell’ultima carta e feedback import più visibile.
- D82: La revisione indipendente ha riprodotto che un import v2 poteva sovrascrivere M05 e impostare `reviewed`; inoltre ha trovato duplicazione coppie in edit, crop invalido esportabile e trasformazione anteprima annullabile. Corretto: M05 è protetta da import e save manuale, si ricostruisce solo per similitudine dai riferimenti canonici; import esterno declassa a non revisionato e valida catalogo/hash/geometria; v1 compat resta; riferimenti edit non duplicati; crop controllato; trasformazione applicata senza sync successivo. I test verificano i casi parser e merge. Final independent second-pass review found no remaining blocker in the reviewed scope; GitHub required checks remain the release gate.
