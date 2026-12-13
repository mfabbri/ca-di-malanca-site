# Routing modelli — V2.5 Luna First (13/12/2026)

Default di progetto: `gpt-6-luna`, `low`. Luna coordina e implementa il lavoro ordinario; scelta per capacità e rischio, non per fase. Nessuna modifica delle autorizzazioni. Verificare modello/effort effettivi nei metadati runtime, /status o log; altrimenti non verificato.

| Profilo | Esecutore | Modello / effort | Quando |
|---|---|---|---|
| deterministic | script | nessuno | inventario, hash, lint, test, versioni |
| default | coordinatore | gpt-6-luna / low | assessment, documentazione, fix e incrementi locali gestibili |
| intermediate | cdm_economy | gpt-6.1-terra / low | ambiguità di requisiti, diagnosi circoscritta, analisi read-only oltre Luna |
| implementation | cdm_implementation | gpt-6.2-sol / medium | implementazione complessa, regressione non risolta, integrazione trasversale |
| expert | cdm_expert | gpt-6.3-astra / high | auth, isolamento, sicurezza, architettura critica o diagnosi difficile; sola analisi/proposta |

Il nome storico `cdm_economy` è mantenuto per compatibilità con gli spawn nativi; non è più Luna e non è un writer.

## Decisione ed esecuzione

- Zero worker di default. Una scelta per work package; riconsiderare solo se emerge un rischio/blocco nuovo. Non fare downgrade/upgrade per ogni fase, singola lettura, semplice test o review finale. Luna non deve delegare per principio; nessuna catena Luna → Terra → Sol → Astra. Scegli direttamente il worker adeguato. Se il lavoro è deterministico, usare strumenti senza delega.
- Di norma massimo un worker cumulativo; secondo soltanto con motivazione concreta, massimo due thread configurati, un writer alla volta, no spawn ricorsivo. Handoff breve con obiettivo, file/simboli, gate, criteri e risposta breve; niente cronologia integrale, segreti o corpus privato. Spawn nativo se disponibile, attendere, validare diff/test ed esito, chiudere. Non simulare deleghe, non invocare `codex exec` annidato, non chiedere `/model` per task ordinari.
- Il coordinatore verifica risultati e test deterministici, senza rifare analisi o implementazione. Review AI indipendente solo per rischio materiale o test insufficienti. Astra non è un revisore standard né rimedio alle quote. Dopo due tentativi ragionati sullo stesso blocco cambiare approccio, delegare se giustificato, o dichiarare blocker.
- Worker: nessuna rete/WordPress, avvio servizi, DB, browser, credenziali, Git write, ampliamento permessi o alterazione di policy. I gate del coordinatore restano intatti. Backup, target, consenso, conflitti e audit non sono deducibili dall'autodescrizione del modello. Verificare evidenze pertinenti prima di ogni azione con effetti; in caso di dubbio fail closed. I test sintetici non attestano sicurezza live.
- Fallback: Terra indisponibile -> Luna se sicuro, altrimenti Sol per analisi gestibile o blocker; Sol indisponibile -> Luna per lavoro gestibile, altrimenti diagnosi esperta utile o blocker; Astra indisponibile -> Sol solo per analisi gestibile, altrimenti blocker. Nessun retry indiscriminato. Se Luna non è disponibile all'avvio o il client non accetta il modello, l'operatore può avviare una nuova sessione Terra Low (non simulare switch in un thread esistente). Non dichiarare modelli/effort non verificati.

Misurare work package conclusi, interventi umani e costo complessivo dei thread, inclusi tentativi falliti. Vedi `token-budget.md` per metodo e limiti.
