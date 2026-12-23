# Regole di selezione, budget e checkpoint (Progressive Disclosure)

Derivato da `docs/agent-operations-v2.md`, `docs/agent-session-prompt.md` e `docs/token-budget.md`.

## Scelta rapida delle fonti

- **Non rileggere** file invariati nello stesso turno e non caricare `docs/history/` o `docs/reference/` salvo verifica di provenienza o confronto storico esplicito.
- **Un solo comando `task_packet.py --compact`** per assessment, solo se utile. Non è un’autorizzazione operativa e non tronca silenziosamente: se segnala `REVIEW_REQUIRED`, supera la soglia o diverge dalle priorità in `docs/roadmap.md`, tornare alla lettura mirata degli originali.
- **Budget documentali indicativi** (mai prioritari rispetto ai gate di sicurezza):
  - selezione roadmap: ~2k token
  - documentazione: ~5k token
  - fix locale: ~8k token
  - incremento: ~15k token
  - architettura: ~30k token

## Dove consolidare i risultati

- `docs/current-next-increment.md`: breve stato corrente e prossimo passo verificato.
- `docs/assessment.md`: evidenze e limiti storici.
- `docs/roadmap.md`: piano e dipendenze autorevoli.
- `docs/decision-log.md`: consensi e decisioni formalizzate.
- `.codex/playbooks/`: metodi operativi riutilizzabili (fonte unica, linkati da `.gemini/playbooks/README.md`).
- **Spazio privato esterno a Git/webroot**: percorsi sensibili, mapping target, audit, log e bozze non approvate.

## Checkpoint di fine work package

Per aprire il prossimo work package in una sessione nuova senza perdere contesto:

```text
Obiettivo: <work package completato o bloccato>
Stato: <verificato / parziale / bloccato>
File modificati: <percorsi>
Test/controlli reali: <comandi ed esiti>
Gate/blocchi residui: <consensi, backup, evidenze mancanti>
Prossimo passo: <riferimento puntuale a roadmap/incremento>
```
