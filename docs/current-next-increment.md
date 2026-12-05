# Current next increment
T01 — technical assessment (read-only). Status: pending; T02 governance proposed in PR.

Known from main branch inspection (2026-12-05): README is minimal; child theme ca-di-malanca-child declares twentytwentythree parent; functions.php enqueues parent/child CSS; index.php uses get_header/the_content/get_footer; style.css contains header only, with placeholder URLs. No CLI, tests or roadmap existed. Actual active theme and database-held templates are unknown.

Actions:
1. Confirm actual site URL and staging/local URL with operator; inspect WordPress version, active theme, editor, custom blocks/plugins and representative existing pages, without changes.
2. Check REST index and pages/media read endpoints; distinguish unauthenticated visibility from authenticated permissions. Check application-password availability and HTTPS authorization forwarding with an operator-provisioned least-privilege account. Never request secrets in chat or commit them.
3. Document status codes, capabilities, constraints, preview behavior and recommended staging strategy in docs/assessment.md; redact private content and credentials.
4. Define safe CLI test target. Do not create pages/media or publish in T01.
Exit: evidence-backed assessment, unresolved blockers listed, T03 ready only after T01 and T02 acceptance. If access unavailable, document what could not be verified and stop; do not mark complete.
