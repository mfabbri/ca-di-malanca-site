# Incremento corrente e prossimo passo

## Ripresa corrente — 19/12/2026

La roadmap resta autorevole. Il checkout Git contiene modifiche locali e file non tracciati da preservare. Verificare la root con `git rev-parse --show-toplevel` e lo stato con `git status --short --branch`. Il checkout e l’installazione WordPress XAMPP sono distinti. Non usare la root Git come `wp --path`.

| Area | Stato utile alla ripresa |
|---|---|
| REST | Il controllo PowerShell ha verificato sito e account. L’indice anonimo può rispondere `401 rest_not_logged_in`. La password applicazione custodita è stata importata localmente. Non ripetere creazione, rotazione o login senza una lacuna concreta. |
| CLI | `staging-check` è disponibile nel codice locale. Richiede `--session-index`, `--expected-site` indipendente e `--live`. Verifica sito, account e `edit_pages` con GET. L’importazione DPAPI Windows è riuscita localmente. Il comando live Python non è stato collaudato. `doctor` e `pages list/get` restano su fixture. |
| T02a | Test locali dei contratti CI/probe presenti. Le verifiche GitHub storiche non attestano configurazione corrente, metodo di deploy o separazione effettiva dei segreti. Nessun deploy attivato. |
| T04/T05 | Ledger media vincolato al target e journal bozze con intenti e riconciliazione locali. Backend operativo, custodia, diritti e autorizzazioni di scrittura restano aperti. Nessuna scrittura staging eseguita in questa sessione. |
| T06–T11 | Preparazioni locali per template, rilascio, pilota, misure, MCP e GLB. Restano revisione visuale/editoriale, promozione/pubblicazione, misure reali, interoperabilità MCP e modello verificato. T10 è opzionale e T11 segue un percorso separato. |

### Prossimo passo

1. Riusare le evidenze private pertinenti. Se autorizzato uno specifico test live, eseguire `staging-check` con la base staging verificata indipendentemente dall’indice. Seguire il [playbook CLI](../.codex/playbooks/cli-editoriale.md).
2. Verificare soltanto i gate T02a ancora necessari, incluso metodo di deployment e custodia dei segreti. Il probe non esegue deploy. T01b e isolamento SQL conservano evidenze e limiti distinti.
3. Prima di scritture T04/T05 verificare backup recuperabile, mapping/audit persistenti, target e conflitti. Le scritture richiedono consenso circoscritto. Promozione e pubblicazione restano autorizzazioni distinte.

Per REST usare il [playbook](../.codex/playbooks/wordpress-rest-sola-lettura.md). Per le prove locali usare HTTP simulato. Il registro privato indicizzato contiene credenziale, target e riferimenti operativi. Non copiarne percorsi, account, URL, ID, hash o contenuti in Git. Consultare solo le voci pertinenti e riusare i risultati ancora validi.

### Verifiche dell’ultimo ciclo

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
