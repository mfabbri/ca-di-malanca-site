# Website roadmap — v0.2
Date: 2026-12-05. Status: proposed for review. Goal: accelerate editorial publishing without replacing WordPress. All implementation tasks are pending; repository inspection is partial evidence for T01, not completion.

| ID | Increment | Acceptance / exit criteria | Depends on |
|---|---|---|---|
| T01 | Technical assessment | Inspect active theme, WordPress version, site URL, REST endpoints, authentication, capabilities and staging; document read-only results and blockers | — |
| T01a | Staging provisioning | Protected remote WordPress with separate DB/media/accounts, HTTPS, mobile access, theme/plugin parity, no indexing, no outbound production integrations | T01 |
| T01b | Environment access | Verify REST authentication, distinct least-privilege accounts and target isolation; document capability matrix | T01a |
| T02 | Repository governance | Approve roadmap, architecture, agent workflow, secrets policy and next increment | — |
| T02a | CI/CD foundation | GitHub Actions CI and trusted-ref staging workflow, separate environment secrets, manual production approval gate verified against plan, deployment method validated | T01b,T02 |
| T03 | Multi-environment CLI foundation | Python package, doctor, pages list/get, target validation, timeouts, pagination, mocked tests; no live writes | T02a |
| T04 | Media management | Explicit upload, MIME/size validation, alt text, captions, deduplication by tracked identity, mock tests | T03 |
| T05 | Draft management | Render and create/update draft by stable identity, dry run, conflict detection, no published overwrites, idempotency tests | T03,T04 |
| T06 | Editorial templates | Exhibition, biography, place, event/news; native Gutenberg-compatible blocks, responsive and accessible rendering verified on staging | T05 |
| T07 | Selective promotion | Protected mobile staging preview; immutable approved package, media/parent mapping, production draft verification, explicit revision-bound publish, conflict detection, audit and recovery; end-to-end staging test | T05,T06,T02a |
| T08 | Pilot exhibition | Purocielo exhibition page with reviewed texts, media permissions, sources, mobile check and human publication approval | T07 |
| T09 | AI editorial workflow | Repeatable Codex workflow, examples and measured editorial time versus manual baseline | T08 |
| T10 | MCP adapter (optional) | Reuse CLI service layer; narrow capabilities and explicit approval for live mutations | T09 |
| T11 | Digital twin | Obtain and validate scaled model of 224 × 137 cm plastico, rights and performance | separate track |
| T12 | Web 3D viewer | Browser navigation, accessible fallback, mobile performance | T11 |
| T13 | Historical timeline | Reviewed events, sources, accessible controls | T12 |
| T14 | WebAR pilot | Marker calibration, device tests, tracking accuracy and recovery measured | T11,T13 |
| T15 | Me.Mo.Ri.A integration | Export reviewed evidence with provenance, editorial approval, no coupling to canonical profile writes | T13 |

Priority: T01–T09 including T01a, T01b and T02a. All three are MVP gates. No production publishing until T07 gates verified. T10 optional; T11–T15 are deferred and must not block publishing. T02 documentation prepared in this PR, not approved yet. No live production deployment is authorized by this roadmap.
