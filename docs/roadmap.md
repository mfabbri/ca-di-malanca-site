# Roadmap autorevole — consolidamento T00
Date: 2026-12-05. Status: proposed for review. Goal: accelerate editorial publishing without replacing WordPress. Implementation tasks remain pending; T00 consolidates documentation only. Repository inspection is partial evidence for T01, not completion.

| ID | Increment | Acceptance / exit criteria | Depends on |
|---|---|---|---|
| T00 | Repository consolidation | Roadmap unica, originali preservati, routing, playbook CLI/staging/CI-CD, esclusioni e revisione locale; documentazione integrata con PR #1, merge e7088de | — |
| T01 | Technical assessment — partial | Inspect active theme, WordPress version, site URL, REST endpoints, authentication, capabilities and staging; document read-only results and blockers | — |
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

## Stato T00 — 05/12/2026

Documentazione consolidata nel branch della PR #1 su autorizzazione del 05/12/2026; PR #1 unita con merge e7088de; approvazione governance ancora pendente. Base del consolidamento `main`/`origin/main`: `98d5ff6`; fonte PR #1: `2dfe7b8`. Fetch riuscito con `git -c http.sslBackend=schannel fetch origin`, verifica TLS attiva; il backend OpenSSL predefinito non riconosce la CA locale. Nessuna configurazione Git persistente cambiata.

- Checkout Git: `D:\xampp\htdocs\ca-di-malanca-site`; solo child theme e documentazione, non installazione WordPress completa.
- Installazione WordPress locale documentata: `D:\xampp\htdocs\ca-di-malanca`; esistenza di `wp-includes/version.php` verificata in T00, assente nel checkout. Non prova funzionamento di PHP, DB, browser o sincronizzazione del tema.
- Nessun tema, DB, servizio, ambiente WordPress remoto o workflow modificato; nessun merge o deployment. Nessuna CLI editoriale implementata. Commit e push documentali nel branch della PR autorizzati separatamente dopo la revisione T00.
- T01 resta parziale con verifiche operatore; T01a/T01b/T02a/T03 non sbloccati dal consolidamento.

## Evidenze storiche preservate — 17–18 ottobre 2026

Fonte integrale: [roadmap storica](wordpress-git/roadmap.md); originali locali in [history](history/README.md). Non ripetere confronti solo per ricostruire risultati già registrati; ricontrollare le condizioni attuali prima di un rilascio.

- Baseline ZIP fornita dall'utente, scaricata dal live il 17/10: i tre file del child theme coincidono con `98d5ff6`, confronto ripetuto il 18/10. Provenienza e assenza di modifiche live nell'anno precedente confermate dall'utente, non verificate oggi.
- Dominio corretto `https://camalanca.org/`; vecchio riferimento `.it` errato. HTTP 500 sui PHP diretti non costituisce un controllo funzionale del tema.
- Inventario storico dei nomi e percorsi Git senza configurazioni/dump/chiavi emersi; `wp-config.php` non rilevato nei percorsi esaminati. Non equivale a scansione dei contenuti o garanzia sull'intera cronologia futura.
- SSH/SFTP client locali disponibili, git-ftp assente; pannello hosting con SSH/SFTP disabilitato, File Manager e `/www`; nessuna voce Backup/SuperBackup nello screenshot esaminato. Piano e capacità attuali da confermare.
- PHP 8.2.12 e WP-CLI eseguibili all'epoca; DB loopback, MySQL non avviato. Anomalia PHP `is_readable()` bloccava WP-CLI prima del DB; nessuna modifica ACL, importazione o avvio servizi. Stato attuale non verificato.
- Rimangono necessari backup aggiornato, rollback praticabile, candidato rivisto e autorizzazione prima di qualsiasi rilascio.

## Routing operativo

Leggere [current-next-increment](current-next-increment.md), poi solo sezioni necessarie e [indice playbook](../.codex/playbooks/README.md). Architettura per CLI/rendering; environments per isolamento; deployment per CI/CD/promozione; assessment per evidenze T01; decision-log solo per decisioni pertinenti. Questi documenti dettagliano contratti, non introducono roadmap parallele.

## Avanzamento T01 — 05/12/2026

**Parziale**: [assessment consolidato](assessment.md) con fonti, limiti e controlli residui. GET pubblici iniziali verificano home/REST/pages/media e rifiuto dell’identità anonima. Conferme operatore: ComingSoon con parent Twenty Twenty-Four diverso dal child Git/Twenty Twenty-Three; runtime e inventari acquisiti in evidenze riservate; Editor a blocchi, 11 template e homepage sugli ultimi articoli. Staging registrato ma disponibilità, isolamento e preview autenticata non validati; errori 502/503 ancora da chiarire. UI Password applicazioni disponibile, autenticazione/capability effettive non provate.

GitHub: main non protetto secondo API, nessuna regola classica elencata nella UI e nessun Environment configurato. Nessun cambiamento alle impostazioni. Piano hosting, idoneità dei target, baseline attuale del tema/template e accessi restano da confermare; nessun gate T01a/T01b/T02a/T03 sbloccato. Governance T02 proposta, non approvata automaticamente dal merge documentale precedente.

Questa nuova PR include solo conclusioni pubblicabili; dati utenti, payload, ticket, log, inventari dettagliati e configurazioni riservate sono esclusi. Le verifiche storiche del 17–18 ottobre e gli originali restano invariati. Nessun nuovo controllo live durante l’integrazione, nessun merge, modifica tema/DB/ambienti o deployment.
