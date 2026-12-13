# Incremento corrente e prossimo passo

Aggiornato al 13/12/2026 — baseline Git `3df7bd1` (PR #20), aggiornamento operativo V2.5. La [roadmap](roadmap.md) è l'unico piano autorevole; lo stato qui distingue codice integrato, esiti storici e collaudi ancora aperti.

## Stato corrente

- T03 integrato; T03a candidato HTTPS GET con fallback `?rest_route=`, non comando CLI live. Gate identità/isolamento/custodia/consenso aperti.
- T04/T05: PR #10 e #20, `media check`, `media plan --dry-run` (create/reuse, snapshot, conflitti), preview e draft dry-run; bridge WP-CLI snapshot/apply solo locale. Media apply e audit persistente restano non implementati. DriveHub trial parziale (routing server, audio/seek, accesso/revoca, cache/banda, editing, diritti). [Criteri](roadmap.md#t04--prova-di-fattibilità-google-drive).
- Avanzamento offline T04/T05 (13/12): fonti e draft dry-run collegano `source_id` ai soli media `reuse` del piano, con URL HTTPS e ID allegato nel blocco Gutenberg; `media reconcile` confronta il piano con uno snapshot successivo, marca creazioni persistite come recuperate, elenca elementi mancanti e fallisce su drift o riuso scomparso. Passa il flusso CLI end-to-end su fixture sintetiche. Upload/apply, audit persistente e prova del bridge WP-CLI restano aperti; nessun WordPress è stato eseguito.
- T06: sei template in Git 1.1.0; trial staging 1.1.1 D41/D42, parità non dimostrata. Revisione visuale post-trasferimento, demo ed editing aperti; non ricreare proposte già esistenti. Home/Associazione/approfondimenti privati: ultima revisione, accessi validatori, orari/periodo, fonti e diritti pendenti. [Evidenze](assessment.md#revisione-privata-di-home-e-associazione).
- T01/T01a/T01b, T02a (CI/CD e audit/mapping remoto), T07/T08/T09 aperti; T10–T15 non bloccanti. Agent Operations V2.5 (Luna First) non è un prerequisito editoriale.

## Prossimo work package

**T04/T05 — integrare e verificare il flusso editoriale locale.** Riutilizzare PR #20 e il planner bozze. Su campioni sintetici: media check → media plan → preview → snapshot → draft dry-run. Completare il collegamento media/bozza e i contratti locali mancanti (mapping, drift, recupero, idempotenza), con test mirati e senza nuovi planner indipendenti. Apply locale soltanto con consenso specifico e installazione isolata verificata; altrimenti consegnare verifiche offline e piano, senza WordPress/DB. Non usare staging/produzione. Non ripetere riscontri validi.

Poi chiudere T01/T01a/T01b e collaudare T03a GET con consenso dedicato; T02a e audit/mapping prima di scritture staging; T04/T06 per il pilot, T07/T08/T09. La revisione visuale dell'operatore può procedere in parallelo sulle proposte esistenti. Nessun nuovo consenso live deriva da questo stato.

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
