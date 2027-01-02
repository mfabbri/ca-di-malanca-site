# Staging e CI/CD — procedura proposta

## Stato da riusare — riconciliazione 02/01/2027

T01 assessment circoscritto, identità/lettura staging T03a e controlli GitHub
T02a sono già verificati nel perimetro documentato. Non ripetere inventario,
accesso REST riuscito, controllo CI/ruleset o probe staging. T01a/T01b non
sono un invito a rifare l’assessment: restano soltanto lacune puntuali di
isolamento/capability da verificare se necessarie all’operazione proposta.

Per il probe production già eseguito consultare il record privato e non
avviare run duplicate. Se il gate richiede approvazione, la decisione spetta
all’approvatore. Il flusso FTP del tema è definito in D93: test locale,
PR/CI, dispatch esplicita a staging, review e approvazione production sullo
stesso ZIP. Workflow, runner isolato e backend durevole audit/mapping restano
da implementare. Riutilizzare host, percorsi e credenziale già custoditi
privatamente; non richiederli di nuovo. Il probe non è un deployment.

L’operatore conferma che il piano Register.it attuale non include SSH né SFTP.
Dato acquisito: non ripetere la verifica. FTP è il canale di propagazione
concordato per staging e produzione. Non ripetere lo screening hosting. Il
flusso automatizzato D93 governa dispatch, artefatto immutabile, backup,
verifica e recupero; non prevede trasferimenti manuali.

## Ripresa dopo la verifica dei gate

La configurazione GitHub è stata verificata in sola lettura. Il ruleset richiede il check strict, senza bypass rilevati. Gli ambienti ammettono solo main e hanno bypass amministrativo disabilitato. Production richiede un revisore e consente la self-review prevista dalla decisione operativa.

I probe staging senza deploy documentati sono riusciti. Per un probe production già eseguito consultare il registro privato. Non approvare l’environment con credenziali dell’agente e non avviare altre run.

Il probe non verifica il trasporto né la configurazione dei secrets. Il repository non contiene un workflow di deploy. FTP è il canale concordato per entrambi gli ambienti; la propagazione deve essere automatizzata senza passaggi manuali FTP/File Manager (D92), usando la credenziale comune (D91) e i target/percorsi già custoditi privatamente. Restano aperti implementazione e verifica del workflow automatizzato e backend operativo di audit/mapping. Le decisioni sul protocollo e sull’automazione non autorizzano un trasferimento specifico.

Per lo stato corrente seguire [incremento corrente](../../docs/current-next-increment.md). Nessun probe autorizza deployment o pubblicazione.

Per riusare l’accesso staging già verificato, custodia DPAPI, inventario e analisi blocchi, seguire [REST in sola lettura](wordpress-rest-sola-lettura.md). Helper diagnostici privati non sono la CLI implementata; non ripetere predisposizione credenziali o screening hosting per un nuovo incremento editoriale.

Nessun ambiente o workflow era stato creato in T00. Il piano corrente è confermato dall’operatore senza SSH/SFTP; FTP è stato scelto per staging e produzione. Non ripetere lo screening hosting. Leggere `docs/environments.md` e `docs/deployment.md` prima di provisioning, pipeline o promozione.

## Ricognizione manuale del pannello hosting — sola lettura

Quando manca un dato del provider, l’operatore può esplorare manualmente il pannello nel proprio browser. Questa ricognizione non sostituisce le prove storiche già registrate e non autorizza modifiche.

1. Dalla dashboard aprire **Web Hosting** e scegliere il prodotto da verificare. In **Panoramica** osservare runtime, percorso, accessi, database, spazio e autopatching; sono dichiarazioni del pannello, non prove di isolamento.
2. Esaminare i menu **Sito**, **Sicurezza** e **Avanzate**. Aprire solo sezioni necessarie alla domanda corrente e restare in sola lettura. Non selezionare creazione, eliminazione, clonazione, ripristino o sostituzione.
3. Se pertinente, controllare **Cartelle protette**, **Database**, **Domini e SSL** o **FTP**. Non dedurre privilegi SQL, TLS del trasporto o protezione WordPress dalle sole schermate di riepilogo.
4. Usare **File Manager** solo per una lista limitata di directory. Fermarsi davanti a file di configurazione o dati personali: non aprirli, scaricarli o condividerli.
5. Se serve controllare una pagina senza login, usare una finestra privata e annotare esplicitamente che il test era anonimo. Se invece si vede contenuto dopo una sessione autenticata, non registrarlo come accessibile anonimamente. Form di login e contenuto renderizzato in sessioni con stato cookie ignoto sono evidenze incompatibili: non risolvere la discrepanza per supposizione.
6. Conservare URL concreti, schermate, account, percorsi e risultati operativi nel registro privato fuori checkout/webroot. Nel repository documentare solo metodo, sintesi redatta, provenienza e limiti. Non ripetere login REST o predisposizione di credenziali storicamente riusciti se l’operazione corrente non richiede una nuova validazione.

1. T01 è concluso nel perimetro documentato; protocollo FTP concordato con D90 e automazione richiesta con D92. Non ripetere screening hosting o verifica SSH/SFTP. Provider solo per limiti non risolvibili dagli accessi dell’operatore o errori persistenti non diagnosticabili. T01a: verificare prima lo staging esistente, provisioning solo se necessario e autorizzato; staging remoto con HTTPS e preview mobile autenticata; un solo DB con prefissi e tabelle effettive distinti per decisione operatore D17; media scrivibili e identità applicative separati, privilegi SQL e residui accessi condivisi da verificare. Non richiedere un secondo DB come prerequisito. Nessun ripristino dell’intero DB condiviso per recuperare lo staging. Noindex aggiuntivo, non sostituisce autenticazione. Disabilitare email, webhook, analytics e altri effetti produzione; sanificare eventuali cloni autorizzati. Mai usare produzione come staging.
2. T01b: account minimi distinti, isolamento e autenticazione REST verificati anche attraverso la protezione browser. Se mancano credenziali, definire target, ruolo, custodia e revoca e richiedere autorizzazione specifica alla predisposizione; non crearle durante l’assessment in sola lettura. Nessun segreto in Git/chat/log/artifact. DEV locale non sostituisce staging.
3. T02a/D93: il ruleset `Protect main` impone PR e check `verify` strict; ogni modifica destinata a `main` passa da branch e PR, senza push diretto o bypass. PR/CI verifica il candidato e la CI riuscita su `main` produce lo ZIP da rilasciare. La dispatch staging seleziona run, commit e digest esatti; non basta il merge. Il trasferimento usa un runner privato isolato, riservato ai ref fidati, mai esposto a codice PR non fidato. Usare la credenziale FTP comune già custodita e accessi/percorsi registrati; nessuna nuova raccolta.
4. Verificare branch scope, bypass, approvazioni e self-review per ruleset ed environment. Stato verificato: `main` è l’unico branch ammesso per `staging` e `production` (nessun tag); admin bypass è disattivato in entrambi. `staging` non richiede reviewer; `production` richiede `mfabbri` ma `prevent_self_review=false` per decisione intenzionale dell’unico manutentore. L’approvazione production resta obbligatoria e deve usare la sessione dell’approvatore, separata da quella di Codex; ciò non implica credenziali FTP distinte tra staging e produzione. Codex non approva environment. Il ruleset richiede zero approvazioni PR per decisione intenzionale; `verify` resta obbligatorio. Non confondere la review PR con l’approvazione environment.
5. Il workflow `.github/workflows/environment-gate-probe.yml` è manuale e non esegue deployment: scegliere un solo environment, branch `main`; non richiede checkout, token con permessi, credenziali o secret. Avviarlo solo dopo autorizzazione specifica al run remoto. Per produzione il job resta in attesa dell’approvazione dell’environment; il probe attesta solo il gate GitHub, non il trasporto o il sito WordPress.
6. Codice: testare prima il commit nell’installazione WordPress locale distinta dal checkout e registrare commit/manifest. Confrontare quel manifest con l’artefatto CI; se il child theme differisce, ripetere le prove locali. Con dispatch, trasferire automaticamente lo ZIP immutabile a staging. Fare smoke test e review visiva, poi passare l’approvazione GitHub production e trasferire lo stesso ZIP/digest. Fare backup recuperabile prima di ogni target, verificare gli hash remoti e collaudare il rollback su staging. Tenere l’artefatto disponibile fino alla decisione production. Tema separato da contenuti e template DB; mai copiare il DB staging in produzione.
7. Contenuti: manifest con source/revisione/hash, renderer/tema, media/diritti/metadati e grafo riferimenti; approvazione legata all'hash. Dry-run rileva conflitti e remapping ID/URL. Promozione autorizzata crea solo bozza produzione; pubblicazione richiede consenso separato alla revisione esatta. Modifica dopo review invalida approvazione.
8. Audit redatto e mapping in backend duraturo protetto scelto in T02a; bloccare senza persistenza o identità verificabile. Riconciliare scritture ambigue, non cancellare automaticamente residui. Testare recupero revisioni e rollback tema su staging con autorizzazione.

T03 offline con HTTP simulato non attende staging/CI-CD; il controllo T03a di identità e lettura staging circoscritta è già concluso. Un nuovo target o test live richiede perimetro e consenso propri. Le dipendenze autorevoli restano in `docs/roadmap.md`.

Questi criteri non sono prova di infrastruttura operativa né autorizzazione a deployment/pubblicazione.
