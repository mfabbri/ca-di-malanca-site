# Decision log
2026-12-05 — proposed decisions (pending PR review)
- D01: Retain WordPress as published-content authority; separate editorial production from deployment.
- D02: CLI first, MCP adapter optional later; prefer direct REST over browser automation.
- D03: Native Gutenberg-compatible rendering and reusable editorial templates, subject to active theme assessment.
- D04: Default dry-run and drafts; explicit approval for live writes and revision-bound publication; no automatic overwrite of published content in MVP.
- D05: Small testable increments; no secrets or real archival corpus in Git; mocked tests first.
- D06: Purocielo exhibition as pilot; historical sources and media rights reviewed by humans.
- D07: Museum digital twin and WebAR separate deferred track; integration only with reviewed Me.Mo.Ri.A exports.
- D08: Python 3.11+ proposed, verify actual runtime in T01; no framework or dependency choice frozen before assessment.

2026-12-05 — staging extension requested by operator; implementation pending
- D09: Protected, Internet-accessible staging is a mandatory MVP gate; local DEV is not a substitute. Prefer native Register.it staging if verified suitable; separate installation fallback.
- D10: Environment isolation, separate identities and secrets; no database push from staging to production.
- D11: GitHub Actions for remote CI and controlled deployment, subject to hosting and GitHub plan validation. Untrusted PRs never receive deployment secrets.
- D12: Selective release manifest promotion with environment-specific IDs, production draft and separate explicit publish. Existing published pages remain read-only in MVP.
- D13: Production approval must be technically enforced; if GitHub environment reviewers unavailable, use separately authorized operator-controlled execution rather than a weaker automatic gate.
