# Staging e CI/CD — procedura proposta

## Ripresa dopo la verifica dei gate

La configurazione GitHub è stata verificata in sola lettura. Il ruleset richiede il check strict, senza bypass rilevati. Gli ambienti ammettono solo main e hanno bypass amministrativo disabilitato. Production richiede un revisore e consente la self-review prevista dalla decisione operativa.

Il probe staging senza deploy è riuscito. Il probe production è stato avviato e all’ultima lettura risultava pending senza job o approvazioni esposti dall’API. Verificarne l’esito nella sessione dell’operatore. Non approvare l’environment con le credenziali dell’agente e non avviare run duplicate per il solo stato pending.

Il probe non verifica il trasporto di deploy. Non risultavano segreti configurati negli ambienti o nel repository. Metodo di deploy, custodia separata e backend operativo di audit/mapping restano aperti. L’eccezione FTP storica era limitata a una prova autorizzata. Non riutilizzarla come autorizzazione generale.

Per lo stato corrente seguire [incremento corrente](../../docs/current-next-increment.md). Nessun probe autorizza deployment o pubblicazione.

Per riusare l’accesso staging già verificato, custodia DPAPI, inventario e analisi blocchi, seguire [REST in sola lettura](wordpress-rest-sola-lettura.md). Helper diagnostici privati non sono la CLI implementata; non ripetere predisposizione credenziali o screening hosting per un nuovo incremento editoriale.

Nessun ambiente o workflow creato in T00. Leggere `docs/environments.md` e `docs/deployment.md` prima di provisioning, pipeline o promozione; consultare `docs/assessment.md` per i blocchi T01. Non assumere che Register.it offra SSH, SFTP o staging nel piano attuale.

## Ricognizione manuale del pannello hosting — sola lettura

Quando manca un dato del provider, l’operatore può esplorare manualmente il pannello nel proprio browser. Questa ricognizione non sostituisce le prove storiche già registrate e non autorizza modifiche.

1. Dalla dashboard aprire **Web Hosting** e scegliere il prodotto da verificare. In **Panoramica** osservare runtime, percorso, accessi, database, spazio e autopatching; sono dichiarazioni del pannello, non prove di isolamento.
2. Esaminare i menu **Sito**, **Sicurezza** e **Avanzate**. Aprire solo sezioni necessarie alla domanda corrente e restare in sola lettura. Non selezionare creazione, eliminazione, clonazione, ripristino o sostituzione.
3. Se pertinente, controllare **Cartelle protette**, **Database**, **Domini e SSL** o **FTP**. Non dedurre privilegi SQL, TLS del trasporto o protezione WordPress dalle sole schermate di riepilogo.
4. Usare **File Manager** solo per una lista limitata di directory. Fermarsi davanti a file di configurazione o dati personali: non aprirli, scaricarli o condividerli.
5. Se serve controllare una pagina senza login, usare una finestra privata e annotare esplicitamente che il test era anonimo. Se invece si vede contenuto dopo una sessione autenticata, non registrarlo come accessibile anonimamente. Form di login e contenuto renderizzato in sessioni con stato cookie ignoto sono evidenze incompatibili: non risolvere la discrepanza per supposizione.
6. Conservare URL concreti, schermate, account, percorsi e risultati operativi nel registro privato fuori checkout/webroot. Nel repository documentare solo metodo, sintesi redatta, provenienza e limiti. Non ripetere login REST o predisposizione di credenziali storicamente riusciti se l’operazione corrente non richiede una nuova validazione.

1. T01: verificare prodotto/trasporto hosting, controlli GitHub e capacità disponibili prima con accessi operatore e documentazione contrattuale, senza cambiamenti. Provider solo per limiti non risolvibili da tali accessi o errori persistenti non diagnosticabili. T01a: verificare prima lo staging esistente, provisioning solo se necessario e autorizzato; staging remoto con HTTPS e preview mobile autenticata; un solo DB con prefissi e tabelle effettive distinti per decisione operatore D17; media scrivibili e identità applicative separati, privilegi SQL e residui accessi condivisi da verificare. Non richiedere un secondo DB come prerequisito. Nessun ripristino dell’intero DB condiviso per recuperare lo staging. Noindex aggiuntivo, non sostituisce autenticazione. Disabilitare email, webhook, analytics e altri effetti produzione; sanificare eventuali cloni autorizzati. Mai usare produzione come staging.
2. T01b: account minimi distinti, isolamento e autenticazione REST verificati anche attraverso la protezione browser. Se mancano credenziali, definire target, ruolo, custodia e revoca e richiedere autorizzazione specifica alla predisposizione; non crearle durante l’assessment in sola lettura. Nessun segreto in Git/chat/log/artifact. DEV locale non sostituisce staging.
3. T02a: il ruleset `Protect main` impone PR e check `verify` strict sul branch predefinito; ogni modifica destinata a `main`, inclusi codice e playbook, passa da un branch di lavoro e PR. Non fare push diretto né usare bypass. CI su PR: lint/schema/test simulati e artifact del solo tema. Nessun segreto live nelle PR; un deployment staging può partire solo da ref fidato, autorizzazione scoped, concorrenza serializzata e segreti dell'ambiente. Non eseguire codice PR non fidato con segreti, neppure tramite `pull_request_target`.
4. Verificare branch scope, bypass, approvazioni e self-review per ruleset ed environment. Stato verificato: `main` è l’unico branch ammesso per `staging` e `production` (nessun tag); admin bypass è disattivato in entrambi. `staging` non richiede reviewer; `production` richiede `mfabbri` ma `prevent_self_review=false` per decisione intenzionale dell’unico manutentore. L’approvazione production resta obbligatoria e deve usare credenziali separate da quelle di Codex; Codex non approva environment. Il ruleset richiede zero approvazioni PR per decisione intenzionale; `verify` resta obbligatorio. Non confondere la review PR con l’approvazione environment. Se una policy futura richiede revisione indipendente, rivedere la configurazione. Se manca un gate tecnicamente efficace, usare esecuzione separata controllata dall'operatore; credenziali produzione assenti dal percorso automatico staging.
5. Il workflow `.github/workflows/environment-gate-probe.yml` è manuale e non esegue deployment: scegliere un solo environment, branch `main`; non richiede checkout, token con permessi, credenziali o secret. Avviarlo solo dopo autorizzazione specifica al run remoto. Per produzione il job resta in attesa dell’approvazione dell’environment; il probe attesta solo il gate GitHub, non il trasporto o il sito WordPress.
6. Codice: validare artifact/versione su staging, approvare lo stesso artifact immutabile per produzione, conservare precedente versione e rollback. Tema separato da contenuti e template DB; mai copiare il DB staging in produzione.
7. Contenuti: manifest con source/revisione/hash, renderer/tema, media/diritti/metadati e grafo riferimenti; approvazione legata all'hash. Dry-run rileva conflitti e remapping ID/URL. Promozione autorizzata crea solo bozza produzione; pubblicazione richiede consenso separato alla revisione esatta. Modifica dopo review invalida approvazione.
8. Audit redatto e mapping in backend duraturo protetto scelto in T02a; bloccare senza persistenza o identità verificabile. Riconciliare scritture ambigue, non cancellare automaticamente residui. Testare recupero revisioni e rollback tema su staging con autorizzazione.

T03 offline con HTTP simulato non attende staging/CI-CD; T03a richiede T01b e consenso ai test live, senza scritture. Le dipendenze autorevoli restano in `docs/roadmap.md`.

Questi criteri non sono prova di infrastruttura operativa né autorizzazione a deployment/pubblicazione.
