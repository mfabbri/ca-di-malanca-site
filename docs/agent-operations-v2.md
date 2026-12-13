# Agent Operations V2.5 — Ca’ di Malanca

13/12/2026. Sostituisce V2.3/V2.4 per routing, contesto e granularità; non cambia roadmap, consensi, sandbox o gate operativi.

## Sessione per obiettivo funzionale

- Task esplicito: non riselezionare roadmap. Per ripresa quotidiana leggere il prossimo work package in `current-next-increment.md` e righe pertinenti di `roadmap.md`; allargare a evidenze e gate solo quando necessario. Se utile, packet `--compact` una volta. Con REVIEW_REQUIRED, incompletezza o ambiguità leggere le fonti mirate. Il packet non autorizza operazioni.
- Un risultato verificabile, più attività correlate quando disponibili, senza inventare attività. Eseguire, testare, correggere e registrare esito nello stesso ciclo. Non interrompere a ogni micro-fix; completare le parti indipendenti autorizzate. `/goal` solo se disponibile e avviato dall'operatore; altrimenti turno ordinario. Stop al risultato verificato, blocker effettivo, decisione materiale irreversibile, gate indispensabile, stop/pause o limite del client/quota. Dopo due tentativi ragionati sullo stesso blocco cambiare approccio o fermarsi. Non estendere il task implicitamente.
- Nuovo work package: preferire sessione nuova con checkpoint (obiettivo, stato, file/test, gate, prossimo passo). Non azzerare contesto a metà di un lavoro utile. Report finale breve: risultati verificati, file, test, blocchi e prossimo incremento; nessuna duplicazione di documentazione.

## Contesto e routing

Luna Low esegue direttamente per default. Terra (ruolo storico `cdm_economy`) per analisi intermedia, Sol per implementazione complessa, Astra per rischio critico; escalation diretta, nessuna catena obbligatoria. Scegliere una skill principale per il lavoro; playbook, storia, reference e procedure solo on demand. Preflight solo per lacuna concreta. Preferire `rg`, sezioni esatte, diff/stat e output di test compatti; evitare dump/log/raw/media, riletture di file invariati e riesecuzioni senza drift. Budget indicativo per selezione: 2k token documentali, non vincolo di correttezza o contesto runtime. Gate indispensabili hanno priorità sul budget.

Applicare `model-routing.md`: zero worker di default, uno se giustificato, secondo solo con motivazione, un writer, no spawn ricorsivo. Valutare per work package, non per fase. Il coordinatore controlla diff/test e non ripete l'analisi. Se il worker non è disponibile, fallback sicuro e dichiarato; niente switch simulati. Test deterministici prima della review AI selettiva.

## Autorizzazioni

Letture repo, test offline pertinenti e modifiche locali reversibili espressamente comprese nel task: procedere senza chiedere nuovamente consenso, rispettando sandbox e regole più restrittive esistenti. La diagnosi locale che carica WordPress può eseguire plugin/MU-plugin: non classificarla automaticamente come innocua. Non avviare servizi, cambiare ACL, aggiornare core/plugin, importare DB o usare rete senza perimetro autorizzato. REST staging GET solo entro consenso specifico ancora valido; scritture, commit, push, merge, deploy, produzione e pubblicazione conservano i gate originali. Nessun consenso storico è riutilizzabile fuori dal suo perimetro. Il browser dell'agente resta escluso. Non bypassare sandbox o approvazioni. Nessun subagent può estendere i permessi del coordinatore; niente mutazioni live delegate. Sandbox workspace-write solo se già autorizzata; non cambiare policy per eliminare prompt del client.

Prima di azioni con effetti verificare perimetro e consenso, identità/isolamento, backup recuperabile se richiesto, piano di ripristino, conflitti, mapping/audit e controlli applicabili. Riutilizzare evidenze valide e verifiche deterministiche; se un gate necessario manca o è ambiguo, bloccare solo quell’azione. Nessuna autocertificazione del modello, nessun bypass per ridurre token.

## Misura

Misurazione occasionale, non obbligatoria per chiudere una sessione. Misurare token/calls/tempo, interventi umani, qualità e lavoro funzionale concluso. Per multi-agent includere tutti i log distinti del work package (anche tentativi falliti); i log del solo coordinatore non rappresentano il costo totale. Vedi `token-budget.md`. Non ridurre verifiche/gate per raggiungere target.

Fonti di riferimento già usate dal progetto: https://developers.openai.com/codex/subagents ; https://developers.openai.com/codex/config-reference . Verificare disponibilità nel client/account.
