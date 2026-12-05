# Current next increment
T01 — technical assessment (read-only). Status: partial, blocked on operator checks; T02 governance proposed in PR.

Known from main branch inspection (2026-12-05): README is minimal; child theme ca-di-malanca-child declares twentytwentythree parent; functions.php enqueues parent/child CSS; index.php uses get_header/the_content/get_footer; style.css contains header only, with placeholder URLs. No CLI, tests or roadmap existed. Actual active theme and database-held templates are unknown.

Remote assessment recorded in docs/assessment.md (2026-12-05). Read it first; do not repeat remote attempts without new evidence. Next operator action: confirm Register.it product and staging option, then check REST and WP admin details. Repository public; never commit restricted editorial assets.

Actions:
1. Confirm actual site URL and staging/local URL with operator; inspect WordPress version, active theme, editor, custom blocks/plugins and representative existing pages, without changes.
2. Check REST index and pages/media read endpoints; distinguish unauthenticated visibility from authenticated permissions. Check application-password availability and HTTPS authorization forwarding with an operator-provisioned least-privilege account. Never request secrets in chat or commit them.
3. Document status codes, capabilities, constraints, preview behavior and recommended staging strategy in docs/assessment.md; redact private content and credentials.
4. Confirm Register.it plan, native staging availability, independent database/media, protected HTTPS access from phone, REST access through protection, supported theme deployment mechanism, GitHub repository visibility/plan and available environment approval controls. Compare native staging with separate WordPress installation if unavailable. Record evidence, cost and operator actions; no provisioning or changes in T01.
5. Define safe CLI test target. Read docs/environments.md and docs/deployment.md. Do not create pages/media or publish in T01.
Exit: evidence-backed assessment, unresolved blockers listed, next T01a (provisioning with explicit operator approval), then T01b and T02a after governance approval; T03 remains gated. If access unavailable, document what could not be verified and stop; do not mark complete.
