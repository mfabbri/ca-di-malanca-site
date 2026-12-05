# Daily agent workflow
Start prompt: Leggi docs/agent-session-prompt.md ed esegui la procedura.

1. Read AGENTS.md and docs/current-next-increment.md; read only relevant roadmap and architecture sections. Check git status and relevant files/tests; never discard user changes.
2. State increment, acceptance criteria, constraints and concise plan. If prerequisite missing, perform safe read-only checks and record blocker; stop rather than invent results.
3. Implement smallest coherent change with tests. Reuse existing code. Use economical model/effort for mechanical edits, escalate for architecture, security and difficult debugging; do not hardcode model names or assume account entitlements. Avoid dumping full repo, large assets or repeated logs; use focused search, relevant excerpts and compact test output.
4. Run relevant tests and report exact outcomes. No live writes without explicit approval. For environment/CI/CD tasks read docs/environments.md and docs/deployment.md; enforce trusted-ref execution, staging isolation and separate production promotion/publication gates. Review diff for secrets, unrelated edits and safety gates.
5. Update roadmap/current-next-increment only with verified progress; record material decisions. End with files changed, tests, blockers, and next increment. Do not merge/deploy/publish automatically.
