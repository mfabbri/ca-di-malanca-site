---
description: Regole operative Gemini/Antigravity (routing modelli e gestione playbook) per Ca’ di Malanca, complementari ad AGENTS.md.
---

# Ca’ di Malanca — Regole operative Gemini (V2.5)

Questo file integra `AGENTS.md` (che resta la fonte primaria per sicurezza, repository pubblico, staging, DB, backup e consensi) traducendo il routing V2.5 nelle convenzioni Gemini/Antigravity. Non duplica i vincoli di dominio di `AGENTS.md`.

## Routing modelli e subagent

- **Strumenti deterministici prima dei subagent**: preferisci ricerche mirate, `git diff --stat`, validazioni JSON/link e test offline prima di delegare.
- **Coordinatore single-agent per default**: zero worker delegati nei task ordinari; valuta una sola volta per work package, senza catene obbligatorie né cambi di tier a ogni fase.
- **Profili di escalation** (dettagli in `.gemini/routing.json` e `.gemini/agents/`):
  - `cdm-analyst` (`flash`, o `flash_lite` per lookup banali, read-only): ambiguità e diagnosi mirata.
  - `cdm-implementer` (`pro`, unico writer delegato): implementazioni complesse, regressioni e integrazioni trasversali.
  - `cdm-architect` (`pro`, read-only): autenticazione, isolamento, sicurezza e architettura critica.
- **Limiti strutturali**: di norma massimo un worker cumulativo (tetto rigido: 2), un solo writer alla volta, nessuno spawn ricorsivo. Per `cdm-analyst` e `cdm-architect` impostare `EnableWriteTools: false`, `EnableMCPTools: false`, `EnableSubagentTools: false`.
- **Fallback onesto**: non simulare deleghe o cambi di modello. Se un subagent/tier non è disponibile, applicare il fallback in `.gemini/routing.json` o dichiarare blocker. Dichiarare modello/effort solo se esposti dal runtime.
- **Stop rule**: dopo due tentativi ragionati sullo stesso blocco, cambiare approccio, escalare se giustificato o dichiarare blocker.

## Playbook e Progressive Disclosure

- **Unica fonte di verità**: non duplicare playbook o roadmap dentro `.gemini/`. Usare `.gemini/playbooks/README.md` per risalire al solo playbook canonico (`.codex/playbooks/`) o documento (`docs/`) pertinente.
- **Una skill principale**: riusare le skill di dominio già presenti in `.agents/skills/` e leggere playbook/reference solo on demand.
- **Assessment / ripresa**: leggere `docs/current-next-increment.md` e le sole righe pertinenti di `docs/roadmap.md`; `scripts/agent-tools/task_packet.py --compact` è facoltativo una volta. Con `REVIEW_REQUIRED` o ambiguità, tornare alle fonti originali.
- **Task esplicito**: saltare la riselezione roadmap e aprire solo la skill/playbook del dominio richiesto.
- **Nessuna review AI di routine**: validare i risultati con test deterministici e `git diff`; escalation `cdm-architect` solo per rischio materiale o test insufficienti.

## Confini di non interferenza

- Non modificare `.codex/`, `AGENTS.md` o `.agents/skills/` per adattare la configurazione Gemini salvo richiesta esplicita.
- Tutti i subagent ereditano il fail-closed del coordinatore: nessuna rete, WordPress live, DB, browser, credenziali, Git write, avvio servizi o alterazione di policy.
