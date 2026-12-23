---
name: cdm-playbook-router
description: >-
  Route Ca’ di Malanca tasks to the single relevant canonical playbook, shared
  skill, and documentation section using progressive disclosure. Use when
  starting a task, selecting which playbook or doc to read, or resuming a work
  package without loading bulky repository docs.
---

# cdm-playbook-router

Selects only the exact playbook, shared skill, and doc section needed for the current task, keeping `.codex/playbooks/` and `docs/` as the single source of truth.

## Workflow

1. **Distinguish task type**:
   - **Explicit task**: Skip roadmap selection; go straight to step 2.
   - **Daily resume / assessment**: Read `docs/current-next-increment.md` and only the relevant lines of `docs/roadmap.md`. Optionally run `py -3 -B scripts/agent-tools/task_packet.py --compact` once; if `REVIEW_REQUIRED`, ambiguous, or incomplete, fall back to targeted source reads.
2. **Look up the single matching row** in [`.gemini/playbooks/README.md`](../../playbooks/README.md) (never read all playbooks).
3. **Activate at most one primary domain skill** from `.agents/skills/` and open only the linked section of the canonical playbook in `.codex/playbooks/`.
4. **Apply context and gate discipline** from [selection-rules.md](./references/selection-rules.md) before reading extra docs or taking actions with side effects.
5. **Close with a short checkpoint** (verified results, changed files, real tests run, blockers, next step) so the next work package can start cleanly in a new session.
