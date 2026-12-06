# Architecture — v0.3, offline scope approved

WordPress stays the published-content authority; repository stores publishing code, schemas, templates, tests and optional reviewed source packages. Do not assume Git is the canonical store for CMS edits. Initial target Python 3.11+ (confirm local runtime in T03), standard package with a small HTTP client and CLI; avoid extra services until needed.

## Flow
Reviewed editorial material -> structured page source (Markdown + validated metadata) -> deterministic renderer -> local preview/plan -> media upload and Gutenberg-compatible draft on protected staging via REST -> authenticated mobile WP preview -> immutable reviewed release manifest -> production promotion plan -> explicit approval -> production draft with remapped references -> verification -> explicit publish -> audit. Me.Mo.Ri.A supplies only reviewed export material with provenance; no writeback.

## Proposed CLI
The operator approved T02 only for offline T03. A local Python foundation implements `doctor` and `pages list/get` with mandatory synthetic HTTP fixtures, fictitious configuration, target validation, bounded pagination and a timeout contract. No network transport or credential loading is wired in this increment. Code/tests are excluded from the documentation-only PR; see [offline CLI](cli-offline.md) for reproduction and limits.

Future design targets: preview SOURCE; draft SOURCE --env staging --dry-run; draft SOURCE --env staging --apply; diff SOURCE_ID; promote SOURCE_ID --revision REV --dry-run; promote SOURCE_ID --revision REV --apply; publish SOURCE_ID --env production --revision REV --apply. These commands remain unimplemented. Default no writes. All writes require explicit environment/target and --apply. Production write requires operator approval; promote targets production explicitly in its validated plan and creates only a draft in MVP. A separate publish action is required. Publication checks exact reviewed revision and current remote state, refuses stale or unexpected changes. No auto-publish or automatic deletion. Existing published pages are read-only in MVP; later update workflow needs separate review and rollback design.

## REST integration
Use /wp-json/wp/v2/pages and /media; discover availability from REST index (including alternative routing if required). HTTPS application passwords with least privilege; secrets only in environment/secret manager. Bound request timeouts, retry only safe operations unless reconciliation proves no duplicate, pagination, clear status errors, no logging auth headers. Store environment-scoped durable mapping source ID -> remote page/media ID and content hash; verify remote modified/revision and content before update. Reconcile ambiguous writes, fail closed on conflicts, avoid slug-only identity. Record operation ID, target, IDs, hashes, result and timestamps in redacted local audit. Do not commit operational state or private assets.

## Content contract (proposed)
Stable source_id, slug, title, type, optional parent, summary, ordered sections, media references with alt/caption/rights/source, bibliographic references, editorial approval metadata. No arbitrary scripts or raw untrusted HTML. Validate paths and allowed media types; escape content. Prefer native Gutenberg blocks and reusable block patterns; actual theme integration depends on T01. Local preview is approximate until WordPress staging rendering confirms it.

## Tests and deployment
T03 builds the offline foundation after scoped T02 approval, using synthetic fixtures and mocked HTTP without staging, CI/CD or a running local WordPress. T03a separately validates read-only staging integration after T01b and explicit live-test consent. T02a and durable audit/mapping precede T04/T05 live writes. Theme divergence must be resolved before theme release and rendering validation; it does not block the generic offline REST client.

Mock REST responses for auth failures, pagination, media validation, idempotency, conflicts, ambiguous timeouts, draft-only behavior and publish gates. Staging smoke tests with explicit consent; live production changes separately approved. Document recovery using WordPress revisions or saved pre-change state; never promise rollback of media deletion. Keep museum Three.js/WebAR independent of CLI, share reviewed content only through a defined export.

## Environment and promotion contracts
See docs/environments.md and docs/deployment.md. Staging is mandatory before production. Release manifest binds source ID, reviewed staging revision/content hash, source commit, renderer/theme version, media bytes and metadata, reference graph and target identity. Promotion remaps IDs and URLs; never copies database or staging credentials. Fail closed if references cannot resolve, staging changed, production drifted, or audit/state cannot persist. No secrets in manifests. Existing published pages remain read-only in MVP. Separate theme deployment from content promotion.
