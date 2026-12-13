# Routing modelli — V2.3 (12/12/2026)

Routing operativo mediante subagent Codex nativi; non una raccomandazione di cambio manuale. Terra Low resta il modello della sessione principale (`gpt-6.1-terra`, `low`). Per attività non banali, il coordinatore chiama lo strumento nativo di spawn con il nome esatto del ruolo (agent_type o campo equivalente esposto dal client), attende, valida e chiude il worker. Non simulare la delega in testo e non usare processi `codex exec` annidati.

| Profilo | Esecutore | Modello / effort | Quando |
|---|---|---|---|
| deterministic | script | nessuno | inventario, hash, lint, test, versioni |
| default | coordinatore | gpt-6.1-terra / low | priorità, integrazione, piccoli fix e decisioni ordinarie |
| economy | cdm_economy | gpt-6-luna / low | lotto significativo di sintesi, inventario, classificazione, doc meccanica o esplorazione mirata |
| implementation | cdm_implementation | gpt-6.2-sol / medium | modifica multi-file, PHP/Python/Gutenberg non banale, test e debug |
| expert | cdm_expert | gpt-6.3-astra / high | architettura, auth, sicurezza, diagnosi difficile dopo tentativi ragionati; solo analisi/proposta |

## Decisione ed esecuzione
- Lavoro banale più rapido in-process: niente agent per una singola lettura/comando. Per lotto semplice sostanziale usa cdm_economy (downgrade); per implementazione non banale usa cdm_implementation (upgrade); per problema trasversale/critico o diagnosi bloccata usa cdm_expert. Non limitarti a suggerire `/model`. Per ogni fase significativa valuta il profilo; dopo una delega ritorna al coordinatore e seleziona di nuovo il profilo successivo, anche verso il basso. Non usare Astra per semplice review finale o per superare una quota.
- Handoff: obiettivo, file/simboli, vincoli e gate, criteri di verifica, formato risposta breve. Il coordinatore possiede il piano e integra/verifica; un solo writer alla volta, massimo due agenti contemporanei per lavori indipendenti, niente spawn ricorsivi. Nessun worker avvia servizi, accede alla rete/WordPress, modifica DB, effettua Git write o richiede ampliamento permessi. Nessun corpus privato o segreto nel handoff.
- Se modello/effort non supportato: economy -> Terra; implementation -> Terra per lavoro gestibile, altrimenti diagnosi esperta se disponibile e utile; expert -> Sol per analisi gestibile o blocker motivato. Non riprovare indiscriminatamente né dichiarare un modello non verificato. Se multi-agent indisponibile, esegui il lavoro sicuro nel coordinatore e segnala degradazione; per lavoro che richiede capacità indisponibile, blocco circoscritto. Modello ed effort effettivi da metadati runtime, /status nel thread figlio o log del figlio; altrimenti segnare non verificato.

La disponibilità dei modelli e degli effort va verificata nel runtime.
