# T01 — assessment: perimetro pubblico e punto di ripresa

Aggiornato al 08/12/2026. **T01 resta parziale; prova privata D25 eseguita nel solo perimetro autorizzato.** Questo documento conserva soltanto perimetri di lavoro, criteri e riferimenti pubblicabili. Cronologia completa, inventari, diagnostica e artefatti della prova sono nello spazio privato indicizzato dalla sessione, fuori Git/webroot. Il consolidamento non approva governance T02 o nuovi target per scritture.

## Perimetro e pubblicabilità

WordPress resta autorità dei contenuti pubblicati. Il repository pubblico ospita piano, contratti e metodi riutilizzabili; non è il registro operativo dell’hosting. Non includere account, configurazioni, topologia effettiva, privilegi rilevati, log, payload, inventari dettagliati, rapporti d’audit, percorsi/URL operativi o bozze non approvate.

Fonti distinte: dichiarazioni dell’operatore, osservazioni browser, letture REST autorizzate e verifiche locali. Non trasformare una conferma UI in prova di isolamento o una singola risposta in disponibilità continua. Non eseguire nuovi test per aggiornare un documento.

## Decisioni applicabili

| Decisione | Effetto sul piano |
|---|---|
| D14–D16 | Accessi operatore e fonti disponibili prima del provider; T03 offline distinto da integrazione live; evidenze e limiti assegnati ai gate senza certificazioni implicite |
| D17 | Un solo DB condiviso con prefissi distinti è il vincolo scelto dall’operatore. Non richiedere un secondo DB; privilegi effettivi, tabelle utenti e media richiedono verifica pertinente prima di operazioni dipendenti |
| D18–D19 | Predisposizione circoscritta della credenziale, sua sostituzione autorizzata e collegamento diagnostico conclusi; nessun nuovo account o consenso permanente a rotazioni |
| D20 | Inventario editoriale in sola lettura concluso nel perimetro richiesto; non è un censimento di ogni tipo di dato o una prova di parità con produzione |
| D21 | Analisi e proposta privata concluse nel perimetro di sola lettura; la successiva prova operativa ha consenso distinto D25 |
| D22–D24 | Originali del pacchetto preservati; riesame delle interfacce e scelta del porting REST per la prova grafica, senza confonderlo con installazione del child theme |
| D25 | Nuova homepage privata staging realizzata con audit/mapping e preservazione del preesistente; revisione visiva e pubblicazione produzione distinte |

## Punto di ripresa: amministrazione dello staging

Partire da [incremento corrente](current-next-increment.md) e [playbook REST in sola lettura](../.codex/playbooks/wordpress-rest-sola-lettura.md), oppure dal [playbook homepage](../.codex/playbooks/wordpress-homepage-rest.md) per la prova già realizzata. L’indice locale privato `session-index.json` identifica credenziale, target, helper, rapporti e proposta; `homepage_trial` identifica il risultato corrente della prova, mapping e bundle. Collega anche l’archivio documentale precedente alla revisione per il Git pubblico. I percorsi concreti restano nella consegna privata della chat.

Consultare quelle evidenze prima di ripetere verifiche di hosting, login, DB, uploads, permessi, indicizzazione o collegamento. Se manca un dettaglio necessario, recuperare il solo riferimento dalla chat, senza chiedere altre schermate o password. L’indice non sostituisce il consenso e la validazione del target prima di una nuova esecuzione live autorizzata.

L’uso di un DB condiviso non dimostra né rinuncia all’isolamento. Il contratto in [environments](environments.md) indica i controlli; il registro privato ne contiene gli esiti e i limiti. Ulteriori indagini vanno motivate dall’operazione proposta, senza riaprire una sequenza di controlli inconcludenti o una richiesta generica al provider.

## Inventario editoriale staging — 05/12/2026

D20 completato: metadati minimi di pagine/articoli con stati e gerarchie, tassonomie, media e definizioni dei tipi nel perimetro autorizzato. Esclusi testi completi, download media, utenti, donatori e contenuti di tipi aggiuntivi. Paginazione e conteggi verificati; rapporto dettagliato cifrato Windows DPAPI fuori checkout/webroot. La copia di riferimento corretta è indicizzata esplicitamente; non usare un’acquisizione superata o ricreare l’inventario per ricostruire il contesto.

Un inventario non è una transazione atomica del DB, non prova isolamento o disponibilità dei file e non autorizza modifiche. Metodo e accortezze di filtraggio/paginazione nel playbook, dettagli nel rapporto privato.

## Analisi pagina principale e proposta editoriale — 05/12/2026

D21 completato: raw della sola pagina identificata tramite il rapporto precedente, albero dei blocchi, collegamenti/ancore e confronto con metadati media. Analisi locale isolata, senza bootstrap WordPress/DB o esecuzione di HTML/script del contenuto. Nessuna richiesta a domini immagine esterni o produzione e nessun download media.

Raw, hash, riferimenti concreti e riscontri sono nel rapporto cifrato privato. La proposta revisionabile è separata e non approvata per pubblicazione; comprende struttura, testi, alternative immagine, informazioni mancanti e criteri di accettazione. Nessuna fonte storica, apertura, recapito o diritto media è stato inventato o dichiarato approvato. Un’analisi raw non collauda template, homepage assegnata, contrasto, mobile o disponibilità HTTP dei file.

## Governance e gate

La [roadmap](roadmap.md) è l’unica fonte di dipendenze. T03 offline richiede approvazione T02 del perimetro e HTTP simulato; T03a richiede T01b e consenso live. T02a e persistenza audit/mapping precedono scritture e rilasci; revisione, promozione a bozza e pubblicazione conservano consensi separati. Un helper privato diagnostico non è implementazione della CLI o accettazione di un incremento successivo.

## Uscita e prossimo passo

Revisionare visivamente la prova privata D25 con account autorizzato. Riusare mapping e snapshot per eventuali modifiche; non ricreare pagina/font/media o sovrascrivere la Home precedente. Informazioni pratiche, fonti e diritti restano da revisionare per un’eventuale futura pubblicazione. Non ripetere predisposizione credenziale, inventario, analisi o controlli DB già acquisiti per un’attività documentale.

Nessun merge, provisioning, scrittura sul sito, promozione o pubblicazione deriva da questo rapporto. Il precedente commit/push documentale autorizzato è concluso; dopo il consolidamento locale D26, l’operatore autorizza in D27 commit e push della sola documentazione corrente. Rapporti operativi e contenuti privati restano esclusi dal Git pubblico.

## Prova homepage REST privata — 06/12/2026

Nel perimetro D25 è stata realizzata e assegnata una nuova homepage privata sullo staging, portando la grafica scelta nel tema esistente tramite REST. Il contenuto della Home precedente e il tema attivo sono stati confrontati e preservati. Verificati template vuoto remoto, canali disponibili, destinazioni logiche dello storage e hash dei byte di font/media. Verificati contenuto renderizzato REST senza collegamenti editoriali/menu/moduli, CSS limitato alla pagina e accesso anonimo negato. Snapshot, mapping, intent/risposte delle scritture, manifest e artefatti sono conservati fuori Git/webroot nel registro privato.

Nessun browser, richiesta alla produzione, query SQL o cambio tema/account/privilegi. Non è il collaudo del child theme ZIP né una certificazione dell’isolamento SQL/fisico. Rendering visivo desktop/mobile non verificato; ripristino predisposto ma non eseguito. Non completa la CLI/pipeline della roadmap e non autorizza pubblicazione in produzione. Prossimo passo: revisione visiva dell’operatore e riuso del mapping per successive prove.

Il riesame D24 ha corretto una conclusione troppo ampia: permessi amministratore e metodi esposti sono distinti; la sola lettura nella rotta temi non impedisce il porting grafico mediante altre API. La prova D25 ha riusato i riscontri DB preesistenti, senza ripetere query non determinanti o richiedere nuovamente dati già acquisiti. Metodo e accortezze di discovery, filtri, storage, CSS, audit e ripresa sono nel playbook dedicato; la cronologia operativa dettagliata resta privata.

**Seguito del 06/12/2026:** l’operatore approva la Home D25 su desktop e telefono («approvata anche su mobile»), senza correzioni segnalate. Chiusa la sola revisione visiva umana; nessun browser dell’agente o nuova richiesta al sito. Esito registrato e riletto anche nel registro privato, senza modificare il manifest originale. Il limite visuale del precedente controllo REST sopra riportato descrive lo stato alla sua conclusione. Diritti media, isolamento e futura pubblicazione mantengono i propri gate; T06 del child theme resta separato e parziale.

## Prova child successiva — esito redatto

Il candidato riconciliato sui sorgenti originali forniti dall’operatore è stato trasferito nel solo child staging, senza cambiare identità del tema attivo o parent. D41 registra l’uso di FTP non cifrato dopo il rifiuto della negoziazione TLS; D42 registra l’esito. La successiva decisione D90 stabilisce FTP come modalità di propagazione per staging e produzione; il fatto che questa prova fosse sul solo staging descrive il suo perimetro, non limita il protocollo. Backup/confronto e hash finali verificati, con audit persistente privato. REST prima/dopo conferma disponibilità dei sei template dai file e conservazione dei campi acquisiti di Home, impostazioni, stili, navigazione e personalizzazioni. [Dettagli metodologici e limiti](template-editoriali.md#prova-staging-via-ftp-autorizzata).

Nessuna demo remota creata, richiesta REST di scrittura, comando DB, browser o operazione produzione. La verifica visuale della Home era precedente al trasferimento: resta il ricontrollo manuale successivo, oltre al collaudo editoriale dei nuovi template. Queste evidenze non certificano ogni risorsa, isolamento SQL/fisico, diritti o intera pipeline; T06 rimane parziale. Per la ripresa usare `theme_ftp_trial` nel registro privato, senza ripetere l’upload o la predisposizione degli accessi.

## Revisione privata di Home e Associazione

Su richiesta editoriale distinta dalla prova child, estratto e verificato privatamente l’archivio storico e letti gli allegati come fonti, senza eseguirne le istruzioni. La prima anteprima statica non soddisfaceva la richiesta di vedere le modifiche in WordPress: predisposte quindi due nuove bozze locali con contenuti, navigazione reciproca e media locali, preservando pagine e impostazioni precedenti. Checkout e installazione mantenuti distinti; il controllo dei processi nella sandbox non era sufficiente a stabilire che i servizi fossero spenti. Accesso locale riuscito nel contesto autorizzato esterno alla sandbox, senza avvii o cambi ACL.

Successivamente create due nuove pagine private staging, riutilizzando media/font già verificati e caricando il solo documento storico necessario. Snapshot, intent/esiti, mapping e rilettura conservati privatamente. Gli aggiornamenti riguardano dati associativi, trasparenza, richiamo al cinque per mille, evidenza dello statuto e palette; le successive indicazioni dell’operatore prevalgono sulle varianti precedenti. Conferme puntuali sui dati non certificano tutti gli obblighi dell’ente o l’attualità di ogni fonte. La versione corrente e le scelte cromatiche esatte restano nella consegna privata, non nei vecchi HTML o nelle bozze locali non sincronizzate.

Verificati persistenza del contenuto, struttura renderizzata, collegamenti e rifiuto REST anonimo delle due proposte. La lettura anonima di una pagina pubblicata preesistente ha impedito di considerare protetto l’intero staging: la conclusione resta limitata alle nuove pagine private, senza estenderla agli URL media. Nessuna modifica alla Home assegnata, tema, account o produzione da parte dell’agente in questo percorso.

I permalink restituiti dalla REST portavano a una pagina 404; il solo indirizzo con `page_id` raggiungeva il login, ma dopo autenticazione poteva tornare allo slug tramite redirect canonico. Conservare anche `preview=true` ha consentito l’apertura della nuova Home, confermata dall’operatore. Verificato che la form WP STAGING conserva l’indirizzo completo di ritorno; il test isolato del core conferma l’esclusione del redirect per una richiesta di anteprima. I riconoscitori dei form devono includere i campi del plugin, non soltanto quelli del login WordPress standard. Metodo nel [playbook homepage](../.codex/playbooks/wordpress-homepage-rest.md#link-privati-login-e-redirect-canonico).

La collection REST utenti non era esposta; nessun tentativo di aggirarla o nuovo browser. L’operatore ha scelto la creazione manuale e riferito il ruolo Editore per i revisori. Quel ruolo standard comprende lettura delle pagine private e capacità di modifica: la dichiarazione non è una verifica individuale del ruolo persistito o del login. Non create copie dedicate, non modificati privilegi e non dichiarato riuscito l’accesso dei singoli revisori.

Dieci verifiche offline con HTTP simulato hanno coperto vincoli del client di scrittura, persistenza cifrata ed errori senza retry. Nelle riprese sono stati riconciliati record già creati, riferimenti locali codificati e normalizzazione degli ampersand nei blocchi navigazione, senza duplicare creazioni/upload o ripetere una scrittura già riuscita. Non sono certificazioni dell’editor visuale o del rendering desktop/mobile. L’apertura della Home precede le ultime revisioni di contenuto e colore; la [roadmap](roadmap.md#revisione-privata-di-home-e-associazione) conserva il prossimo passo. Questo consolidamento è soltanto documentale, senza nuovi controlli live.


## Revisione editoriale dell’8 dicembre — seguito

Le sole proposte private staging sono state aggiornate su richiesta dell’operatore: avviso discreto di sito in costruzione, indisponibilità del sentiero e della mostra permanente, proposta sulla mostra temporanea e ricostruzione della battaglia di Purocielo dalle due copie d’archivio e dall’opuscolo disponibili. Rimosso il riferimento all’alluvione dalla ricostruzione storica e dal suo richiamo Home, aggiunti recapiti confermati e sede ricavata dall’opuscolo. Non ripubblicare nel Git i testi non approvati o il materiale di fonte.

Snapshot, provenienza, mapping aggiornati e riletture conservati in `association_review`. Stato privato e diniego REST anonimo verificati; nessuna pubblicazione produzione, revisione storica/diritti o conferma di tutti gli orari/periodi implicita. Bozze locali e vecchi HTML non sono l’autorità delle revisioni staging successive. Il piano resta nella [roadmap editoriale](roadmap.md#revisione-privata-di-home-e-associazione).

## Prova media Google Drive e DriveHub — 08/12/2026

Perimetro: tre campioni e una pagina privata staging posseduta dalla prova. Primo confronto con link diretti e visualizzatori Drive: richieste anonime dei byte corrette, ma foto diretta assente e lettore HTML video nero nel riscontro desktop/telefono; PDF e video nel visualizzatore Drive funzionanti. Non identificata con certezza la causa dei fallimenti diretti. La visione senza richiesta di login non certifica assenza di una sessione Google.

Su consenso distinto installato e attivato DriveHub gratuito 1.11.10, riconciliando la versione consegnata diversa dal pacchetto inizialmente acquisito. Preservati gli altri plugin e la pagina. Accesso Google limitato, tre copie caricate tramite il plugin e riconciliate per nome/dimensione; originali preservati. La preparazione ha incontrato 404 HTML delle rotte pretty, 403 del selettore Google di causa non accertata, nonce richiesto alle scritture file e permessi OAuth insufficienti. Dopo riconnessione limitata e uso del percorso REST alternativo gli upload sono riusciti. Questi errori non sono prove equivalenti di account scollegato o ruolo errato. Metodo nel [playbook media](../.codex/playbooks/wordpress-media-drivehub.md).

Creati tre moduli gratuiti e aggiunti alla stessa pagina privata, mantenendo i confronti precedenti. Foto e video visibili su desktop/telefono secondo l’operatore; audio e ricerca temporale non ancora attestati. PDF inizialmente bloccato dall’avviso intenzionale “This file is kept private”. Dopo consenso esplicito, condivisa in lettura con il link la sola copia PDF e adeguato solo il suo modulo; confermati visualizzazione, zoom e download su entrambi i dispositivi. Permesso reader riletto e primi 512 byte PDF accessibili anonimamente con HTTP 206; nessun redirect login nel controllo HTTP del visualizzatore. Non convalida i PDF riservati.

Pagina sempre privata, moduli foto/video invariati, condivisione automatica globale disattivata. Verificati persistenza, token video vincolato al modulo e diniego REST anonimo. La prima verifica amministratore non aveva confermato il vincolo del token: impostazione per modulo resa esplicitamente privata e controllo ripetuto con esito corretto. Adattamento delle richieste REST circoscritto alla pagina privata e testato offline; non è una riparazione server o un rilascio produzione. Nessuna operazione produzione o browser dell’agente.

Misura FTP successiva autorizzata espressamente per le sole directory staging del plugin e della cache, mediante metadati ricorsivi e guard offline su comandi/perimetro:

| Oggetto | Byte logici | File | Directory incluse le radici |
|---|---:|---:|---:|
| Plugin DriveHub | 10.095.815 | 547 | 104 |
| Cache anteprime | 102.865 | 2 | 1 |
| Totale | 10.198.680 | 549 | 105 |

Circa 10,20 MB decimali; la cache comprende un’anteprima di 102.837 byte e un `index.php` di 28 byte. Nessun contenuto remoto scaricato o file modificato dalla scansione; inventari dettagliati privati. Il totale del plugin coincide con il pacchetto espanso locale. Site Health aveva restituito valori filesystem in cache, mentre il File Manager mostrava solo la dimensione della directory: non usarli come misure di occupazione nulla o ricorsiva.

Sono dimensioni logiche a fine collaudo, non spazio allocato, DB, temporanei, banda o benchmark cache fredda/calda. Il codice esaminato salva anteprime e inoltra lo stream tramite hosting. La dimensione del DB condiviso non è attribuibile al solo staging. Drive resta un backend file; MySQL conserva contenuti, impostazioni e moduli WordPress.

Audit, screenshot, pacchetti, stati intermedi, consenso PDF, mapping correnti e misura FTP restano in `drive_storage_trial` e `drivehub_trial`, fuori Git/webroot. Il presente consolidamento riusa tali esiti senza nuove richieste live. Candidato parzialmente collaudato, nessuna adozione dell’intera libreria o pubblicazione autorizzata; verifiche e prossimo incremento soltanto nella [roadmap T04](roadmap.md#t04--prova-di-fattibilità-google-drive).

## Verifica puntuale recapito editoriale staging — 14/12/2026

Su autorizzazione specifica è stata svolta una ricognizione REST autenticata riusando credenziale, helper ed evidenze già indicizzati. Identità del target staging e dell’account verificate; capability pertinenti presenti. Il censimento ha coperto articoli e pagine, stati editoriali inclusi, blocchi riutilizzabili e inline Gutenberg, voci/menu e navigazione, template e parti di template esposti via REST. I riferimenti residui erano in alcune pagine private, in link `mailto:` e nel testo visibile dei blocchi `core/html` e `core/paragraph`; nessun riferimento rilevato nelle altre collezioni censite. Dettagli, posizioni, payload dry-run e snapshot dei record restano privati.

Snapshot DPAPI e audit sono stati salvati e verificati tramite hash e rilettura; il registro privato `editorial_email_replacement` conserva i riferimenti. L’audit registra le richieste GET riuscite e segnala anche lacune di dettaglio per due tentativi di collector fermati da errori locali. Non è stato inviato alcun metodo REST di scrittura.

L’applicazione è stata bloccata perché l’identità REST staging non dimostra l’isolamento dal database condiviso. Restano da verificare routing effettivo delle tabelle, override di tabelle condivise e privilegi pertinenti; i prefissi distinti non bastano. Nessuna query DB, modifica produzione, account, autenticazione o SMTP. Alla ripresa, riusare gli artefatti privati, verificare conflitti sui soli record censiti e rileggere dopo l’eventuale applicazione. `wp_global_styles` e configurazioni di moduli non rientravano nel perimetro editoriale censito.

## Aggiornamento recapito e accesso alle revisioni — 16/12/2026

La sostituzione editoriale autorizzata è stata completata tramite REST, con confronto dello stato corrente, backup puntuale e verifica dopo la scrittura. Nessuna scrittura DB o richiesta a produzione. Mapping, contenuti, backup e audit restano nel registro privato.

Per le normali modifiche editoriali si usa REST senza connessioni DB dirette o nuove verifiche dei grants a ogni intervento; l’isolamento SQL resta un tema infrastrutturale distinto. Per la revisione è stato scelto l’accesso autenticato alla console e la navigazione manuale delle pagine, una alla volta.

La revisione visuale resta manuale e limitata al flusso concordato. Nessuna protezione, ruolo, permalink o stato pagina è stato modificato. I dettagli diagnostici per singolo account restano privati.

## Navigazione delle pagine pubblicate nello staging

La verifica REST di contenuto e stato non certifica la navigazione frontend.
Nel confronto autenticato, le query per ID, incluse le varianti di anteprima,
hanno ricevuto un redirect canonico verso permalink che restituivano 404.
Una form di login con risposta 200 non prova l’apertura della pagina.

Le query `pagename` con slug verificato hanno restituito direttamente HTTP 200
e l’ID atteso per le pagine esaminate. Le richieste anonime hanno continuato a
ricevere il login. Questa soluzione è circoscritta alla navigazione verificata
e non dimostra che il routing degli slug sia stato riparato.

Per la diagnosi si può usare Playwright `APIRequestContext` senza avviare un
browser. L’accesso frontend autorizzato è distinto dall’autenticazione REST.
Registrare catena dei redirect, stato, ID restituito e presenza del login,
oscurando i parametri sensibili e senza conservare cookie o credenziali.
Verificare anche menu, schede, footer, ancore e attributi dei blocchi.

Le risposte 404 contenevano riferimenti alla root del dominio. Questo è un
indizio da verificare sulla configurazione effettiva dell’hosting. Non dimostra
da solo quale regola o installazione sia responsabile. Evitare modifiche
globali a permalink, rewrite e protezioni sulla base di questa osservazione.

Il WordPress locale è stato allineato alla strategia di collegamento con
slug, usando la propria origine e le proprie pagine. La verifica HTTP locale
ha confermato gli ID e le ancore esaminati. Il risultato locale non prova
il comportamento dell’hosting.

Per un rilascio in produzione, risolvere i link verso i permalink descrittivi
dell’ambiente di destinazione. Verificare navigazione, canonical e sitemap
prima della pubblicazione. Non trasferire automaticamente le query temporanee
dello staging o assumere ID condivisi tra ambienti.
