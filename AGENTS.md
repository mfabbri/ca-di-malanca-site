# Ca’ di Malanca — istruzioni del repository

Per assessment o scelta incremento consulta in modo mirato i documenti originali; puoi facoltativamente usare `py -3 -B scripts/agent-tools/task_packet.py --task roadmap` (una chiamata shell; include skill e fonti correnti). Se il packet supera il budget, restituisce `REVIEW_REQUIRED` o propone un incremento non coerente con le priorità documentate, torna alla lettura mirata dei documenti originali. Se ambiguo o incompleto approfondisci solo le fonti necessarie; `docs/roadmap.md` resta l’unica roadmap autorevole. Per task esplicito non rieseguire la selezione salvo dipendenze o gate pertinenti. Scegli una skill principale; indice playbook e procedura sessione solo on demand. Non caricare archivi/reference o tutti i documenti a ogni turno.

Un incremento per volta, diff piccoli, preservare lavoro preesistente. Checkout Git e installazione WordPress sono distinti: verificare i percorsi nel playbook locale; mai usare il checkout come `wp --path` per deduzione. Non modificare tema o DB per attività documentali. Niente operazioni distruttive, merge, commit, push, deployment, pubblicazione o scritture DB senza autorizzazione specifica. Non avviare servizi né cambiare ACL come effetto collaterale.

Repository pubblico: niente segreti, dump, media riservati, bozze non approvate, audit o stato operativo in Git/artifact pubblici. Non stampare configurazioni riservate. `.gitignore` non protegge file già tracciati; rivedere i candidati prima di ogni pubblicazione.

WordPress resta autorità dei contenuti pubblicati. CLI prima, MCP opzionale; API dirette quando disponibili. Staging protetto obbligatorio per revisione editoriale, separato da produzione. Leggere `docs/environments.md` e `docs/deployment.md` per questi lavori. Nessun DB push da staging a produzione, segreti a PR non fidate o overwrite silenzioso di pagine pubblicate. Promozione a bozza e pubblicazione sono autorizzazioni distinte, vincolate a revisione/manifest; bloccare se identità, consenso, conflitti o persistenza audit non sono verificabili. Fonti storiche e diritti media richiedono revisione umana; nessun writeback Me.Mo.Ri.A.

Test mirati con HTTP simulato per codice CLI; nessun test live senza autorizzazione. Dichiarare controlli realmente eseguiti, file cambiati, blocchi e prossimo passo; non segnare completamenti sulla base di sole proposte.


<!-- CDM AGENTOPS V2.2 BEGIN -->
## Agent Operations V2.2

Default Terra Low; routing/escalation on demand. Per assessment roadmap il packet è facoltativo: `py -3 -B scripts/agent-tools/task_packet.py --task roadmap` in una sola chiamata shell (include skill, stato e sezione esatta). Se supera il budget, restituisce `REVIEW_REQUIRED` o propone un incremento non coerente con le priorità documentate, torna alla lettura mirata dei documenti originali. Evita riletture di quanto già sufficiente; approfondisci solo lacune, ambiguità, priorità o gate pertinenti. Non usare preflight infrastrutturale per assessment. Per task esplicito scegli una skill principale e il playbook pertinente. Gate invariati. Riferimenti: `docs/agent-operations-v2.md`, `docs/model-routing.md`, `docs/token-budget.md`, `docs/xampp-migration-20261212.md` solo on demand.
<!-- CDM AGENTOPS V2.2 END -->
