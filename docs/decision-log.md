# Decision log
2026-12-26 — ripristino funzionale del viewer V08f
- D75: Development e preview leggono modello, Basis, materiali e catalogo di calibrazione da artefatti locali già disponibili, senza copie nel checkout. I 12 record di riferimento risultano non revisionati e restano disponibili solo in Editor; Visitatore richiede revisione, approvazione e fonti. Entrambi i server hanno renderizzato modello e texture. D75 precede il collaudo operatore registrato in D76.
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
- D78: Il pilot assistito di preprocessing ha prodotto risultati diagnostici, senza modificare la calibrazione canonica e senza approvare nuove carte. Asset e dettagli di esecuzione restano fuori dal repository.

2026-12-05 — proposed decisions (pending PR review)
- D01: Retain WordPress as published-content authority; separate editorial production from deployment.
- D02: CLI first, MCP adapter optional later; prefer direct REST over browser automation.
- D03: Native Gutenberg-compatible rendering and reusable editorial templates, subject to active theme assessment.
- D04: Default dry-run and drafts; explicit approval for live writes and revision-bound publication; no automatic overwrite of published content in MVP.
- D05: Small testable increments; no secrets or real archival corpus in Git; mocked tests first.
- D06: Purocielo exhibition as pilot; historical sources and media rights reviewed by humans.
- D07: Museum digital twin and WebAR separate deferred track; integration only with reviewed Me.Mo.Ri.A exports.
- D08: Python 3.11+ proposed, verify actual runtime in T01; no framework or dependency choice frozen before assessment.

2026-12-05 — environment and release principles; implementation pending
- D09: A protected non-production environment is a mandatory MVP gate; local development is not a substitute.
- D10: Keep non-production and production environments isolated; do not transfer the shared database as a production release method.
- D11: Use remote CI for controlled integration and keep secrets unavailable to untrusted pull requests. Release remains a separate, explicitly authorized operation.
- D12: Promote only selected, reviewed changes through a revision-bound manifest. Draft creation and publication require separate approvals; published content is not overwritten automatically.
- D13: Enforce a separate technical approval and durable audit for REST writes before any production release.

2026-12-05 — revisione documentale richiesta dall’operatore dopo review architetturale; nessuna autorizzazione operativa
- D14: Verificare prima le fonti e le evidenze disponibili; coinvolgere il provider solo per aspetti non determinabili con gli strumenti esistenti.
- D15: Separare sviluppo offline e verifiche dei prerequisiti per operazioni remote. Il runtime è verificato in T03; T02a e la persistenza dei risultati restano gate prima delle scritture T04/T05. Nessun gate di produzione è rimosso.
- D16: T01 documenta evidenze e limiti dei gate, senza certificare target non verificati. La baseline del tema è richiesta prima di rilascio o rendering.

2026-12-05 — vincolo database condiviso richiesto esplicitamente dall’operatore; revisione del piano, nessuna autorizzazione di scrittura
- D17: Il piano assume un database condiviso con prefissi distinti. I prefissi non garantiscono isolamento di privilegi, guasti o ripristini. T01a/T01b e le verifiche di isolamento restano aperte; nessuna scrittura è autorizzata automaticamente.

2026-12-05 — verifica circoscritta
- D18: Completata una verifica in sola lettura con controllo d’identità. Il risultato non certifica isolamento o capacità di scrittura e non completa i gate correlati.

2026-12-05 — verifica del metodo richiesto
- D19: Completata la verifica d’identità con un metodo circoscritto. La decisione non autorizza ulteriori modifiche o scritture.

2026-12-05 — verifica editoriale in sola lettura
- D20: Completato un inventario editoriale in sola lettura. Il risultato ha limiti documentati e non autorizza scritture o implementazioni live.

2026-12-05 — analisi editoriale e proposta richieste dall’operatore
- D21: Completate l’analisi in sola lettura e la preparazione di una proposta revisionabile. Nessuna bozza o pubblicazione è stata autorizzata.

2026-12-05 — preparazione e verifica offline del candidato grafico
- D22: Preparato offline un candidato grafico e verificati i prerequisiti pertinenti. Nessuna attivazione o pubblicazione è stata eseguita; i gate di isolamento e rilascio restano aperti.

2026-12-05 — verifica dei prerequisiti di rilascio
- D23: Eseguite verifiche circoscritte senza scritture. Isolamento e rilascio restano non conclusi; non sono state modificate configurazioni o privilegi.

2026-12-05 — riesame dell’architetto richiesto dall’operatore, browser escluso
- D24: Il riesame architetturale ha distinto le capacità REST dalle alternative di rilascio e raccomandato una prova circoscritta, con baseline e ripristino verificabili. Nessun gate è stato dichiarato completato.

05–06/12/2026 — prova grafica circoscritta richiesta e autorizzata
- D25: Completata una prova grafica circoscritta con verifica di persistenza. Non certifica isolamento, resa visiva o l’intera pipeline; revisione e pubblicazione restano distinte.

2026-12-06 — consolidamento della sessione richiesto dall’operatore
- D26: Consolidati nella documentazione i metodi, le correzioni e i limiti delle verifiche precedenti, riallineando stato e assessment al risultato D25 e preservando il lavoro preesistente. Nessuna nuova operazione sul sito o pubblicazione è derivata dal consolidamento.

2026-12-06 — pubblicazione della documentazione autorizzata dall’operatore
- D27: Autorizzata l’integrazione Git dei soli documenti revisionati e ritenuti pubblicabili. L’autorizzazione non comprende pubblicazione editoriale o deployment.

2026-12-06 — prova locale e verifiche richieste dall'operatore
- D28: Completate prove locali di rendering e ripristino, con confronto desktop/mobile e correzione grafica circoscritta. Il rendering dell’editor visuale non è stato certificato; i consensi non si estendono a produzione o pubblicazione.

2026-12-06 — verifica delle API e del flusso locale
- D29: Completata una verifica locale in sola lettura. Le interfacce automatiche non sostituiscono la certificazione dell’editor visuale; nessuna scrittura editoriale è stata eseguita.

2026-12-06 — confronto e contratti offline TT3 richiesti dall'operatore
- D30: Confronto con baseline, contratto di regressione e serializzazione Gutenberg offline superati. Il PASS non attesta parità remota, rendering o pubblicabilità. Nessun accesso live o distribuzione.

2026-12-06 — verifica in sola lettura richiesta dall’operatore
- D31: Preparazione conclusa con confronto delle revisioni. Le differenze dalla baseline e i prerequisiti non conclusi hanno lasciato il candidato non distribuibile; nessuna modifica è stata eseguita.

2026-12-06 — nuovo consolidamento documentale richiesto dall'operatore
- D32: Consolidati nella documentazione metodo e limiti delle verifiche, preservando il lavoro preesistente. Nessun nuovo accesso live, scrittura o pubblicazione.

2026-12-06 — commit e push del consolidamento richiesti dall'operatore
- D33: Autorizzata l’integrazione Git dei soli documenti revisionati dopo i controlli di diff e pubblicabilità. Nessun deployment o operazione sui siti.

2026-12-06 — priorità richieste dall’operatore e revisione Home
- D34: Chiusa la revisione visuale della proposta esaminata su desktop e telefono. Diritti, ulteriori revisioni e gate operativi restano distinti; nessuna pubblicazione è autorizzata.
- D35: Approvati governance e sviluppo offline T03 con test HTTP simulati. T03a richiede consenso distinto; T02a e i gate di audit/mapping restano separati.
- D36: Le evidenze tecniche sono circoscritte e non equivalgono a un’autorizzazione generale al rilascio. Restano necessari confronto, ripristinabilità e consenso specifico.
- D37: Chiarito che il consolidamento documentale non autorizzava modifiche o pubblicazione.

- D38: Riconciliato offline il candidato con test e confronti superati. Nessun trasferimento o modifica remota; le verifiche di versione e rilascio restano aperte.

- D39: Il confronto con la baseline locale è riuscito. Freschezza, conflitti e capacità di ripristino restano da verificare prima di un rilascio.

- D40: La verifica del trasporto non ha autorizzato trasferimenti. Nessun file è stato letto o scritto e nessun rilascio è stato eseguito.

- D41: Completato un rilascio circoscritto su ambiente di prova; la revisione visuale successiva è rimasta pendente. Nessuna estensione a produzione.

- D42: Verificati i limiti della prova e la necessità di una revisione visiva separata. Il risultato non autorizza ulteriori rilasci.

2026-12-06 — consolidamento della sessione richiesto dall’operatore
- D43: Le prove editoriali hanno mantenuto distinti revisione, diritti e pubblicazione. Le modifiche successive richiedono una nuova verifica del candidato.

2026-12-06 — pubblicazione del consolidamento documentale richiesta dall’operatore
- D44: Le verifiche di contenuto e collegamenti hanno avuto esito circoscritto; l’approvazione di una revisione non si estende alle revisioni successive.

2026-12-06 — proposte associative e revisione privata richieste dall’operatore
- D45: La revisione editoriale ha mantenuto separati i contenuti da approvare, i diritti e l’eventuale pubblicazione.
- D46: Le proposte restano soggette a verifica editoriale, fonti e diritti prima di qualunque pubblicazione.
- D47: È stata preparata una revisione editoriale circoscritta. La verifica di persistenza non costituisce approvazione visuale o pubblicazione.
- D48: Applicate le revisioni richieste alla proposta. La verifica tecnica è riuscita; l’ultima revisione non ha ricevuto una nuova approvazione visuale né autorizzazione alla pubblicazione.

2026-12-06 — consolidamento documentale della revisione associativa
- D49: Consolidati metodo e limiti editoriali nella documentazione. Nessun accesso live, scrittura o pubblicazione è derivata dal consolidamento.

2026-12-06 — commit, push e merge del consolidamento richiesti dall’operatore
- D50: Autorizzata l’integrazione Git dei soli documenti revisionati dopo i controlli di diff e pubblicabilità. Nessuna pubblicazione editoriale o deployment.


2026-12-08 — revisione editoriale e prova dei media richieste dall’operatore
- D51: Le modifiche sono rimaste circoscritte alle proposte editoriali di prova. Fonti, diritti e approvazione restano gate separati; nessuna modifica in produzione.
- D52: Scelto un backend per una prova circoscritta su campioni. La prova non include produzione o migrazione e non certifica altri fornitori.
- D53: Completata una prova limitata del backend con campioni autorizzati. Non autorizza condivisione generale, produzione o adozione definitiva.
- D54: È stata verificata una copia di prova in un perimetro circoscritto. L’esito non si estende ad altri materiali o destinazioni.
- D55: L’adozione del candidato resta parziale. Verifiche di prestazioni, funzioni e diritti non concluse impediscono l’adozione definitiva.
- D56: Completata una misurazione circoscritta senza modificare file. L’esito non autorizza upload, scansioni estese o altri rilasci.

2026-12-08 — consolidamento della sessione richiesto e ripreso dall’operatore
- D57: Consolidati risultati, decisioni e limiti usando evidenze già acquisite. Nessun nuovo accesso live, scrittura o pubblicazione è derivata dal consolidamento.


2026-12-08 — commit, push e merge del consolidamento richiesti dall’operatore
- D58: Autorizzata l’integrazione Git dei soli documenti revisionati dopo i controlli di diff e pubblicabilità; nessuna pubblicazione editoriale o deployment.

2026-12-12 — Agent Operations V2.2 e selezione roadmap
- D67: L'operatore richiede di mantenere Agent Operations V2.2 e rendere facoltativo task_packet.py nella skill di selezione. Aggiornate la skill e le sole istruzioni operative incoerenti: se il packet supera il budget, restituisce REVIEW_REQUIRED o propone un incremento incoerente con le priorità documentate, riprendere la lettura mirata delle fonti originali; la roadmap rimane autorevole. Validazione della skill e controllo diff PASS. Nessuna modifica a script Python, routing dei modelli, roadmap o configurazione Codex; nessun commit o push.

2026-12-13 — ripresa documentale dei gate
- D68: Documentato un metodo di ricognizione in sola lettura. Le evidenze disponibili non hanno verificato identità o isolamento; non sono state eseguite nuove modifiche.

2026-12-16 — revisione editoriale
- D69: Accettato un metodo di revisione circoscritto. La decisione non autorizza modifiche o pubblicazione.
- D70: Le modifiche editoriali ordinarie richiedono confronto circoscritto, ripristinabilità, rilettura e audit persistente. L’isolamento dei dati resta una verifica distinta.

- D71: La riduzione dello spazio è un obiettivo media. L’adozione dipende da accesso, diritti, resa e prestazioni verificati.

## Nota di ripresa dopo i collaudi della CLI e dei gate
Riutilizzare le verifiche di identità e lettura nel perimetro già autorizzato. Ogni ulteriore scrittura richiede una verifica e un consenso specifici. I test sintetici non attestano autorizzazioni live, deploy o pubblicazione.
## Revisione editoriale dopo il confronto media

- D72: Confermata la revisione visuale circoscritta dei contenuti esaminati e la correzione richiesta. L’approvazione non si estende ad altri contenuti o alla pubblicazione.

## Collegamenti delle pagine pubblicate

- D73: La strategia dei collegamenti resta circoscritta alle destinazioni verificate. Il rilascio richiede verifica dei permalink, canonical e navigazione finale.

## Colori del marchio e del footer

- D74: La modifica grafica è stata preparata per una prova circoscritta. Ogni rilascio richiede confronto della baseline, ripristinabilità e verifica finale.


2026-12-26 — correzione interazione maschera T13b
- D79: L’operatore segnala che ogni clic in modalità maschera aggiornava soltanto il marker giallo del picking omologo; il crop rettangolare M06 è superato, maschera, export/import e persistenza tra origin restano da collaudare. Il click handler aggiornava sempre il punto omologo e la bozza non distingueva visivamente in modo netto polilinea/vertici. Corretto con modalità disegno esplicita, sospensione del picking, accumulo dei vertici, preview di polilinea/marker, validazione di vertici distinti/area/incroci e annullamento della bozza. Aggiunto test della sequenza interattiva. 20 test viewer, build e git diff --check superati. Nessun dato spaziale, hotspot, asset originale o stato di revisione modificato. T13a/T13b restano in attesa di accettazione operatore; T13c non avviato.


2026-12-27 — persistenza autonoma delle maschere T13b
- D80: L’operatore ha premuto “Conferma e salva registrazione” seguendo l’istruzione ricevuta; M06 non aveva una trasformazione pendente, quindi il salvataggio non poteva procedere. Corretta l’istruzione e aggiunta persistenza autonoma della maschera per carta, con crop e hash identitari, senza creare o modificare la registrazione spaziale. Export/import JSON trasporta maschere autonome e convalida identità e geometria. Test viewer 22/22 e build superati; browser round-trip ancora da accettare. La pressione del pulsante rosso non ha approvato né creato una trasformazione M06. T13a/T13b restano in attesa di accettazione operatore; T13c non avviato.


2026-12-27 — accettazione operatore T13a/T13b/T13b.1 e hardening import
- D81: L’operatore ha accettato T13a, T13b e T13b.1, inclusi catalogo, overlay Editor, riferimenti, crop, maschere, export/import e persistenza. M05 V03e resta 11,3/18,8 mm; M06 non è approvata. Il pilot non dimostra matching spaziale affidabile. Nessuna promozione automatica.
- D82: La revisione indipendente ha riprodotto e corretto i casi di import che potevano alterare M05 o lo stato di revisione, oltre ai problemi di riferimenti duplicati, crop e anteprima. I test coprono parser e merge; la seconda revisione non ha trovato blocker nel perimetro esaminato.

2026-12-27 — riclassificazione dei gate T13c approvata dall’operatore
- D83: Il parere architetturale indipendente distingue i gate per integrazione dai gate di rilascio pubblico. I dati prestazionali misurati supportano l’integrazione funzionale; le misure avanzate non disponibili restano esplicitamente non verificate.
- D84: L’operatore approva la riclassificazione: GO per integrare T13c dopo i check repository; NO-GO per il rilascio pubblico fino alla certificazione prestazionale. La correzione dell’overlay zenitale 2D è accettata sulla base dei test e del confronto A/B; non è richiesto un nuovo collaudo operatore.
- D85: T13c è accettato funzionalmente sul modello reale con M05. Caricamento baseline/candidato 1,72/1,34 s; FPS 54,7/51,5 (94,1%); triangoli 2.000.151 e draw call 11 invariati; contatori texture stabili dopo 20 cicli. Viewer 32/32, build e `git diff --check` PASS. Nessuna nuova dipendenza o modifica persistente del setup; M05 V03e e i gate Editor/Visitor sono preservati, M06 resta non approvata.
- D86: T13f è introdotto come gate obbligatorio prima del rilascio pubblico, non come prerequisito per T13d, T13e o T15. Comprende p95, latenza di attivazione, attribuzione dei long task riproducibili, memoria GPU nei limiti degli strumenti, cicli e cambi rapidi di carta, dispositivo mobile fisico e configurazione di rilascio. T13d non è iniziato; T13e dipende da T13d; T15 dipende da provenienza e approvazione editoriale.

2026-12-29 — perimetro e risultato del collaudo locale T13f
- D87: Su indicazione esplicita dell’operatore, il test su dispositivo mobile fisico è fuori perimetro T13f; non gli viene attribuito un PASS. T13f è completato per il collaudo locale del bundle consolidato SHA-256 `183A756A8E94A51F7C8BFCCB972635BB7C1F591574C2C25181CE88518242A1C7`: misure desktop e Pixel 7 emulato, attivazioni, cambi M05/M06 e ritorno a M05 proiettata, senza perdita di contesto WebGL o errori JS. I byte di memoria GPU non sono osservabili; l’architetto accetta nel perimetro locale la stabilità delle risorse e del contesto osservabili, lasciando i byte non misurati. Non esistono soglie approvate per p95 o latenza: valori riportati senza PASS numerico. I task di pagina da 61/60/297/82 ms all’avvio e quello da 50 ms durante i cambi carta restano senza attribuzione. Ripetere il collaudo se il bundle per il rilascio differisce. Nessuna autorizzazione al rilascio pubblico.

2026-12-30 — revisione architetturale dei contenuti delle località e del confine Me.Mo.Ri.A
- D88: Tenere descrizioni, fonti ed eventi fuori dal codice di rendering. T13e.1 estrae le schede località in un catalogo JSON versionato, collegato con `poi_id` stabili al catalogo spaziale runtime e con `source_refs` al registro fonti. Descrizioni delle località, eventi timeline e stati spaziali restano distinti; il Visitatore mostra solo contenuti e fonti idonei secondo i rispettivi gate. Me.Mo.Ri.A richiede un contratto d’importazione separato, un campione revisionato, mapping esplicito, provenienza e attribuzione dell’approvazione, anteprima delle differenze e revisione umana. Nessun accesso diretto o writeback ai profili canonici; nessuna compatibilità dichiarata prima della verifica del contratto. La correzione Editor che ripiega sulle didascalie incorporate è transitoria.
- D89: T13b ha verificato la consultazione delle carte M01–M07 e overlay Editor provvisori; la proiezione sul modello reale e il confronto A/B di T13c sono stati verificati con M05. La resa grafica di altre carte non dimostra registrazione spaziale o correttezza storica. T13c.1 aggiunge la verifica esplicita del comportamento overlay delle carte immagine supportate M01–M06; la proiezione sul terreno è ammessa solo con una trasformazione esplicita supportata. M05 resta canonica, M06 non approvata e M07 in sola consultazione salvo derivata approvata. T13d dipende dalla verifica di selezione carta di T13c.1.

2027-01-02 — modalità di propagazione file
- D90: FTP non cifrato è il canale concordato per propagare file/codice del tema su staging e produzione. La modalità usata in D41/D42 è il protocollo generale scelto, non un’eccezione limitata allo staging. Il piano Register.it attuale non prevede SSH né SFTP. La scelta del protocollo non sostituisce per ogni rilascio l’identificazione del target, confronto e backup dei file, piano di ripristino, audit e autorizzazione circoscritta; non autorizza un trasferimento specifico. Contenuti editoriali e media seguono i propri flussi REST/DriveHub.
- D91: Non è richiesta né prevista una separazione delle credenziali FTP di deploy tra staging e produzione. La stessa credenziale di deploy può essere usata per entrambi gli ambienti. Restano distinti il target da selezionare e verificare per ogni operazione, l’autorizzazione specifica e l’approvazione GitHub production; le credenziali di approvazione GitHub restano separate da quelle dell’agente. Questa decisione non autorizza trasferimenti né modifica i gate di rilascio.
- D92: La propagazione FTP di file/codice del tema a staging e produzione deve essere automatizzata. Non sono previsti passaggi manuali FTP o File Manager per il trasferimento. L’automazione deve riusare i target, i percorsi e la credenziale FTP già registrati nella custodia privata dell’operatore; non richiede una nuova raccolta di host o credenziali. Progettazione e implementazione del workflow automatizzato, inclusi i controlli di rilascio, restano da completare. La decisione non autorizza un deployment specifico.
- D93: L’operatore approva il flusso di rilascio del tema proposto dall’architetto: test sul commit nell’installazione WordPress locale; PR e CI; dispatch esplicita per staging che seleziona run CI, commit e ZIP immutabile; verifica staging; approvazione dell’environment production; trasferimento automatico in produzione dello stesso ZIP e digest. Ogni target riceve backup pre-rilascio, verifica remota e riferimenti audit/recupero privati; il rollback viene collaudato su staging. Preferire un runner privato isolato per l’FTP, riservato a ref fidati e mai usato per codice di PR non fidate. L’artefatto resta disponibile fino alla decisione production. Questa decisione consolida il processo, non autorizza un rilascio live.
- D94: Criteri operativi indicati dall’architetto per implementare D93: lock/serializzazione per target; percorso remoto vincolato al riferimento privato; preflight della baseline e arresto su deriva/collisioni; acquisizione e rilettura del backup prima di scrivere; trasferimento dei soli file del manifest, limitato alle differenze e ordinato per dipendenza; upload con nomi temporanei, verifica hash e rinomina finale; nessuna eliminazione di file remoti fuori manifest. Un merge su `main` non avvia il deploy: la dispatch autorizza il rilascio identificato. Verificare esito e rollback su staging. Sono criteri per il workflow, non attestazioni di implementazione o permesso di rilascio.

