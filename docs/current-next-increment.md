# Incremento corrente e prossimo passo

Aggiornato al 13/12/2026 — baseline Git `84cc66d`, aggiornamento operativo V2.5. La [roadmap](roadmap.md) è l'unico piano autorevole; lo stato qui distingue codice integrato, esiti storici e collaudi ancora aperti.

## Stato corrente

- T03 integrato; T03a candidato HTTPS GET con fallback `?rest_route=`, non comando CLI live. Gate identità/isolamento/custodia/consenso aperti.
- T04/T05: PR #10 e #20, `media check`, `media plan --dry-run` (create/reuse, snapshot, conflitti), preview e draft dry-run; collegamento media/bozza e riconciliazione offline. Il bridge WP-CLI locale è stato applicato su una bozza sintetica: create, update, mapping/fingerprint/audit persistenti e dry-run ripetuto `unchanged` verificati. L'orchestratore media con uploader iniettato è coperto da test sintetici, incluso il recupero da intent ambiguo via nuovo snapshot; non è esposto dalla CLI e non include un trasporto WP REST. Resta aperto l'adattatore reale, il percorso ledger protetto e qualsiasi upload/apply media. DriveHub trial parziale (routing server, audio/seek, accesso/revoca, cache/banda, editing, diritti). [Criteri](roadmap.md#t04--prova-di-fattibilità-google-drive).
- Avanzamento T04/T05 (13/12): il flusso CLI end-to-end passa su fixture sintetiche. `media reconcile` marca creazioni persistite come recuperate, elenca elementi mancanti e fallisce su drift o riuso scomparso. WP-CLI locale ha verificato una nuova bozza e il suo aggiornamento senza duplicazione, con mapping, fingerprint e due audit persistiti; il piano successivo non applicato risulta `unchanged`. Nessun accesso o write staging/produzione; dettagli identificativi e snapshot restano locali.
- T06: sei template in Git 1.1.0; trial staging 1.1.1 D41/D42, parità non dimostrata. Revisione visuale post-trasferimento, demo ed editing aperti; non ricreare proposte già esistenti. Home/Associazione/approfondimenti privati: ultima revisione, accessi validatori, orari/periodo, fonti e diritti pendenti. [Evidenze](assessment.md#revisione-privata-di-home-e-associazione).
- T01/T01a/T01b/T03a non sono tutti chiusi. Esistono prove storiche documentate di accesso staging e uso REST autenticato (D18–D20, D25, D41–D42): riusarle, senza ripetere login o predisposizione credenziali. Restano da chiudere i controlli residui su isolamento/capability e la validazione della specifica CLI T03a, secondo la roadmap. Per T02a, la PR #21 è stata unita a `main` (`84cc66d`); `verify` sulla PR è passato e il run `Offline CI #3` sul merge è verde. Il `verify` della PR è stato attivato con un commit vuoto `fe3b39f`, senza modifiche file. Zero approvazioni PR è intenzionale. Entrambi gli environment sono limitati a `main` senza tag e con admin bypass disattivato; `staging` non ha reviewer, `production` richiede `mfabbri`; self-review è intenzionale per l’unico manutentore, ma l’approvazione production resta obbligatoria e separata dalle credenziali Codex. Il workflow `Environment gate probe (no deployment)` è attivo ma non è stato eseguito: per provarlo, aprire Actions, selezionare il workflow, scegliere branch `main` e avviare prima `staging`, poi una run separata `production`, che attende l’approvazione `mfabbri`. Il probe non accede al sito e non esegue deploy. Restano il metodo di deploy, la separazione dei segreti e la verifica pratica del gate environment. T07/T08/T09 aperti; T10–T15 non bloccanti.

## Prossimo work package

**T04 — integrare un trasporto media con percorso di audit protetto.** L'orchestratore offline consuma il piano verificato, ricontrolla i byte, serializza il ledger e blocca retry ambigui; test sintetici non inviano richieste. Restano da scegliere/proteggere il ledger e implementare l'adattatore per il backend selezionato. Nessun trasporto WP REST o comando CLI di apply è abilitato. Scritture reali richiedono target, identità/capability, audit duraturo e consenso specifico; per staging restano obbligatori T01/T01a/T01b, T02a e T03a. Non usare staging/produzione implicitamente.

Prossimo passo gate: riusare le evidenze private già indicizzate e colmare solo i controlli residui T01/T01a/T01b/T03a; non ripetere accessi REST o credenziali già predisposti. Per T02a provare il workflow `environment-gate-probe.yml` solo dopo autorizzazione al run remoto. La self-review production è intenzionale; l’approvazione resta obbligatoria con credenziali distinte da Codex. Metodo di deploy e separazione dei segreti restano da validare. Nessuna modifica GitHub, credenziale o deployment effettuato in questa sessione.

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

La procedura per la ricognizione manuale del pannello provider è nel [playbook staging/CI-CD](../.codex/playbooks/staging-ci-cd.md). In questa sessione non sono state modificate impostazioni, file o contenuti. Le schermate di login e di contenuto non permettono di concludere se la seconda fosse anonima, perché lo stato della sessione browser non è stato registrato. Riutilizzare le prove REST storiche dell’[assessment](assessment.md), senza ripetere accessi o predisposizione credenziali.
