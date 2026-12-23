# Matrice di routing e fallback (Gemini / Antigravity)

Equivalenza V2.5 fra profili Codex e tier Antigravity (`invoke_subagent.Model`).

| Profilo | Equivalente Codex | Esecutore Gemini | `Model` | Tool write | MCP | Subagent | Ambito |
|---|---|---|---|---|---|---|---|
| `deterministic` | script | CLI / Python / PowerShell | nessuno | no | no | no | inventario, hash, diff, lint, test offline, `task_packet.py` |
| `default` | `gpt-6-luna` / `low` | coordinatore | `inherit` | sì (in perimetro) | sì (se autorizzato) | sì | lavoro ordinario, docs, fix locali, assessment |
| `intermediate` | `cdm_economy` (`gpt-6.1-terra` / `low`) | `cdm-analyst` (o `research`) | `flash` (`flash_lite` banale) | **no** | **no** | **no** | ambiguità, diagnosi mirata, sintesi |
| `implementation` | `cdm_implementation` (`gpt-6.2-sol` / `medium`) | `cdm-implementer` | `pro` | sì (unico writer) | **no** | **no** | implementazione complessa, regressioni, test offline |
| `expert` | `cdm_expert` (`gpt-6.3-astra` / `high`) | `cdm-architect` | `pro` | **no** | **no** | **no** | auth, isolamento, sicurezza, architettura critica |

## Checklist per l’handoff al subagent

Un handoff deve essere breve e privo di cronologia integrale, segreti o corpus privato:

1. Obiettivo circoscritto del work package.
2. Percorsi file e simboli esatti da leggere o (solo per `cdm-implementer`) modificare.
3. Gate e divieti applicabili (`AGENTS.md`, nessuna rete/DB/live/Git write/servizi/policy).
4. Criteri di uscita e test offline attesi.
5. Formato risposta breve (massimo 15 righe salvo necessità).

## Matrice di fallback

- **`cdm-analyst` / `flash` non disponibile**: gestisci nel coordinatore se sicuro; altrimenti `cdm-implementer` solo per analisi gestibile, oppure dichiara blocker.
- **`cdm-implementer` / `pro` non disponibile**: gestisci nel coordinatore se il perimetro è contenuto; altrimenti richiedi diagnosi `cdm-architect` utile o dichiara blocker.
- **`cdm-architect` / `pro` non disponibile**: usa `cdm-implementer` solo per analisi gestibile; altrimenti dichiara blocker.
- **Modello di sessione non disponibile**: l’operatore apre una nuova sessione su un tier disponibile; non simulare cambi di modello nello stesso thread.

## Regole di verifica e stop

- Dopo **due tentativi ragionati** sullo stesso blocco: cambiare approccio, delegare se giustificato o dichiarare blocker.
- Nessun test sintetico attesta sicurezza live; nessun output LLM può concedere consensi o sostituire evidenze di backup, target, conflitti o audit.
- Modello ed effort effettivi devono provenire dai metadati runtime/UI; mai dedurli dall’autodescrizione del modello.
