# Agent Operations V2.2 — Ca’ di Malanca

12/12/2026 — Procedura operativa; non modifica roadmap, consensi o gate esistenti.

## Avvio e contesto
1. AGENTS.md è il contratto iniziale. Per assessment consultare in modo mirato i documenti originali; il packet è facoltativo: `py -3 -B scripts/agent-tools/task_packet.py --task roadmap` in un’unica chiamata include skill e fonti correnti, senza riepiloghi inventati. Se il packet supera il budget, restituisce `REVIEW_REQUIRED` o propone un incremento non coerente con le priorità documentate, tornare alla lettura mirata dei documenti originali; `docs/roadmap.md` resta l’unica roadmap autorevole. Evitare riletture di quanto già sufficiente; approfondire solo lacune, ambiguità, priorità o gate pertinenti. Il comando può anche essere eseguito direttamente da PowerShell per una lettura deterministica senza LLM. Per task esplicito non rileggere roadmap e documenti trasversali salvo dipendenze o gate pertinenti.
2. Preflight solo quando necessario: `py -3 scripts/agent-tools/preflight.py --scope git` per Git; `--scope wordpress` per versioni locali; `--scope all` per diagnostica completa. Nessun preflight infrastrutturale per assessment puramente documentale.
3. Selezionare una sola skill principale; aprire il playbook indicato soltanto nelle sezioni necessarie. Caricare assessment e decision log solo per una lacuna concreta. Non riaprire raw, dump, media, history o registro privato per default.
4. Usare diff/stat, sezioni Markdown esatte e output limitati; il task packet ha un budget di 16.000 caratteri (non token), senza troncamento silenzioso; in caso di test fallito conservare il log localmente fuori checkout/webroot e leggere solo errori pertinenti. Non ripetere una prova già valida per lo stesso target/revisione, salvo drift o criterio di uscita.
5. Chiudere con esito, file, test realmente eseguiti, blocchi, prossimo passo. Aggiornare solo il documento autorevole pertinente. Nessuna riscrittura automatica della roadmap.

## Budget documentale indicativo
Selezione 2k; documentazione 5k; fix 8k; incremento 15k; architettura 30k token. Sono obiettivi iniziali, non limiti di sicurezza o contesto totale. Motivare espansioni necessarie. Riusa la sessione per attività coerenti nello stesso incremento; usare /status e /compact se disponibili; nuovo thread per obiettivo diverso, con handoff di massimo 15 righe. Non cancellare evidenze o autorizzazioni dalla sintesi.

## Autorizzazioni
Letture repo e test offline pertinenti, modifiche locali reversibili espressamente comprese nel task: procedere senza chiedere nuovamente consenso, rispettando sandbox e regole più restrittive esistenti. La diagnosi locale che carica WordPress può eseguire plugin/MU-plugin: non classificarla automaticamente come innocua. Non avviare servizi, cambiare ACL, aggiornare core/plugin, importare DB o usare rete senza perimetro autorizzato. REST staging GET solo entro consenso specifico ancora valido; scritture, commit, push, merge, deploy, produzione e pubblicazione conservano i gate originali. Nessun consenso storico è riutilizzabile fuori dal suo perimetro. Il browser dell'agente resta escluso. Non bypassare sandbox o approvazioni.

## Routing e misura
Default Terra Low; aprire `docs/model-routing.md` solo per scelta/escalation e `docs/token-budget.md` per misurazioni. I profili sono raccomandazioni: nessuna skill cambia il modello della sessione. Non introdurre subagent di default; un solo worker con compito disgiunto e output breve se autorizzato e utile. Mai delegare mutazioni live. Non usare un secondo modello per ogni verifica.

## Benchmark locale
`benchmark.py` raccoglie e confronta le metriche dei turni esplicitamente identificati; non avvia modelli e non importa log grezzi. Registro privato fuori checkout/webroot, review funzionale umana, gruppi omogenei, mediana e range. Consultare `docs/token-budget.md` per i comandi e i target. Il packet non altera roadmap né autorizzazioni.

## Riferimenti OpenAI consultati (V2.1)
- https://developers.openai.com/api/docs/guides/model-selection
- https://developers.openai.com/cookbook/examples/codex/iterating-development-workflows-with-codex
- https://developers.openai.com/blog/eval-skills
- https://developers.openai.com/api/docs/guides/reasoning
- https://developers.openai.com/api/docs/guides/latest-model
Le API e Codex possono avere cataloghi e configurazioni diversi: verificare il client installato.
