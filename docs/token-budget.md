# Token budget e valutazione — V2.2

Baseline osservate il 12/12/2026: assessment identico, effort low, nessun accesso live. Confronti storici indicativi; un solo run per variante, cache e modalità daemon differenti.

| Run | CLI | Playbook / modello | Totali | Input cached | Input uncached | Output | Ultimo input | Chiamate | Secondi |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| B01 | 0.160.0 | V2 / Terra | 64982 | 46208 | 18216 | 558 | 25139 | 3 | 16 |
| B02 | 0.160.0 | V2.1 / Terra | 71431 | 44032 | 26900 | 499 | 26686 | 3 | — |
| B03 | 0.177.3 | V2.1 / Terra | 61139 | 49920 | 10766 | 453 | 22491 | 3 | 13 |
| B04 | 0.177.3 | V2.1 / Sol 6.2 | 63619 | 45184 | 18024 | 411 | 22743 | 3 | 13 |
| B05 | 0.177.3 | V2.1 / Luna | 59030 | 41856 | 16776 | 398 | 21920 | 3 | 12 |

B01: solo turno 1, non 90.430 token dell'intera sessione. B02 senza daemon; B01/B03 con daemon. B03 è la nuova baseline operativa. Obiettivi V2.1: dimezzati documenti (8→4), preflight inutile evitato; target totale ≤45k e ultimo input ≤18k non raggiunti in B03. B03 uncached −40,9% vs B01, ma non attribuibile interamente al playbook. Quota Plus non deducibile dai token. B05 omette backup, dunque non sostituisce Terra per decisioni operative.

## Target sperimentali V2.2

- B03 → ≤40.000 token cumulativi, ≤8.000 uncached, ≤18.000 input ultima chiamata, ≤2 chiamate, ≤10 s. Nessuna regressione funzionale o gate omesso. Non sono risultati già ottenuti.
- Task packet facoltativo: un solo comando se usato; limite iniziale 16.000 caratteri, non token. Se supera il budget, restituisce `REVIEW_REQUIRED` o propone un incremento non coerente con le priorità documentate, tornare alla lettura mirata dei documenti originali. Il parser non tronca; per lacune o ambiguità consultare solo i passaggi indispensabili. Preferire output strutturati brevi, `git diff --stat` e test mirati. Non omettere verifiche necessarie per rispettare un target.
- Budget documentali indicativi di progetto: selezione 2k token, documentazione 5k, fix 8k, incremento 15k, architettura 30k. L'overhead runtime e gli strumenti non sono interamente controllabili.

## Misurazione ripetibile

Usare lo stesso task, dati, client, modello/effort, daemon, condizioni operative; nuove sessioni per misure indipendenti; almeno tre ripetizioni per variante quando sostenibile, mediana e range. Annotare /status, durata, skill, documenti, correttezza, consensi. Le cache possono differire; non tentare di forzarle. Per altri casi: fix CSS, CLI offline, piano release, rifiuto scrittura non autorizzata. Valutare qualità e gate oltre ai token. Per benchmark isolato non cambiare roadmap o interagire con WordPress.

`usage.py` V2.1 resta invariato: `py -3 -B scripts/agent-tools/usage.py <log.jsonl> --turn 1`; `--format csv` e `--compare <altro-log.jsonl>` per analisi locali. Fonte primaria token_usage_record; token_count come riconciliazione/fallback; mai sommare entrambe. Cached sottoinsieme input, reasoning sottoinsieme output. Dati mancanti = null, conflitti = review_required. Effort da runtime se presente, altrimenti /status; non dedurre dall'autodescrizione.

`benchmark.py` V2.2 automatizza ricerca esatta del log per ID, selezione del turno, verifica riconciliazione e modello/effort, registrazione e statistiche. Non avvia Codex, non esporta prompt/risposte, non seleziona il log più recente per supposizione. Esempio PowerShell dalla root (ID e durata osservati; usare review pass solo dopo verifica manuale di qualità e gate):

```powershell
$registry = 'D:\backup-xampp\agentops-benchmarks\runs.json'
py -3 -B scripts/agent-tools/benchmark.py --registry $registry collect --session-id '<UUID>' --turn 1 --task roadmap --variant v22 --client 0.177.3 --daemon on --model gpt-6.1-terra --effort low --duration 10 --review pass
py -3 -B scripts/agent-tools/benchmark.py --registry $registry summary
py -3 -B scripts/agent-tools/benchmark.py --registry $registry summary --format csv
py -3 -B scripts/agent-tools/benchmark.py --registry $registry compare --baseline v21 --candidate v22
```

La variante v21 deve essere stata raccolta nello stesso registro con task/client/daemon/modello/effort identici; altrimenti il confronto è rifiutato. Le statistiche includono solo run `pass`, ma contano separatamente `fail` e `pending`. Scegliere review dopo l'esecuzione; un turno già registrato non può essere duplicato. Nessun dato grezzo, UUID o percorso log viene esportato; chiave hash del turno e metadati minimi restano nel registro privato. Non aggiungere registro/log a Git/webroot. Il confronto non equivale a quota o costo. Conservare output privati, non cambiare gate o forzare un target.

Riferimenti di metodo V2.1: https://developers.openai.com/blog/eval-skills ; https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra .


## V2.4 — Token Saver (storico, sostituito da V2.5)

Terra Low single-agent di default, delega per work package solo quando giustificata. Packet `--compact` facoltativo: meno evidenze storiche, stesse regole globali e vincoli correnti, righe degli incrementi del work package. Aprire dettagli/gate necessari on demand. Il limite resta in caratteri, non token: 9.000 in modalità compatta, 16.000 in modalità completa, modificabile esplicitamente con --max-chars.

Per assessment equivalente mantenere i target B03/V2.2 (40k totali, 8k uncached, 18k ultimo input), almeno tre prove comparabili con review della qualità. Per implementazione misurare token per risultato verificato, includendo worker, tentativi e regressioni. Nessuna promessa di risparmio o conversione in quota Plus.

Aggregazione locale, esplicita e senza esportare log/ID: `py -3 -B scripts/agent-tools/work_package_usage.py --parent <log.jsonl> --worker <figlio.jsonl>` (ripetere `--worker` per ogni thread). Solo log completi e distinti di sessioni dedicate allo stesso work package; il tool non scopre automaticamente i figli e non certifica la completezza dell'elenco. Non sommare un contatore già aggregato lato runtime; verificare la semantica dei log. Rifiuta sessioni duplicate, marker mancanti o metriche non riconciliate. Output solo aggregati e conteggi. Conservare log/registri fuori Git/webroot; non incollare raw nella chat. Per confronti di singoli turni continua a usare `benchmark.py`.

## V2.5 — Luna First (da misurare)

Luna Low è il default; Terra Low è escalation intermedia read-only, Sol e Astra solo per necessità concreta. Mantiene packet compatto e aggregazione esplicita dei log. I benchmark B03/B05 sono storici, con qualità/cache non equivalenti: B05 ometteva backup. Prima di considerare Luna accettabile, verificare gli stessi gate, incluse evidenze di backup/ripristino quando applicabili, e lo stesso risultato funzionale. Un run con gate omesso è FAIL, anche se più economico. Nessuna stima garantita di risparmio o conversione in quota Plus.

Confrontare almeno tre sessioni dedicate per variante, stesso task, client/daemon, criteri di uscita e qualità; separare modello/effort (V2.4 Terra vs V2.5 Luna), confrontare manualmente gli aggregati quando `benchmark.py` rifiuta gruppi con modelli diversi. Non cambiare il modello di un run per farlo entrare nel benchmark. Misurare totale/uncached/cached/output, worker, tentativi falliti, tempo, interventi e risultato. I target 40k/8k/18k sono sperimentali per assessment equivalenti, non soglie per work package implementativi né prova di quota. V2.5 non richiede un benchmark ad ogni sessione.
