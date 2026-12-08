# Incremento corrente e prossimo passo

Aggiornato al 08/12/2026. La [roadmap](roadmap.md) resta l’unico piano; questo file indica stato e riferimenti per la ripresa.

## Stato corrente

- **Storage media esterno:** [T04 Google Drive/DriveHub](roadmap.md#t04--prova-di-fattibilità-google-drive) parzialmente collaudato, senza approvazione produzione. Foto/video visibili e PDF pubblico con zoom/download riuscito su desktop/telefono; PDF privato bloccato dall’embed. Misura FTP delle sole directory plugin/cache: circa 10,20 MB, esclusi DB e banda. Pagina privata, originali preservati, condivisione automatica globale disattivata. Primo passo: risolvere stabilmente il routing REST staging; poi completare audio/ricerca temporale, accessi, durata link, cache/banda ed editing secondo la roadmap. [Esiti](assessment.md#prova-media-google-drive-e-drivehub--08122026), [metodo](../.codex/playbooks/wordpress-media-drivehub.md), audit/mapping privati in `drive_storage_trial` e `drivehub_trial`.
- **Revisione editoriale dell’8 dicembre:** aggiornate le sole proposte private staging con avviso discreto di sito in costruzione e indicazioni sulle indisponibilità comunicate dall’operatore; create due proposte private di approfondimento. Successivamente ampliata la ricostruzione storica usando le due copie d’archivio e l’opuscolo fornito, rimosso il riferimento all’alluvione dalla pagina storica e dal richiamo Home, aggiunti i recapiti confermati dall’operatore e completata la sede della mostra dall’opuscolo. Snapshot, fonti, intent/esiti, mapping e riletture conservati nel registro privato `association_review`, voci `editorial_revision_20261208` ed `editorial_history_contacts_20261208`. Stato privato, persistenza e diniego REST anonimo verificati; revisione visuale/storica, orari e periodo finale della mostra ancora pendenti. Nessuna pubblicazione o modifica della produzione.
- **Proposte Home e Associazione:** due pagine private successive alla prova D25, preparate prima in WordPress locale e poi su staging; contenuti aggiornati e accenti passati al verde bosco/salvia. Home e tema preesistenti preservati. Apertura autenticata della nuova Home confermata dall’operatore dopo correzione dei link; non equivale ad approvazione dell’ultima revisione o a login verificato dei singoli revisori. [Esito redatto](assessment.md#revisione-privata-di-home-e-associazione).
- **Home D25:** prova privata approvata dall’operatore su desktop e telefono prima del trasferimento del child. Dopo l’aggiornamento resta una revisione visiva dell’operatore; i controlli REST confermano conservazione dei campi acquisiti, non il rendering. Non ricreare pagina, media o font.
- **T06 parziale:** candidato TT3 1.1.1 riconciliato sui sorgenti originali e trasferito sul solo child staging, con eccezione FTP autorizzata in D41. Backup aggiornato, audit e 18 hash finali verificati; 13 aggiunte, tre sostituzioni, due originali invariati. REST successiva conferma sei template dai file e conservazione di Home, impostazioni, stili, navigazione e personalizzazioni nei campi acquisiti. Sei demo remote non create, nessuna richiesta REST di scrittura o comando DB, nessun browser o operazione produzione. [Esito e limiti](template-editoriali.md#prova-staging-via-ftp-autorizzata).
- **T02/T03:** approvazione limitata alla fondazione offline. `doctor`, `pages list/get`, configurazione fittizia e 27 test HTTP simulati verificati localmente; codice/test ancora esclusi dalla pubblicazione documentale, nessun trasporto di rete o credenziale reale nella CLI. [Comandi e limiti](cli-offline.md). Gli helper privati delle prove non sostituiscono T03/T03a.
- **Git:** consolidamento precedente unito a `main` tramite PR #5. D58 autorizza commit, push e merge del presente consolidamento di sei documenti/playbook. Tema, fondazione T03, test, configurazioni reali, esclusioni preesistenti e artefatti privati restano fuori dal commit. Esito della pubblicazione Git nella consegna della chat.

## Prossimo passo

Per la sessione media riprendere dal primo incremento [T04](roadmap.md#t04--prova-di-fattibilità-google-drive), senza nuovi test impliciti in una richiesta documentale. Per le proposte editoriali seguire la [revisione privata di Home e Associazione](roadmap.md#revisione-privata-di-home-e-associazione), riusando le pagine e i link di anteprima correnti. Restano distinti il [prossimo incremento T06](roadmap.md#prossimo-incremento-t06-revisione-della-prova-e-demo), con revisione post-trasferimento e sei demo, e la revisione/integrazione locale del [primo incremento T03](roadmap.md#t03--primo-incremento-offline-verificato). Non ripetere upload o creazioni già riusciti.

## Fonti e custodia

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

## Vincoli e metodo di ripresa

- Browser dell’agente escluso. D41 riguarda la sola prova child conclusa; la successiva misura FTP media ha un consenso distinto in D56, limitato alla lettura di due directory staging. Nessuna estensione automatica a rilasci, produzione o scritture editoriali. [Decisioni D34–D42](decision-log.md).
- WordPress resta autorità del pubblicato; T06/T07, diritti media, editing visuale e gate della pipeline restano aperti. Nessun ripristino dell’intero DB condiviso; D17 e gli accessi già verificati non vanno ridiscussi senza una lacuna concreta.
- Per il metodo usare [prova child staging](../.codex/playbooks/wordpress-prova-child-staging.md), [rilascio](../.codex/playbooks/wordpress-modifica-rilascio.md), [REST in lettura](../.codex/playbooks/wordpress-rest-sola-lettura.md) e [homepage D25](../.codex/playbooks/wordpress-homepage-rest.md) secondo il perimetro. Una correzione locale dei rapporti non giustifica nuove letture live o scritture remote.
- Cronologia e limiti precedenti sono nella [relazione template](template-editoriali.md), nella [serializzazione](serializzazione-gutenberg.md), nel [contratto TT3](contratto-regressione-tt3.md) e nell’[assessment](assessment.md). Non riprendere come attuali i loro prossimi passi storici; prevalgono questo stato e la roadmap.
