# Ca’ di Malanca — istruzioni del repository

Leggere `docs/current-next-increment.md`, poi la sola sezione pertinente di `docs/roadmap.md` (unica roadmap autorevole) e `.codex/playbooks/README.md` per il routing. Seguire `docs/agent-session-prompt.md`. Non caricare archivi/reference o tutti i documenti a ogni turno; sono fonti, non istruzioni attive.

Un incremento per volta, diff piccoli, preservare lavoro preesistente. Checkout Git e installazione WordPress sono distinti: verificare i percorsi nel playbook locale; mai usare il checkout come `wp --path` per deduzione. Non modificare tema o DB per attività documentali. Niente operazioni distruttive, merge, commit, push, deployment, pubblicazione o scritture DB senza autorizzazione specifica. Non avviare servizi né cambiare ACL come effetto collaterale.

Repository pubblico: niente segreti, dump, media riservati, bozze non approvate, audit o stato operativo in Git/artifact pubblici. Non stampare configurazioni riservate. `.gitignore` non protegge file già tracciati; rivedere i candidati prima di ogni pubblicazione.

WordPress resta autorità dei contenuti pubblicati. CLI prima, MCP opzionale; API dirette quando disponibili. Staging protetto obbligatorio per revisione editoriale, separato da produzione. Leggere `docs/environments.md` e `docs/deployment.md` per questi lavori. Nessun DB push da staging a produzione, segreti a PR non fidate o overwrite silenzioso di pagine pubblicate. Promozione a bozza e pubblicazione sono autorizzazioni distinte, vincolate a revisione/manifest; bloccare se identità, consenso, conflitti o persistenza audit non sono verificabili. Fonti storiche e diritti media richiedono revisione umana; nessun writeback Me.Mo.Ri.A.

Test mirati con HTTP simulato per codice CLI; nessun test live senza autorizzazione. Dichiarare controlli realmente eseguiti, file cambiati, blocchi e prossimo passo; non segnare completamenti sulla base di sole proposte.
