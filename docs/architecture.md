# Architecture — proposal v0.1

WordPress stays the published-content authority; repository stores publishing code, schemas, templates, tests and optional reviewed source packages. Do not assume Git is the canonical store for CMS edits. Initial target Python 3.11+ (confirm local runtime in T01), standard package with a small HTTP client and CLI; avoid extra services until needed.

## Flow
Reviewed editorial material -> structured page source (Markdown + validated metadata) -> deterministic renderer -> local preview/plan -> media upload and Gutenberg-compatible draft via REST -> authenticated WP preview -> human approval -> explicit publish -> audit. Me.Mo.Ri.A supplies only reviewed export material with provenance; no writeback.

## Proposed CLI
camalanca doctor; pages list/get; preview SOURCE; draft SOURCE --dry-run; draft SOURCE --apply; publish SLUG --revision REV --apply. Commands are design targets, not implemented. Default no writes. Require explicit environment/target; production write requires operator approval. Publication checks exact reviewed revision and current remote state, refuses stale or unexpected changes. No auto-publish or automatic deletion. Existing published pages are read-only in MVP; later update workflow needs separate review and rollback design.

## REST integration
Use /wp-json/wp/v2/pages and /media; discover availability from REST index (including alternative routing if required). HTTPS application passwords with least privilege; secrets only in environment/secret manager. Bound request timeouts, retry only safe operations unless reconciliation proves no duplicate, pagination, clear status errors, no logging auth headers. Store local mapping source ID -> remote page/media ID and content hash; verify remote modified/revision and content before update. Reconcile ambiguous writes, fail closed on conflicts, avoid slug-only identity. Record operation ID, target, IDs, hashes, result and timestamps in redacted local audit. Do not commit operational state or private assets.

## Content contract (proposed)
Stable source_id, slug, title, type, optional parent, summary, ordered sections, media references with alt/caption/rights/source, bibliographic references, editorial approval metadata. No arbitrary scripts or raw untrusted HTML. Validate paths and allowed media types; escape content. Prefer native Gutenberg blocks and reusable block patterns; actual theme integration depends on T01. Local preview is approximate until WordPress staging rendering confirms it.

## Tests and deployment
Mock REST responses for auth failures, pagination, media validation, idempotency, conflicts, ambiguous timeouts, draft-only behavior and publish gates. Staging smoke tests with explicit consent; live production changes separately approved. Document recovery using WordPress revisions or saved pre-change state; never promise rollback of media deletion. Keep museum Three.js/WebAR independent of CLI, share reviewed content only through a defined export.
