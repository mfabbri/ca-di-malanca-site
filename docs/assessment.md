# T01 technical assessment — 2026-12-05
Status: partial; blocked on operator/hosting verification. Read-only inspection; no WordPress mutation or staging provisioning.

## Observations
- Public home https://camalanca.org/ retrieved through web reader (cached crawl, not a live availability SLA); identifies WordPress and site under construction. No representative editorial pages or active theme/version verified.
- Attempts to read /wp-json/, /wp-json/wp/v2/pages?per_page=1, /?rest_route=/ and /?rest_route=/wp/v2/pages returned web-reader internal/inaccessible errors; no origin HTTP status available. REST availability, authenticated capabilities and media endpoint not verified.
- GitHub repository API: public, default main, connected principal reports admin/push permission. PR #1 open, not merged, mergeable at observation, eight files before this assessment. Public repository must contain only public-safe material; drafts/media with restrictions and operational state must be stored outside public Git and public artifacts. Plan and actual environment configuration not inspected.
- Main child theme declares Twenty Twenty-Three; no evidence it is active in production. Theme/plugin/PHP/WordPress versions and database templates unknown.
## Provider evidence
- Register.it managed hosting staging guide: https://www.register.it/help/wordpress-gestito-creare-un-ambiente-di-test/ — native clone, dedicated DB, number of environments depends on plan. Actual entitlement, URL, protection, media isolation and REST access not verified. Do not use provider's replace-live-with-test operation.
- https://www.register.it/hosting/hosting-wordpress-gestito/caratteristiche-hosting-wordpress-gestito/ — managed plans do not provide SSH or phpMyAdmin; verify supported theme deployment method (e.g. provider-supported theme ZIP via wp-admin, SFTP only if confirmed). Content REST pipeline independent of theme deploy.
- https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments — public repository supports environment protection features on Free/Pro/Team, subject to settings. Confirm reviewers, branch restrictions, admin bypass policy, and whether a second reviewer is available; if solo operator, do not claim independent review. No workflows or environment secrets configured/verified.
- https://developer.wordpress.org/advanced-administration/security/application-passwords/ — revocable application passwords for HTTPS REST, dependent on actual site configuration; never transmit secrets in chat or commit.
## Operator checks (in order)
1. Register.it dashboard > camalanca.org > WordPress Hosting: confirm product name, whether Create test environment is offered, existing test environment/URL, and available deployment method. Screenshot with credentials/customer identifiers hidden. Do not click replace live. If native staging unavailable, obtain separate installation quote; no purchase without approval.
2. Open https://camalanca.org/wp-json/ in browser; report JSON or error, optionally try https://camalanca.org/?rest_route=/ . Do not share full response if sensitive.
3. WP admin: Tools > Site Health > Info; record versions, active theme, plugins and editor; Users > Profile check Application Passwords section (do not generate or share password yet).
4. GitHub Settings > Environments: verify feature availability; do not make repository private as workaround; protect unpublished assets outside Git. Actual approval design in T02a.
5. After T01 acceptance and explicit provisioning approval, T01a creates isolated protected staging, validates browser/REST access, noindex, no outbound side effects, DB/media separation. T01b tests scoped accounts and access, then T02a CI/CD.
## Exit
T01 is not complete. No credentials obtained, no status codes invented, no staging or production writes. Safe CLI target remains unconfirmed. Keep T03 gated.
