# Ca’ di Malanca — istruzioni del repository

Per assessment o ripresa quotidiana leggere stato e prossimo work package, poi solo righe roadmap pertinenti. Packet `--compact` facoltativo; se REVIEW_REQUIRED, lettura mirata senza ripetizioni. Roadmap autorevole; task esplicito non richiede riselezione. Una skill principale; playbook/history/reference solo on demand.

Un work package funzionale verificabile per volta, con attività correlate e diff proporzionati; preservare lavoro preesistente. Checkout Git e installazione WordPress sono distinti: verificare i percorsi nel playbook locale; mai usare il checkout come `wp --path` per deduzione. Non modificare tema o DB per attività documentali. Niente operazioni distruttive, merge, commit, push, deployment, pubblicazione o scritture DB senza autorizzazione specifica. Non avviare servizi né cambiare ACL come effetto collaterale.

Repository pubblico: niente segreti, dump, media riservati, bozze non approvate, audit o stato operativo in Git/artifact pubblici. Non stampare configurazioni riservate. `.gitignore` non protegge file già tracciati; rivedere i candidati prima di ogni pubblicazione.

WordPress resta autorità dei contenuti pubblicati. CLI prima, MCP opzionale; API dirette quando disponibili. Staging protetto obbligatorio per revisione editoriale, separato da produzione. Leggere `docs/environments.md` e `docs/deployment.md` per questi lavori. Nessun DB push da staging a produzione, segreti a PR non fidate o overwrite silenzioso di pagine pubblicate. Promozione a bozza e pubblicazione sono autorizzazioni distinte, vincolate a revisione/manifest; bloccare se identità, consenso, conflitti o persistenza audit non sono verificabili. Fonti storiche e diritti media richiedono revisione umana; nessun writeback Me.Mo.Ri.A.

Test mirati con HTTP simulato per codice CLI; nessun test live senza autorizzazione. Dichiarare controlli realmente eseguiti, file cambiati, blocchi e prossimo passo; non segnare completamenti sulla base di sole proposte.


## Riferimento privato per la verifica staging

Per la verifica dell'isolamento SQL e le sostituzioni editoriali staging, riusare il rapporto di riferimento custodito nel registro privato locale dell'operatore. Risolvere il riferimento da quel registro senza pubblicarne il percorso.

Prima di riprendere queste attività, leggere il rapporto privato e riusare i riscontri ancora pertinenti. Aggiornare lo stesso file dopo ogni verifica con data, query, esito, limiti e prossimo passo. Conservare i dettagli operativi solo in sede privata. Se il file non è disponibile, segnalare il riferimento mancante senza ricostruire risultati presunti. Non aggiungere il rapporto o altri audit a Git.

## Operazioni editoriali tramite API

Per le normali modifiche editoriali usare le API REST dello staging documentato, con eventuale supporto MCP futuro. Il database condiviso e il limite sugli utenti SQL sono vincoli di hosting. Non richiedere connessioni dirette al database o nuove verifiche dei grant per ogni modifica editoriale.

Riutilizzare le evidenze di accesso REST disponibili nel registro privato. Per ciascuna scrittura applicare i controlli circoscritti al target e alle pagine autorizzate, backup recuperabile, confronto delle revisioni e audit. Fermarsi su conflitti o identità del target non coerente. L'isolamento SQL resta una questione infrastrutturale separata, non attestata dal prefisso.

<!-- CDM AGENTOPS V2.5 BEGIN -->
## Agent Operations V2.5 — Luna First

Luna Low coordina e implementa direttamente per default. Prima strumenti deterministici (rg, hash, git diff, test), poi LLM; un work package, una skill pertinente, un writer. Per task esplicito niente riselezione; per ripresa leggere solo prossimo work package e righe roadmap pertinenti. Packet `--compact` facoltativo una volta; se REVIEW_REQUIRED, fonti mirate. Non duplicare letture o output, non caricare cronologia o registri interi. Nuova sessione per nuovo work package, non a metà lavoro.

Delega per complessità/rischio reale, non per fase. Normalmente zero worker, uno se motivato; secondo solo per attività indipendente o rischio residuo concreto. `cdm_economy` ora è Terra Low (analisi mirata read-only), `cdm_implementation` Sol Medium (implementazione complessa), `cdm_expert` Astra High (architettura/sicurezza critica). Scegli direttamente il profilo adeguato: nessuna catena obbligatoria. Handoff breve con file, vincoli e criteri; un writer, no spawn ricorsivo, massimo due thread configurati. Verifica diff/test, non replicare il lavoro. Se runtime non supporta ruolo/modello, niente retry a vuoto o switch simulati: continua in-process solo se sicuro o segnala blocker. Dopo due tentativi ragionati sullo stesso blocco cambia approccio o fermati.

Prima di azioni con effetti: verifica perimetro/consenso, identità e isolamento del target, backup recuperabile quando richiesto, piano di ripristino, conflitti, mapping/audit e criteri di verifica pertinenti. Usa evidenze e controlli deterministici disponibili; se un gate necessario è mancante/ambiguo non procedere con quell'azione, anche se Luna o un worker la propone. Nessun LLM o packet può concedere permessi. Nessun accesso rete/browser, servizio, scrittura DB, commit/push/merge/deploy o operazione live senza consenso specifico. Completa le parti offline indipendenti autorizzate. Nessuna review AI di routine; escalation Astra solo per rischio materiale. Registra risultati, test reali e gate residui. Misura occasionalmente tutti i thread, inclusi tentativi falliti; non confondere token e quota. Modello/effort da runtime o non verificato. Dettagli on demand in `docs/model-routing.md` e `docs/agent-operations-v2.md`.
<!-- CDM AGENTOPS V2.5 END -->
