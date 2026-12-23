# Configurazione Gemini / Antigravity — Ca’ di Malanca

Questa cartella riproduce in modo isolato la logica di **routing dei modelli** e **gestione dei playbook** (Agent Operations V2.5) usata da Codex, seguendo le buone pratiche di Antigravity/Gemini (progressive disclosure, regole compatte, skill modulari, plugin opzionale) **senza modificare** codice sorgente, `AGENTS.md`, `.codex/`, `.agents/` o `docs/`.

## Struttura

| Percorso | Ruolo | Equivalente Codex |
|---|---|---|
| `plugin.json` | Manifest opzionale per montare `.gemini/` come plugin Antigravity | `.codex/` come root |
| `rules/GEMINI.md` | Regole operative sintetiche specifiche per Gemini (no duplicazione di `AGENTS.md`) | Sezione V2.5 di `AGENTS.md` |
| `routing.json` | Schema dichiarativo dei profili, vincoli worker, fallback e flag di sicurezza | `.codex/config.toml` + `docs/model-routing.md` |
| `agents/cdm-analyst.md` | Profilo read-only per diagnosi mirata e ambiguità | `.codex/agents/cdm_economy.toml` |
| `agents/cdm-implementer.md` | Unico writer delegato per implementazioni complesse e test offline | `.codex/agents/cdm_implementation.toml` |
| `agents/cdm-architect.md` | Profilo read-only per sicurezza, isolamento e architettura critica | `.codex/agents/cdm_expert.toml` |
| `playbooks/README.md` | Indice di routing dei playbook (link canonici, zero copie) | `.codex/playbooks/README.md` |
| `skills/cdm-model-routing/` | Skill on-demand per routing modelli e delega subagent | `docs/model-routing.md` |
| `skills/cdm-playbook-router/` | Skill on-demand per selezione playbook e gestione contesto | `docs/agent-operations-v2.md` |

## Principi di non interferenza e Single Source of Truth

- **Zero modifiche all’esistente**: `AGENTS.md`, `.codex/`, `.agents/skills/` e `docs/` restano invariati e pienamente funzionanti per Codex.
- **Zero duplicazione dei playbook**: `.gemini/playbooks/README.md` rimanda ai file canonici in `../../.codex/playbooks/` e `../../docs/` e alle skill condivise in `../../.agents/skills/`.
- **Zero duplicazione dei gate**: `AGENTS.md` (già caricato automaticamente da Antigravity dalla root) resta il contratto vincolante su repository pubblico, staging, DB, consenso, backup e audit.
- **Sicurezza strutturale**: nei profili subagent Gemini i permessi sono limitati anche tramite flag di tool (`EnableWriteTools`, `EnableMCPTools`, `EnableSubagentTools`), non solo tramite prompt.
- **Repository pubblico**: non inserire segreti, percorsi privati, log di sessione, dump o bozze non approvate in questa cartella.

## Attivazione opzionale in Antigravity

Per scelta deliberata questa cartella **non** viene agganciata automaticamente a `.agents/`. Puoi usarla in tre modi:

1. **Manuale / esplicito (default attuale, zero impatto)**: chiedi all’agente di seguire `.gemini/playbooks/README.md` o `.gemini/routing.json` per la sessione.
2. **Solo skill tramite `.agents/skills.json`** (opt-in futuro):
   ```json
   {
     "entries": [
       { "path": ".gemini/skills" }
     ]
   }
   ```
3. **Intero bundle come plugin tramite `.agents/plugins.json`** (opt-in futuro):
   ```json
   {
     "entries": [
       { "path": ".gemini" }
     ]
   }
   ```
   Nota: le skill di dominio (`cdm-roadmap-selector`, `cdm-editorial-content`, `cdm-theme-development`, `cdm-rest-media`, `cdm-link-verification`, `cdm-release-guard`, `cdm-wordpress-local`) vivono già in `.agents/skills/` e sono scoperte automaticamente da Antigravity.

## Limiti e note di compatibilità

- I nomi dei tier in `routing.json` (`inherit`, `flash_lite`, `flash`, `pro`) riflettono i valori del parametro `Model` di `invoke_subagent` in Antigravity. Non sono ID di modello versionati: il modello e l’effort reali vanno letti dai metadati runtime/UI, altrimenti dichiarati non verificati.
- `plugin.json`, `rules/GEMINI.md` e `skills/*/SKILL.md` seguono la specifica di personalizzazione di Antigravity. `routing.json`, `agents/*.md` e `playbooks/README.md` sono artefatti dichiarativi del progetto per orientare agente e operatore (non sostituiscono impostazioni globali come `~/.gemini/config/config.json`).
- Le autorizzazioni runtime restano governate dall’ambiente e dai consensi dell’operatore: nessun file in `.gemini/` concede nuovi permessi di rete, DB, Git o deploy.
