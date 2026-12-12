---
name: cdm-roadmap-selector
description: "Seleziona il prossimo incremento o prepara assessment di roadmap; non usare per task già esplicitamente delimitato."
---

# cdm-roadmap-selector

Assessment in sola lettura: consulta in modo mirato `docs/current-next-increment.md` e le sezioni pertinenti di `docs/roadmap.md`, unica roadmap autorevole. Puoi facoltativamente usare dalla root `py -3 -B scripts/agent-tools/task_packet.py --task roadmap` in una sola chiamata per raccogliere skill e fonti correnti. Se il packet supera il budget, restituisce `REVIEW_REQUIRED` o propone un incremento non coerente con le priorità documentate, torna alla lettura mirata dei documenti originali e fonda la scelta sulle priorità e sui gate lì indicati, senza supposizioni. Approfondisci solo le fonti necessarie anche per lacune o ambiguità; evita riletture di quanto già sufficiente. Il primo ID citato dal packet non prova una priorità fra track. Nessun preflight infrastrutturale o accesso live. Separa stato documentato, proposta e blocchi; esplicita vincoli di backup, autorizzazioni e gate pertinenti. Profilo Terra Low; modello/effort da runtime o /status, mai per deduzione. Non cambiare modello automaticamente. Rispetta AGENTS.md.
