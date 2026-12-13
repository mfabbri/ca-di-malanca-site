# Incremento corrente e prossimo passo

Aggiornato al 13/12/2026 — baseline Git `961a919`. La [roadmap](roadmap.md) è l'unico piano autorevole; lo stato qui distingue codice integrato, esiti storici e collaudi ancora aperti.

## Stato corrente

- **T03:** CLI Python offline integrata in main (PR #9), fixture e test inclusi. `doctor`, `pages list/get` richiedono fixture; non sono comandi live.
- **T03a:** candidato `verify_staging` in `src/camalanca/staging.py` con trasporto HTTPS GET, fallback `?rest_route=`, verifica identità/account/capability e test simulati. Non esposto dalla CLI; nessun collaudo live attestato. T01/T01a/T01b e consenso specifico restano gate.
- **T04/T05:** PR #10, strumenti [editoriali locali](editorial-local.md): media check, preview Gutenberg/HTML, piano bozza dry-run, bridge WP-CLI snapshot/apply solo locale. Test Python/PHP presenti; non confondere il bridge locale con un writer staging. DriveHub resta candidato parziale; routing REST server e test audio/seek, accesso/revoca, cache/banda, editing e diritti aperti. [Trial e criteri](roadmap.md#t04--prova-di-fattibilità-google-drive).
- **T06:** PR #11, sei template e test in Git; la versione dichiarata dal child Git è 1.1.0, la prova staging storica riguardava 1.1.1 (D41/D42). Confrontare manifest/baseline prima di un rilascio, senza presumere parità. Revisione visuale post-trasferimento, sei demo ed editing visuale aperti. Non ricreare proposte già esistenti.
- **T02a/T07:** nessun workflow GitHub Actions nell'albero esaminato. CI/CD, audit/mapping per scritture remote, promozione selettiva e autorizzazioni distinte da completare. T08/T09 aperti; T10–T15 non bloccanti.
- **Proposte private:** Home D25 approvata prima del trasferimento del child; proposte Home/Associazione/approfondimenti aggiornate l'8 dicembre. Riesame ultima revisione, accessi validatori, orari/periodo mostra, fonti e diritti pendenti. [Evidenze](assessment.md#revisione-privata-di-home-e-associazione).
- **Agent Operations:** V2.3 e strumenti metriche integrati (PR #12–#16); non sono un prerequisito per ulteriori incrementi editoriali.

## Prossimo work package

**T04/T05 — verificare il flusso editoriale locale già implementato**, senza nuova generalizzazione della CLI. Usare un contenuto sintetico o approvato, controllare media, generare preview, costruire snapshot e dry-run; rieseguire i test mirati. Se e solo se autorizzato e con installazione locale isolata verificata, applicare la bozza, ripetere per verificare idempotenza, verificare conflitto/drift e audit. Altrimenti consegnare esiti offline e piano di apply. Non usare staging o produzione per questo work package.

Successivamente chiudere T01/T01a/T01b e collaudare T03a in sola lettura con consenso distinto; completare T02a e i gate audit/mapping prima di scritture remote. In parallelo l'operatore può revisionare le pagine private e il tema già trasferito. Completare T04 per i media del pilot e T06 per il template scelto, poi T07/T08/T09. Non ripetere upload, censimenti o creazioni già riusciti. Il task esplicito può selezionare un diverso perimetro autorizzato.

Nessun test è stato rieseguito durante questa riconciliazione Git; non sono stati consultati WordPress, FTP, configurazioni reali o registri privati. La presenza dei test non equivale a un PASS corrente. Nessun nuovo consenso live deriva da questo documento.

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
