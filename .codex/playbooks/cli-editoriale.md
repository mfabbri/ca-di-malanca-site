# CLI editoriale — fondazione offline e contratto successivo

## Diagnosi del diniego I/O Python su Windows

Il messaggio precedente «Trasporto HTTPS o JSON staging non valido» accorpava più errori. La diagnostica distingue ora fase e categoria senza mostrare URL, credenziali o corpi. Nel controllo osservato Python ha restituito I/O codice 13 nella sandbox. PowerShell ha verificato sito e account nello stesso contesto. Con Python 3.13 nel contesto autorizzato esterno alla sandbox, `staging-check` ha verificato sito, account e `edit_pages`. Questo confronto circoscrive il problema al contesto del processo Python. La specifica regola di sistema responsabile del diniego non è stata identificata.

### Ripresa

1. Usare un interprete supportato, per esempio `py -3.13`. Il comando `python` può selezionare una versione precedente a 3.11.
2. Risolvere l’indice tramite `CDM_SESSION_INDEX` senza stamparne il percorso. Verificare il target contro il vincolo indipendente dell’helper privato.
3. Riutilizzare l’esito di identità già valido. Se un nuovo controllo live è necessario e autorizzato, usare il contesto di esecuzione esterno approvato. Un diniego della sandbox richiede tale approvazione, non modifiche a TLS, ACL o credenziali.
4. Su altri errori fermarsi e classificare fase e categoria. Un errore I/O non dimostra un problema JSON. Non ripetere login o ruotare password per un diniego locale.

Il controllo di identità non legge pagine e non attesta isolamento SQL o autorizzazioni di scrittura. Il routing usa `rest_route` e gestisce l’indice protetto come descritto nel [playbook REST](wordpress-rest-sola-lettura.md).

## Verifica staging in sola lettura

Il comando `staging-check` verifica identità del sito, account e capability `edit_pages` con sole GET. Richiede Windows per importare il PSCredential DPAPI e un indice privato attendibile. `--expected-site` deve provenire da una destinazione staging verificata indipendentemente dall’indice, includendo il percorso esatto. Non ricavarlo dalla configurazione da verificare. `--live` autorizza esplicitamente le richieste HTTPS del controllo. Non usare dati di produzione.

```powershell
py -3.13 -m camalanca staging-check --expected-site '<base HTTPS staging verificata>' --live
```

Il comando restituisce solo esiti redatti. Non legge pagine o contenuti. La verifica del candidato T03a con una pagina specifica resta separata. In caso di `401 rest_not_logged_in` sull’indice anonimo si usa il controllo autenticato circoscritto al target fissato, come nel [playbook REST](wordpress-rest-sola-lettura.md). Non seguire redirect.

Per una pagina identificata e autorizzata separatamente è disponibile il controllo seguente.

```powershell
py -3.13 -m camalanca staging-page-check --expected-site '<base staging verificata>' --page-id <ID_AUTORIZZATO> --live
```

Il controllo verifica prima sito e account, poi legge solo ID e contenuto raw della pagina indicata. Non elenca altre pagine e restituisce soltanto esiti redatti. Il controllo della pagina di prova è riuscito anche live nel contesto autorizzato esterno alla sandbox. Il consenso a `staging-check` non autorizza la lettura di un’altra pagina.

Per la ripresa locale controllare prima `CDM_SESSION_INDEX` nel processo. Verificare che il file esista senza stamparne il percorso. Se presente, la CLI lo usa quando manca `--session-index`. Se assente, fermarsi e recuperare il riferimento privato dall’operatore. Il playbook REST indica come verificare il target tramite il vincolo indipendente dell’helper custodito. Conservare `--expected-site` esplicito dopo tale verifica e richiedere consenso specifico prima di `--live`.

I journal media e bozze sono servizi locali. Il ledger media per un uploader con target è vincolato all’installazione. Il journal bozze conserva intenti e riconciliazione in area privata. Prima di scritture reali servono backend persistente, backup, consenso specifico e gate T02a verificati. Nessun comando CLI applica scritture WordPress.

## Contesto storico T03

Per riusare l’accesso staging già verificato, custodia DPAPI, inventario e analisi blocchi, seguire [REST in sola lettura](wordpress-rest-sola-lettura.md). Helper diagnostici privati non sono la CLI implementata; non ripetere predisposizione credenziali o screening hosting per un nuovo incremento editoriale.

Stato: T02 approvato soltanto per T03 offline; package Python 3.11+ e comandi `doctor`, `pages list/get` implementati localmente con fixture HTTP obbligatorie. Runtime verificato: Python 3.13.17; nessuna dipendenza runtime esterna o installazione da rete. Codice/test non pubblicati nella PR documentale. [Riproduzione e limiti](../../docs/cli-offline.md). WP-CLI amministra un'installazione WordPress; questa CLI modella REST e non è WP-CLI.

Prima di implementare leggere T03–T07 in `docs/roadmap.md` e `docs/architecture.md`. T03 è fondazione offline con fixture sintetiche e HTTP simulato, subordinata all’approvazione T02 del perimetro; non richiede staging, CI/CD o WordPress locale funzionanti. T03a verifica l’integrazione read-only su staging dopo T01b e con consenso ai test live. T02a e audit/mapping persistenti restano gate prima delle scritture T04/T05; revisione e pubblicazione mantengono i gate T07. Per target/segreti leggere `docs/environments.md`.

Flusso: fonte approvata -> validazione metadati/diritti -> rendering e preview locale -> piano dry-run -> bozza staging autorizzata -> revisione mobile protetta -> manifest immutabile -> piano promozione -> bozza produzione autorizzata -> verifica -> pubblicazione separata autorizzata. Preview locale approssimativa finché non verificata in WordPress.

Nel solo T03, `doctor`, `pages list` e `pages get ID` usano `--config` e `--fixtures` espliciti. `--env` seleziona una configurazione fittizia. Gli incrementi successivi hanno aggiunto anteprima, piani bozze, riconciliazione e controlli di rilascio locali. Il comando separato `staging-check` è descritto sopra. Nessun comando CLI applica scritture WordPress.

Requisiti: HTTPS, identità/allowed origin validati, niente credenziali su redirect esterno; timeout, paginazione, errori chiari, nessun retry cieco di scritture ambigue. Identità stabile source_id con mapping separato per ambiente; nessun matching solo slug. Conflitto/revisione cambiata o audit non persistibile bloccano l'azione. MVP senza overwrite di pagine già pubblicate e senza cancellazione automatica. Remapping media, parent, URL e link prima della promozione.

Test futuri: HTTP simulato per auth, paginazione, MIME/dimensioni, idempotenza, conflitti, timeout ambigui, remapping, default dry-run, bozza senza pubblicazione e rifiuto di revisioni/approvazioni obsolete. Fixture sintetiche pubbliche; mai esportazioni reali. Mapping/audit e media riservati in storage persistente protetto esterno al Git pubblico; `.gitignore` è solo una difesa locale.
