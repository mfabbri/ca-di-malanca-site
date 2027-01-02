# Sei template editoriali — integrazione offline

## Riesecuzione del prompt di integrazione — 06/12/2026

Riletto il prompt locale con manifest 1.1.0: l'integrazione richiesta è già presente nel candidato e le sei demo locali sono documentate nelle verifiche successive sotto riportate. Preservate tutte le modifiche preesistenti; nessuna nuova modifica al tema, copia nell'installazione o creazione di pagine/menu. Il riferimento alla roadmap storica nel prompt va risolto usando la sola [roadmap corrente](roadmap.md). La guida del pacchetto TT4 non sostituisce la procedura del candidato TT3 e il suo comando di pubblicazione demo non va importato.

Ripetuti con esito PASS: SHA-256 dello ZIP contro manifest; decodifica dei tre JSON di input e del `theme.json` candidato; corrispondenza dei sei nomi template; identità byte per byte di DM Sans, licenza e `inner.css`; palette condivisa; riferimenti locali CSS e pattern; lint degli otto PHP del tema/test; suite editoriale/parser e contratto TT3, inclusi 18 casi negativi; `git diff --check`. I contratti verificano fallback, collisioni simulate, link risolti nell'ambiente, registrazione ripetibile dei pattern e isolamento della home. Non attestano lo stato corrente del DB o l'idempotenza di un nuovo provisioning.

Ricerca locale circoscritta al checkout e agli ZIP direttamente presenti nella cartella XAMPP e in Download: archivio del vecchio sito non individuato; manifest privo di percorso legacy. Un archivio dal nome correlato non contiene voci riconducibili al sito o ZIP annidati; nessuna estrazione o importazione editoriale. I crediti del pacchetto dichiarano provenienze da PDF ma non dimostrano i diritti: mantenuti i segnaposto senza introdurre fatti, fotografie o ritratti non verificati.

In questa riesecuzione non ripetuti serializer JavaScript, test visuali desktop/mobile, confronto visuale home, richieste HTTP o letture/scritture DB. Nessun browser, servizio avviato o accesso remoto. Gli esiti visuali e REST sotto riportati restano evidenze precedenti. Rilascio e rollback seguono la sezione dedicata e il [playbook](../.codex/playbooks/wordpress-modifica-rilascio.md): il candidato non è trasferibile direttamente sul tema staging divergente. T06 resta parziale; il prossimo incremento resta quello sui sorgenti e sul trasporto definito nella roadmap, fuori dal perimetro di questo prompt che esclude interventi remoti.

## Prova locale successiva — verifica visiva conclusa con riserve

Su autorizzazione successiva dell'operatore sono stati eseguiti backup privati, aggiornamento del child e creazione delle sei demo come bozze. Attivazione locale del child autorizzata separatamente dopo aver rilevato una differenza fra il tema selezionato e quello disponibile. Seconda esecuzione senza nuove creazioni; verificati contenuti preesistenti, personalizzazioni salvate e impostazioni home invariati. Accesso anonimo alle bozze negato. Dettagli, ID, mapping, backup e rapporto operativo restano nello spazio privato fuori dal checkout/webroot.

Confronto della home locale osservato a 1440×1000 e 390×844: l'attivazione del tema cambia il rendering del parent. La home locale non riproduce la prova validata in staging, quindi questo confronto non ne certifica la conservazione visiva. I nuovi CSS editoriali restano esclusi dalla home. Nessuna operazione su staging o produzione.

Dopo l'accesso manuale dell'operatore, osservate tutte e sei le anteprime autenticate a entrambi i formati: titoli/testi leggibili, DM Sans caricato, impaginazione a una colonna su mobile, nessun overflow orizzontale rilevato. Apertura e chiusura del menu mobile con Escape verificate su tutte le demo, con ritorno del focus al pulsante; provati anche Tab e chiusura tramite pulsante sul componente condiviso. Link Home del footer provato con navigazione effettiva; fallback alla home delle voci verso bozze confermato. Feed Agenda vuoto correttamente reso. Stato finale: sei bozze, nessuna pubblicazione, nessun duplicato, contenuti preesistenti e impostazioni home invariati.

Il primo collaudo aveva rilevato il file del logo locale assente (HTTP 404). Su successiva autorizzazione specifica, dopo backup è stato importato nella sola Media Library locale il logo PNG del pacchetto fornito, verificandone l'hash e aggiornando i riferimenti locali. Ricontrollate tutte le sei bozze a entrambi i formati: logo caricato in header/footer con proporzioni preservate, testo alternativo e link alla home corretti; nessun overflow, menu mobile funzionante. Nessun file media aggiunto al Git pubblico, nessuna modifica dei contenuti delle pagine o operazione remota. Mapping, backup e rollback circoscritto restano privati.

Contenuti e fotografie restano segnaposto da revisionare. Non verificati feed valorizzato, galleria con media reali, altri browser o telefono fisico; nessun audit accessibilità completo. Il rapporto dettagliato resta privato. T06 e i gate di pubblicazione rimangono aperti.

## Verifica successiva di salvataggio Gutenberg

Su richiesta specifica, eseguito per tutte le sei demo un ciclo modifica–Salva bozza–ricaricamento nell'editor del codice nativo di Gutenberg; quindi ripristinato il contenuto originale tramite lo stesso editor, salvato e riaperto nuovamente. Confermati indipendentemente contenuti identici byte per byte, titoli/slug/template invariati e stato di bozza su tutte le sei. Le revisioni di test sono conservate. Nessuna modifica ad altre pagine, menu o impostazioni home; backup, snapshot e rapporto dettagliato restano privati.

Esito distinto per l'editor visuale: la barra carica, ma il canvas rimane vuoto nel browser integrato anche dopo ricaricamento. Nessun recupero forzato o reset eseguito. La persistenza delle modifiche in modalità codice è verificata; la modifica diretta dei blocchi nel canvas non è certificata e la causa del canvas vuoto non è stata identificata. La successiva prova Chrome è stata annullata dall'operatore al login, senza modifiche alle bozze. Vincolo aggiornato: nessun uso del browser sul PC da parte dell'agente; proseguire con API WordPress e verifiche offline. Il limite visuale rimane dichiarato: REST non certifica l'interazione nell'editor. Nessuna operazione su staging/produzione o autorizzazione alla pubblicazione.

Il seguito descrive il candidato offline e la procedura generale, conservando i limiti della prima verifica.

Incremento richiesto il 06/12/2026. Candidato locale, non installato né rilasciato. La [roadmap autorevole](roadmap.md) conserva i gate T06; questa preparazione del tema non completa T05/T06 e non implementa la CLI editoriale.

## Perimetro e scelte

Il pacchetto di riferimento 1.1.0 richiede Twenty Twenty-Four, il child theme del checkout Twenty Twenty-Three. Sono stati mantenuti parent, identità del child theme, enqueue preesistenti e `index.php`; versione child aggiornata a 1.1.0. Nessuna copia integrale del tema, nessun `front-page.html` o pattern homepage aggiunto. I nuovi CSS frontend si caricano soltanto su pagine interne assegnate ai sei template, escludendo esplicitamente la front page. `theme.json` registra soltanto i template, senza impostazioni globali di font/palette.

DM Sans e licenza OFL provengono dal pacchetto fornito; palette e componenti condivisi derivano dai suoi CSS, ridotti e circoscritti a `.cdm-inner`. I blocchi nativi Site Logo e Site Title riusano l'identità dell'installazione: nessun logo alternativo viene importato o configurato. La presenza del logo corretto va verificata in anteprima.

Non sono stati importati fotografie, screenshot, corpus o testi storici del pacchetto: i crediti allegati sono indicazioni di provenienza, non una verifica dei diritti. I pattern sono scheletri riutilizzabili con segnaposto espliciti. Nessun fatto, ritratto, recapito o link a fonti non verificato è stato inserito. La ricerca locale circoscritta non ha individuato lo ZIP del vecchio sito; il manifest non ne specifica un percorso. La verifica del materiale storico resta pendente, non completata.

## Pagine predisposte e navigazione

| Voce | Slug proposto | Template | Pattern in “Ca’ di Malanca – Editoriale” |
|---|---|---|---|
| Associazione | cdm-associazione | cdm-istituzionale | Modello contenuto – Associazione |
| Storia | cdm-purocielo | cdm-storico | Modello contenuto – Storia |
| Agenda | cdm-agenda | cdm-eventi | Modello contenuto – Agenda |
| Archivio | cdm-archivio | cdm-archivio | Modello contenuto – Archivio |
| Visita | cdm-visita | cdm-visita | Modello contenuto – Visita |
| Persone | cdm-persone | cdm-persona | Modello contenuto – Persone |

Sono predisposti sei template e sei pattern: nessuna pagina DB è stata creata. Manca deliberatamente il tool del pacchetto che pubblicava automaticamente le demo. Per una prova locale autorizzata, fare prima backup di DB e tema fuori dal webroot; censire pagine di ogni stato, incluse cestinate, slug gerarchici, template e menu. In caso di collisione fermarsi per quella pagina: non aggiornare una pagina preesistente, non accettare automaticamente suffissi `-2`. Preparare una nuova bozza, assegnare il template corrispondente e inserire il pattern una sola volta. Registrare privatamente ID e revisione delle sole pagine create. Una ripetizione deve riusare quel mapping e saltare le pagine già preparate. Non vi è un comando di provisioning DB da dichiarare idempotente.

Le sei pagine condividono header/footer del tema. La home mantiene la propria testata: l'integrazione del suo menu richiede confronto e revisione separati della home, senza sostituire la prova esistente. Nei link nativi marcati `cdm-destination-<slug>`, il permalink viene risolto al rendering nell'ambiente corrente; una destinazione è ammessa solo se pubblicata, senza password e assegnata al template atteso. In tutti gli altri casi il link va alla radice della home, senza supporre ancore esistenti. Le bozze restano raggiungibili dall'anteprima editoriale, non dal menu pubblico. Il footer include un ritorno alla home. Nessuna entità `wp_navigation` o impostazione di lettura viene scritta.

I link non marcati non vengono modificati. Per personalizzare stabilmente un link, rimuovere la classe `cdm-destination-*` prima di cambiarne l'URL; le classi marcate indicano esplicitamente la risoluzione automatica. Template/pattern personalizzati e salvati nel Site Editor possono precedere i file del tema: esportarli e confrontarli prima del rilascio, senza reset generalizzati. Un header salvato come blocchi può non ricevere future modifiche strutturali del pattern; i link marcati continuano a risolversi a runtime. Nessun filtro impone i file sopra le personalizzazioni dell'editor.

Il feed Agenda filtra la categoria `agenda` risolta nell'ambiente corrente; se assente non mostra tutti gli articoli. È ordinato per data di pubblicazione, non per data dell'evento. Il filtro PHP riguarda il rendering server: l'anteprima della query nell'editor richiede verifica separata. Il modello Archivio contiene una galleria nativa vuota da popolare con immagini autorizzate. Nessun URL immagine di ambiente è incorporato nei nuovi contenuti: gli editor dovranno usare la Media Library e rimappare media/URL in una futura promozione.

## Verifiche e limiti

Eseguiti offline: hash ZIP coerente con manifest, lint PHP, decodifica JSON, test dei contratti di navigazione e isolamento degli stili, categoria Agenda assente/presente, nomi dei pattern stabili su registrazione ripetuta, parsing dei sei template e dei pattern tramite parser core WordPress senza bootstrap/DB. Verificati riferimenti locali ad asset e pattern e bilanciamento dei commenti blocco. `git diff --check` e revisione dei candidati senza corpus o media storici.

Comandi dalla root checkout:

```powershell
& D:\xampp\php\php.exe tests/theme-editorial.php D:\xampp\htdocs\ca-di-malanca\wp-includes\class-wp-block-parser.php
Get-ChildItem wp-content/themes/ca-di-malanca-child,tests -Filter *.php -Recurse | ForEach-Object { & D:\xampp\php\php.exe -l $_.FullName }
git diff --check
```

Non eseguiti: bootstrap WordPress, scritture DB, rendering browser, validazione Gutenberg lato client, interazione overlay mobile/tastiera, test di URL remoti o confronto visivo della home. Apache/MySQL non risultavano avviati al controllo; nessun servizio è stato avviato. L'installazione locale è distinta dal checkout e non collegata automaticamente. La conservazione del codice della home non certifica l'equivalenza visiva sullo staging, che non è stato contattato.

## Rilascio e rollback da autorizzare

1. Rivedere il diff e il candidato completo del solo child theme; non distribuire `.local-inputs`, test, documenti o root checkout. Acquisire backup aggiornato dei file tema e delle eventuali personalizzazioni Site Editor; per creazione di demo anche backup DB e mapping privato. Verificare parent e compatibilità sul target, senza cambiare parent automaticamente.
2. Solo dopo autorizzazione, portare il candidato nell'ambiente locale di prova verificato o sullo staging protetto secondo i [contratti di deployment](deployment.md). Nessuna copia è stata eseguita da questo incremento. Non cambiare tema attivo, home o menu salvati implicitamente.
3. Prima/dopo, confrontare home a 1440 e 390 px, anche header, ricerca e contenuti. Controllare le sei anteprime agli stessi formati, logo, focus, menu overlay e chiusura con tastiera, link, galleria, feed vuoto e valorizzato, editing/salvataggio Gutenberg e precedenza delle personalizzazioni Site Editor. La revisione editoriale comprende fonti, crediti e informazioni pratiche. Registrare esiti e limiti privatamente.
4. Produzione solo con revisione staging e autorizzazione distinta sul candidato esatto. Promozione delle pagine a bozza e pubblicazione restano azioni separate. Mai trasferire l'intero DB.
5. Per rollback ripristinare dal backup soltanto i file tema coinvolti, rimuovendo i nuovi file elencati dal candidato quando necessario e autorizzato; non eliminare genericamente cartelle o personalizzazioni DB. Recuperare eventuali personalizzazioni solo dalla copia pertinente. Per demo create in seguito, intervenire esclusivamente sugli ID del mapping, dopo verifica di modifiche successive e consenso. Nessun ripristino dell'intero DB condiviso.

Prossimo passo: autorizzare e predisporre una prova in un ambiente funzionante, poi completare collaudo visivo e revisione delle fonti. I gate della pipeline e il consenso al rilascio restano aperti.

## Riesame architetturale e prossimo incremento API

Revisione indipendente in sola lettura conclusa: test offline/parser e confronto dei 17 file fra candidato e installazione locale coerenti; snapshot delle sei bozze con contenuti originali, stato/template preservati; hash del logo coerente con il pacchetto. Nessuna nuova scrittura WordPress o prova browser eseguita per il riesame.

Restano limiti sostanziali: parent del candidato diverso dal pacchetto di riferimento e parità col target di rilascio non dimostrata; validazione dei commenti blocco distinta dal serializer JavaScript e dall'editing visuale; filtro Agenda server distinto dalla query usata dall'editor. I backup non sono una validazione del rilascio. Il piano privato di rollback del logo è stato corretto per distinguere valore filtrato di `get_theme_mod()` e presenza effettiva della chiave nei theme mods originali; nessun rollback eseguito.

Unico incremento successivo proposto: **manifest di verifica tecnica locale via API, senza scritture**. Registrare target/versioni/child-parent/revisione, acquisire le sei bozze in `context=edit` con stato, template, contenuti/hash e riferimenti media/logo, confrontare con il mapping privato e produrre un rapporto unico con differenze di ambiente e lacune Agenda/galleria. Non dichiarare certificata l'esperienza visuale tramite REST.

Prerequisito: autenticazione API locale disponibile e autorizzata. Eventuali nuove credenziali, account o ampliamenti di accesso richiedono consenso circoscritto; non usare credenziali staging né estrarre cookie/sessioni dal browser. Scritture REST, modifiche del tema, accesso allo staging, rilascio e pubblicazione rimangono gate separati. Non sono autorizzati implicitamente da questo riesame. T06 resta parziale.

Preparazione successiva del manifest: verificati offline allowlist del client, hash UTF-8 e custodia gzip/DPAPI con rilettura, e confronto dei 17 file fra candidato e installazione locale. Predisposto privatamente un manifest preliminare con i sei mapping attesi. Acquisizione autenticata non eseguita: il bootstrap proposto comprende account/ruolo e guard locale oltre alla credenziale e richiede un consenso più preciso. Nessuna di queste componenti è stata creata o installata. Non presentare il manifest preliminare come snapshot REST delle sei bozze. Nessuna certificazione visuale o avanzamento dei gate di pubblicazione.

## Manifest REST locale autenticato — completato

Dopo approvazione specifica del piano di accesso sono stati creati solo nel locale account/ruolo tecnici, un guard GET/loopback e una password applicazione custodita con Windows DPAPI. Acquisizione con 16 GET riuscite e una GET negativa fuori allowlist respinta dal guard. Nessun metodo di scrittura HTTP inviato e nessuna modifica editoriale; le scritture di predisposizione dell'accesso erano autorizzate separatamente. La credenziale eredita le capability core necessarie a leggere `context=edit`, limitate dal guard server alle sole letture previste per quell'account.

Verificate sei bozze con stato/template/hash corrispondenti al mapping, sei template effettivi con origine nei file tema, logo/referenza/metadata/hash coerenti e 17 file identici tra candidato e installazione. Le risposte template REST contengono l'espansione dei pattern eseguita dal core: confronto offline con parser/resolver/serializer PHP riuscito per tutte le sei, distinto dalla validazione JavaScript di Gutenberg. Snapshot indipendenti confermano contenuti, menu, personalizzazioni salvate, revisioni demo e impostazioni home preservati.

Manifest e risposte cifrati, metadata di gestione, backup e istruzioni di revoca restano nello spazio privato; custodia e rilettura verificate. Gli eventuali aggiornamenti server dei metadati d'uso della credenziale non sono scritture editoriali. Nessun browser o accesso a staging/produzione. Gli helper privati non sostituiscono la CLI T03. Le indicazioni di preparazione/blocco precedenti descrivono lo stato storico prima dell'approvazione.

Restano aperti i limiti del riesame: parent candidato/riferimento diversi, parità con il target di rilascio, editor visuale, Agenda/galleria con dati reali e revisione dei contenuti/diritti. Prossimo passo: confronto offline con la baseline di rilascio già disponibile; qualsiasi lettura remota aggiuntiva, modifica del tema, rilascio o pubblicazione richiede perimetro e consenso distinti. T06 resta parziale.

## Confronto offline con baseline e parent

Confronto concluso usando soltanto copie e snapshot già disponibili, senza HTTP/browser/bootstrap WordPress o modifiche al tema/DB. Rispetto alla baseline storica dei tre file: 14 aggiunte, 2 modifiche, `index.php` identico, nessuna rimozione. `functions.php` conserva il prefisso originale e aggiunge il modulo editoriale; `style.css` aggiorna la versione mantenendo il parent TT3. Hash e provenienza dei pacchetti originale, variante usata nella prova e input 1.1.0 riconciliati; dettagli nel rapporto privato.

La distinzione corretta è fra **baseline child su Twenty Twenty-Three** e **riferimento grafico su Twenty Twenty-Four**. Le evidenze già acquisite della prova precedente confermano il mantenimento del parent TT3; il pacchetto TT4 era stato usato come sorgente per contenuti/stili, non installato come nuovo tema. Non equivale a verifica del remoto odierno.

Nelle copie locali confrontate, TT3 1.6 e TT4 1.3 hanno larghezze, tipografia, preset e template ereditati differenti. In particolare `blank` di TT3 contiene solo `post-content` ed è una dipendenza della prova homepage conservata; TT4 1.3 non offre lo stesso template e `page-no-title` include header/footer. Cambiare soltanto `Template:` o copiare il `front-page.html` del pacchetto potrebbe cambiare la home anche preservandone il raw.

Proposta raccomandata: mantenere identità del child e parent TT3, usare il pacchetto TT4 come riferimento dei componenti e rendere esplicito il contratto di regressione offline: parent previsto, sei template, assenza di override front-page, dipendenza blank, CSS circoscritti e artifact del solo child identificato dagli hash. Nessun cambio del parent è necessario per allineare il candidato alla baseline disponibile. La guida di installazione integrale del pacchetto TT4 non è una procedura di rilascio per questo candidato adattato.

Un'eventuale scelta TT4 richiede un incremento separato: equivalente del blank, analisi dei preset/Global Styles e personalizzazioni salvate, piano di conservazione della home, backup/rollback circoscritti e validazione del rendering. Nessuna migrazione applicata o autorizzazione remota implicita. La baseline dei file è storica e le evidenze salvate non provano assenza di drift successivo. T06 resta parziale.

## Contratto TT3 eseguibile

Formalizzato il [contratto di regressione offline](contratto-regressione-tt3.md) con fixture pubblica priva di dati operativi e runner dedicato. Verificati i sei template con titolo/contenuto nativi e shell condivisa, mapping/pattern, parent TT3 1.6 revisionato, blank minimale ereditato, assenza di override della home o stili globali, index/enqueue originali e isolamento della front page per ciascun template. I 18 casi negativi in memoria dimostrano il rifiuto delle regressioni previste.

Test eseguiti senza bootstrap/DB/HTTP: suite comportamentale e parser, contratto e casi negativi PASS, lint PHP e diff-check PASS. I file del tema e le sei bozze installate non sono stati modificati da questo incremento. Disponibilità locale verificata separatamente con una sola GET anonima a localhost, senza browser e senza avviare servizi. L'operatore può visitare le anteprime dopo login; il menu pubblico mantiene il fallback perché le pagine sono bozze. Nessun accesso a staging/produzione, commit o deploy.

## Serializzazione JavaScript core offline

Superata la [verifica ripetibile con i bundle Gutenberg dell'installazione locale](serializzazione-gutenberg.md): 15 fixture, 240 blocchi validi, round-trip semantico e serializzazione stabile, 12 modifiche/ripristini in memoria, 4 casi negativi respinti. Esecuzione Node/jsdom senza browser, rete, bootstrap o DB. Nessun aggiornamento del tema installato o delle bozze; TT3 e contratto di regressione preservati. La verifica positiva riguarda core 6.8.2 nel DOM emulato, non l'esperienza visuale o le impostazioni/plugin dell'editor del target.

Preparato privatamente uno ZIP revisionabile dei soli 17 file consentiti, verificato per hash e integrità; esclusi guard/accessi locali, DB, upload, bozze e rapporti. Non trasferito né installato. Alla conclusione di questo incremento offline la preparazione staging era il passo proposto; nessuna operazione remota era stata eseguita. La successiva [preparazione autorizzata in sola lettura](serializzazione-gutenberg.md#preparazione-autorizzata-in-sola-lettura--esito) è conclusa: emerse divergenze dalla baseline storica, backup logico acquisito ma sorgenti esatti e trasporto file ancora mancanti. Il candidato non va sostituito direttamente. Creazione delle demo in bozza, mapping media e revisione umana restano operazioni distinte da autorizzare; T06 parziale. Metodo riutilizzabile nel [playbook rilascio](../.codex/playbooks/wordpress-modifica-rilascio.md#confronto-aggiornato-e-limiti-dellexport-rest), piano corrente solo nella roadmap.

## Riconciliazione offline su sorgenti originali

L’operatore ha fornito lo ZIP del child dichiarato scaricato dallo staging tramite File Manager. Verificati CRC, percorsi, inventario di cinque file e hash: i quattro PHP/CSS corrispondono all’export REST precedente, mentre il `theme.json` originale è ora disponibile separatamente da quello logico ricostruito dal core. Originale, manifest e rapporti sono conservati privatamente; nessuna nuova acquisizione remota dell’agente. La provenienza è dichiarata dall’operatore, non identificata automaticamente dal filesystem remoto.

Preparato un **candidato separato 1.1.1 su TT3**, senza sostituire il candidato del checkout o il tema installato. Dei 18 file finali, 13 sono aggiunte identiche al precedente livello editoriale; tre sorgenti modificati, nessuna rimozione. `index.php` e pattern storico conservati byte per byte. `style.css` cambia soltanto la versione. `theme.json` mantiene schema, versione e impostazioni originali e aggiunge soltanto i sei `customTemplates`, senza importare l’export unito. `functions.php` conserva font, enqueue, supporti, menu e categoria storici; limita il caricamento manuale al pattern storico e aggiunge il modulo editoriale.

L’inclusione storica di tutti i PHP della cartella pattern avrebbe emesso il markup dei nuovi header/footer durante `init`. Il caricamento circoscritto lascia al core i due pattern con metadata e mantiene la registrazione PHP del pattern storico, che non ha metadata `Title`. Il test combinato con stub verifica nove nomi distinti, assenza di output all’avvio e durante `init`, conservazione dei supporti/menu/stili editor e separazione degli enqueue home/interni. Non è un bootstrap WordPress o una verifica del caricatore core sul target.

Controlli PASS: contratto storico TT3 con 18 negativi; nuovo contratto di preservazione sorgenti con otto negativi; runtime congiunto; comportamento/parser sul candidato riconciliato; serializer JavaScript core offline con 15 fixture, 240 blocchi, 12 cicli modifica/ripristino e quattro negativi; lint di sei PHP del candidato e cinque PHP test/exporter; JSON e rilettura ZIP/hash dei 18 file. Il primo tentativo del test storico sul nuovo candidato ha correttamente respinto le impostazioni globali sorgenti: il test è stato esteso a richiedere una baseline esplicita e a verificarne la preservazione, mantenendo invariato il gate originale sul vecchio candidato.

I runner locali aggiunti sono `tests/theme-reconciliation.php` (argomenti: parser core, parent TT3 locale, directory originale privata, directory candidato privata) e `tests/theme-reconciliation-runtime.php` (directory candidato). Per comportamento e serializer sul candidato separato impostare `CDM_TEST_THEME_ROOT` e `CDM_TEST_SOURCE_ROOT` espliciti; senza il secondo il test rifiuta l’esecuzione. Per il contratto storico e il runner di riconciliazione non impostare queste variabili. I test restano locali/non pubblicati in questo incremento; gli argomenti concreti sono nel rapporto privato.

Nuovo ZIP, hash, diff e piano di rollback per file preparati e riletti privatamente. Ripristino proposto: recuperare i soli tre sorgenti modificati dalla copia originale ed eventualmente rimuovere soltanto le 13 aggiunte del rilascio, dopo controllo di modifiche successive e consenso; preservare gli altri file e tutto il DB. Nessun ripristino eseguito. Prima del trasferimento restano versione parent remota, confronto aggiornato, destinazione staging e procedura manuale HTTPS di upload/ripristino da verificare. Nessun HTTP/browser/DB, modifica della Home D25, commit/push o installazione in questo incremento. T06 resta parziale; la [roadmap](roadmap.md) definisce il prossimo gate.

### Verifica successiva del parent e piano di prova

Ricevuto dall’operatore lo `style.css` di Twenty Twenty-Three dello staging: versione **1.6**, identità byte per byte con il file locale già usato nei test. Nessun test ripetuto e nessuna richiesta remota; acquisito il file e persistito privatamente il riscontro. Questa verifica dell’header non certifica l’intero filesystem parent. Il manifest aggiornato conserva il precedente come evidenza e mantiene invariati ZIP/hash del candidato 1.1.1.

Predisposti privatamente piani ordinati di upload e ripristino, non autorizzati né eseguiti. Ordine di upload: aggiunte preliminari (modulo, asset e template), poi `functions.php` riconciliato, poi i due pattern markup condivisi, infine `theme.json` e `style.css`. I nuovi pattern non devono precedere la restrizione del glob storico; il nuovo `functions.php` non deve precedere il modulo richiesto. `index.php` e pattern storico restano invariati. In caso di recupero, rimuovere soltanto i due nuovi pattern dopo verifica di proprietà/hash prima di ripristinare il caricatore storico; rimuovere il modulo soltanto dopo aver ripristinato il vecchio `functions.php`. Nessuna rimozione generica, cambio tema o scrittura DB inclusi.

Il prossimo passo è revisionare il candidato esatto con l’operatore e confermare percorso staging, possibilità di upload/ripristino selettivo HTTPS e assenza di conflitti rispetto alla copia acquisita, poi ottenere il consenso prima delle scritture. Verifica Home D25 dopo il trasferimento autorizzato; sei demo in bozza e collaudo dei nuovi template restano un perimetro distinto. Nessun caricamento, ripristino o commit/push eseguito.

## Prova staging via FTP autorizzata

Metodo riutilizzabile e ordine di upload/recupero nel [playbook prova child staging](../.codex/playbooks/wordpress-prova-child-staging.md); la sezione seguente conserva l’esito storico della prova, non un’autorizzazione a ripeterla.

Dopo il rifiuto della negoziazione TLS, l’operatore dichiara FTPS non supportato e autorizza l’uso di FTP non cifrato per il candidato 1.1.1 sul child staging (D41). D42 registra l’esito di quella singola prova. La successiva decisione D90 chiarisce che FTP non cifrato è il canale generale per la propagazione file su staging e produzione; la prova storica non limita il protocollo allo staging. Nessun browser, invio a produzione, cambio parent/tema attivo o autorizzazione a scritture editoriali era incluso in quella prova. Credenziale esistente letta in memoria, non stampata né inclusa negli artefatti.

Preflight FTP in sola lettura: ramo staging verificato con directory e tipi di file, inventario di cinque sorgenti e hash identici alla copia fornita, parent header TT3 1.6 coincidente; backup aggiornato dei cinque file riletto prima delle scritture. Preflight REST GET autenticato con target/identità verificati: acquisiti pagina D25 e Home originale, impostazioni, Global Styles, template/parti salvati, navigazione e metadati pagine; nessuna collisione nei sei template. Snapshot cifrati e audit operativi solo privati.

Nove test con trasporto FTP simulato PASS prima del caricamento: vincoli di percorso, drift/collisioni, rinomina atomica, preservazione dell’originale su errore e rifiuto di link. Prova di sovrascrittura atomica su marker propri riuscita e ripulita. Upload nell’ordine previsto: prerequisiti, `functions.php`, pattern condivisi, configurazione/stile. Per ogni file intent persistito, nome temporaneo, rilettura/hash, rinomina e rilettura/hash finale; nessun ripiego su sovrascrittura diretta. Risultato: 13 aggiunte, tre sostituzioni, due originali invariati; tutti i 18 hash finali corrispondono al candidato, nessun file temporaneo residuo. Piano di rollback conservato, non eseguito.

Postflight REST PASS: child 1.1.1 attivo con parent invariato e sei template originati dai file. Nei campi acquisiti sono identici prima/dopo gli hash di entrambe le Home, assegnazione iniziale, Global Styles, personalizzazioni template/parti, navigazione e metadati pagine. Front page anonima ancora protetta dal login senza contenuto privato: osservazione circoscritta, non audit di ogni risorsa o dell’isolamento. Nessun metodo REST di scrittura o comando DB inviato; ciò non esclude cache/metadati interni aggiornati dal CMS durante le GET.

La raccolta REST ha richiesto una correzione del salvataggio locale del riepilogo e della ripresa di un backup già esistente: payload cifrati riusciti riusati, nessuna ripetizione delle scritture. Il registro per invocazione non è l’audit cumulativo; ricostruzione delle letture e limiti sono documentati privatamente. Gli intent/esiti delle 16 scritture di file hanno tutti rilettura/hash e inventario finale.

Revisione visuale dopo il trasferimento ancora da eseguire dall’operatore; nessuna certificazione dell’editor visuale o dei template con contenuti reali. Sei demo non create: richiedono un perimetro distinto. T06 resta parziale, pubblicazione e produzione escluse. Documentazione aggiornata senza commit/push; tema del checkout, test T03 e lavoro preesistente preservati. La [roadmap](roadmap.md) indica il prossimo passo, il riferimento privato `theme_ftp_trial` identifica esito, backup e audit: non rifare il caricamento.
