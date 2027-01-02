# Environment contract — proposed

DEV: local XAMPP with disposable fixtures, separate from the Git checkout. STAGING: protected remote WordPress for authenticated browser/mobile review and REST integration, HTTPS and noindex in addition to access control. PROD: published-content authority. Concrete targets, account/configuration details, environment evidence and operational reports belong in the private session register outside checkout/webroot; use [current increment](current-next-increment.md) and [assessment scope](assessment.md) to resume. Never infer a live WordPress path from the checkout or a staging target from a proposed hostname.

## Register.it transport constraint — operator-confirmed

The current Register.it plan does not include SSH or SFTP. This is confirmed
and must not be rechecked. FTP is the agreed channel for propagating theme
files/code to both staging and production. The non-encrypted FTP mode used in
D41/D42 is the general protocol choice, not an exception limited to staging.
Editorial content and media retain their REST/DriveHub flows. General provider
feature pages describe other offerings and do not override the account-specific
fact. This protocol choice does not authorize an individual transfer: target
checks, file comparison, recoverable backup, rollback plan, audit and scoped
release approval still apply.

## Staging implementation — operator-confirmed 16/12/2026

The operator confirms that staging is a plugin-managed WordPress clone, not a provider-native staging environment. Concrete product versions and access configuration remain in the private register.

For review, the operator chooses authenticated access to the WordPress console and manual navigation, one page at a time. No product upgrade or public frontend access is part of this workflow. Account-specific preview diagnostics remain private; do not change global permalinks, access controls or page status without a verified cause and scoped authorization.

## Accepted review workflow — 16/12/2026

The operator declines a staging access-control upgrade. Reviewers will sign in with their existing staging users through the WordPress console and navigate to each review page manually, one page at a time. This is accepted as the review workflow. It does not authorize public frontend access, disabling the staging gate, role elevation, permalink changes, or content edits/publication. The frontend preview limitation remains documented separately and does not block this manual workflow.

## Shared-database decision D17

The operator chooses one database for staging and production with distinct table sets/prefixes. This replaces the earlier separate-database requirement, not isolation gates. A second database or provider confirmation of its availability is no longer a prerequisite. Prefixes alone do not restrict SQL privileges or isolate database failures and whole-DB recovery.

Required logical separation: effective staging user/usermeta tables, WordPress identities/application credentials and writable media storage. Verify routing, shared-table overrides, file sharing/symlinks and actual SQL privilege boundaries before accepting isolation for an operation that depends on it. Record evidence and residual shared access privately. Unknown privileges or empty metadata views must not be interpreted as read-only access. If a necessary control is unmet, keep the dependent operation blocked pending a concrete plan and scoped approval.

For the repeatable read-only check, evidence criteria, record custody and stop conditions, follow the [staging isolation verification playbook](../.codex/playbooks/staging-isolation-verification.md). A successful REST identity check or a distinct table prefix alone does not close this gate.

## Read access and custody

D18/D19 credential handling and diagnostic connection, D20 inventory and D21 page analysis are completed work packages within their scoped authorizations; detailed outcomes remain private. Reuse the indexed credential and reports rather than repeating setup. Follow [read-only REST playbook](../.codex/playbooks/wordpress-rest-sola-lettura.md) for target/identity validation, Windows DPAPI custody, bounded GET requests, pagination and block analysis. Application passwords inherit account permissions; GET restriction belongs to the client.

Concrete targets and secrets are never public Git configuration or artifacts. Public config examples may contain only fictitious/nonsecret settings and validation rules. Deployment secrets require the separately approved CI/CD contract; never expose them to untrusted PRs. Record environment-scoped page/media IDs and hashes in durable access-controlled state outside public Git, without assuming shared IDs.

## Acceptance and changes

Verify theme/plugin/runtime parity, protected mobile preview, REST access, effective isolation, indexing controls and absence of production email, analytics, webhooks or other outbound side effects. Sanitize personal data in authorized clones. Noindex is not access protection. A snapshot of read access does not accept a whole environment as ready.

Never push staging DB to production or restore the whole shared DB as a routine staging rollback. Refresh/recovery must be scoped to verified staging data/files and preserve work in review. New accounts, rotations, cloning, migrations, purchases or configuration changes require specific authorization; a documentation or GET request grants none of them. Provider only for a concrete missing capability or fault outside available operator access.

T03 offline uses synthetic fixtures and mocked HTTP; the scoped T03a staging identity/read check is already complete and must not be repeated. CI, `main` protection, environment scope and the staging gate probe under T02a are verified. FTP and the shared credential are decided; the remaining code-release gate is automated FTP workflow and durable audit/mapping before release or writes. Reuse host, paths and credential from the private operator register; do not ask for or re-inventory them. Verify only the T01a/T01b isolation or capability detail required by a specific operation. Promotion and publication require their own revision-bound approvals. See [deployment contract](deployment.md) and the authoritative [roadmap](roadmap.md).

## Diagnosi del trasporto Codex e Work

Le impostazioni di rete dipendono dall'ambiente che esegue il comando.
`sandbox_workspace_write.network_access` in `config.toml` configura il
profilo locale Codex. L'accesso alla rete di Work ha controlli separati in
Impostazioni > Controlli dati. Le policy effettive possono imporre ulteriori
limiti. Una preferenza abilitata non dimostra che il singolo processo abbia
accesso alla rete. Vedere la [documentazione OpenAI](https://learn.chatgpt.com/docs/sandboxing).

In caso di errore verificare una sola volta il flag di processo
`CODEX_SANDBOX_NETWORK_DISABLED` e distinguere risoluzione DNS, HTTPS,
identità REST e autenticazione. Il flag è un indizio del contesto di esecuzione.
Non modificarlo per tentare di superare le restrizioni. Un sito visibile dal
telefono conferma la raggiungibilità dal telefono, senza attestare l'accesso
REST dal runtime.

Se Work mostra la rete abilitata e il processo resta limitato, registrare il
disallineamento senza ripetere richieste identiche. Terminata l'esecuzione,
provare una nuova sessione sullo stesso progetto. In alternativa usare Codex
CLI locale con il profilo autorizzato. Verificare la destinazione HTTPS esatta
contro il target staging registrato e l'assenza di redirect. Se la discovery
anonima risponde `401 rest_not_logged_in`, seguire il controllo autenticato
circoscritto nel [playbook REST](../.codex/playbooks/wordpress-rest-sola-lettura.md).
Il controllo verifica `url`/`home` e `users/me`. Riutilizzare la credenziale
custodita entro il consenso vigente. Non stampare credenziali, percorsi privati
o risposte integrali.
Se persiste il limite, segnalare al supporto la discrepanza fra impostazione
e runtime. Non è accertato quale livello imponga la restrizione.

Il vincolo SQL condiviso D17 resta separato dalla raggiungibilità REST.
Per le verifiche di isolamento riusare il rapporto privato indicizzato tramite
`CDM_SESSION_INDEX`. Un accesso REST riuscito non dimostra isolamento SQL.

### Incidente Desktop del 19 dicembre 2026

Evidenze riportate dall’operatore. Le vecchie sessioni ChatGPT Desktop
presentavano `CODEX_SANDBOX_NETWORK_DISABLED=1` e fallivano DNS e HTTPS.
Codex CLI standalone funzionava senza modifiche alla configurazione. Una nuova
sessione Codex Desktop ha ripristinato HTTPS con `workspace-write` e policy
`auto_review`. La stessa sessione, riaperta in modalità ChatGPT, ha mantenuto
connettività e policy. Una nuova sessione creata direttamente in ChatGPT
Desktop ha funzionato con `workspace-write` e policy `granular`.
Non sono state necessarie modifiche al sandbox, a `config.toml` o alle
variabili d’ambiente.

Ipotesi e limiti. La causa originaria non è stata dimostrata. Gli esiti
descrivono le sessioni osservate e non dimostrano un effetto generale del
cambio di modalità.

Workaround in caso di ricorrenza. Creare una nuova sessione locale e verificare
working directory, sandbox, approval policy e connettività HTTPS. Se serve,
inizializzare la sessione dalla modalità Codex. Usare Codex CLI come fallback.
Evitare modifiche non giustificate alla configurazione di sicurezza. Per la
distinzione tra trasporto e autenticazione seguire la diagnosi sopra.
