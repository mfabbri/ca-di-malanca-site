---
name: cdm-model-routing
description: >-
  Select the right Gemini/Antigravity execution profile and subagent delegation
  rules for Ca’ di Malanca work packages (V2.5 parity with Codex). Use when
  deciding whether to work single-agent, run deterministic tools, or escalate
  to cdm-analyst, cdm-implementer, or cdm-architect.
---

# cdm-model-routing

Reproduces the V2.5 routing logic (`docs/model-routing.md`) using Antigravity/Gemini tiers (`inherit`, `flash_lite`, `flash`, `pro`) without modifying Codex configuration.

## Workflow

1. **Deterministic first**: Run local checks (search, hash, `git diff --stat`, lint, offline tests, `task_packet.py --compact`) before delegating.
2. **Default single-agent**: Execute ordinary assessment, documentation, and local fixes directly in the coordinator session (0 workers by default).
3. **One decision per work package**: Escalate directly only when complexity or risk requires it; never run a mandatory chain across tiers or re-route at every phase.
4. **Apply strict delegation limits** from [`routing.json`](../../routing.json) and the spec matching the chosen profile:
   - Read-only intermediate diagnosis → [`cdm-analyst.md`](../../agents/cdm-analyst.md) (`flash`, or `flash_lite` for trivial lookups)
   - Complex local implementation (sole writer) → [`cdm-implementer.md`](../../agents/cdm-implementer.md) (`pro`)
   - Security, auth, isolation, critical architecture (read-only) → [`cdm-architect.md`](../../agents/cdm-architect.md) (`pro`)
5. **Enforce structural guardrails**: Set `EnableWriteTools: false`, `EnableMCPTools: false`, and `EnableSubagentTools: false` for read-only workers; keep `EnableSubagentTools: false` and `EnableMCPTools: false` for writers. Max 1 typical worker (hard cap: 2), max 1 concurrent writer, no recursive spawn.
6. **Verify deterministically**: Validate returned results, diffs, and offline tests in the coordinator without duplicating the worker's analysis. Report actual runtime model/effort only if exposed by the runtime; otherwise state unverified.

## Reference

- Full profile mapping, handoff checklist, and fallback matrix: [routing-matrix.md](./references/routing-matrix.md)
- Declarative config: [routing.json](../../routing.json)
