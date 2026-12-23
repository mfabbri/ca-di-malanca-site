# Routing dei playbook — vista Gemini (Progressive Disclosure)

Indice canonico senza duplicazioni per Gemini/Antigravity. Specchio di [`.codex/playbooks/README.md`](../../.codex/playbooks/README.md), con mappatura diretta alle skill condivise in [`.agents/skills/`](../../.agents/skills/).

- Roadmap autorevole: [`docs/roadmap.md`](../../docs/roadmap.md)
- Stato e prossimo passo: [`docs/current-next-increment.md`](../../docs/current-next-increment.md)
- Regola d’uso: leggere **solo la riga pertinente** al task corrente, non caricare tutti i playbook in blocco. Per task esplicito, aprire direttamente la skill e la sezione indicata senza riselezionare la roadmap.

| Richiesta | Skill principale | Playbook canonico (`.codex/playbooks/`) | Approfondimento on demand |
|---|---|---|---|
| Ripresa quotidiana / assessment roadmap | [`cdm-roadmap-selector`](../../.agents/skills/cdm-roadmap-selector/SKILL.md) | — (`task_packet.py --compact` facoltativo una volta) | [`docs/current-next-increment.md`](../../docs/current-next-increment.md), [`docs/roadmap.md`](../../docs/roadmap.md) |
| Diagnosi e recupero selettivo | [`cdm-wordpress-local`](../../.agents/skills/cdm-wordpress-local/SKILL.md) | [`wordpress-troubleshooting-recupero.md`](../../.codex/playbooks/wordpress-troubleshooting-recupero.md) | [`docs/backup-ripristino.md`](../../docs/backup-ripristino.md) |
| Inventario DB/filesystem, baseline | [`cdm-wordpress-local`](../../.agents/skills/cdm-wordpress-local/SKILL.md) | [`wordpress-sola-lettura.md`](../../.codex/playbooks/wordpress-sola-lettura.md) | [`docs/assessment.md`](../../docs/assessment.md) |
| XAMPP, PHP, WP-CLI, percorsi locali | [`cdm-wordpress-local`](../../.agents/skills/cdm-wordpress-local/SKILL.md) | [`wordpress-ambiente-locale.md`](../../.codex/playbooks/wordpress-ambiente-locale.md) | Sezione [`proposta-wordpress-locale-e-limiti-della-sandbox`](../../.codex/playbooks/wordpress-ambiente-locale.md#proposta-wordpress-locale-e-limiti-della-sandbox) |
| Codice Git, confronto e rilascio tema | [`cdm-theme-development`](../../.agents/skills/cdm-theme-development/SKILL.md) | [`wordpress-modifica-rilascio.md`](../../.codex/playbooks/wordpress-modifica-rilascio.md) | [`docs/deployment.md`](../../docs/deployment.md), [`docs/contratto-regressione-tt3.md`](../../docs/contratto-regressione-tt3.md) |
| Sorgenti originali, riconciliazione child, upload ordinato e verifica staging | [`cdm-release-guard`](../../.agents/skills/cdm-release-guard/SKILL.md) | [`wordpress-prova-child-staging.md`](../../.codex/playbooks/wordpress-prova-child-staging.md) | [`docs/current-next-increment.md`](../../docs/current-next-increment.md); autorizzazioni distinte per demo e pubblicazione |
| Preparazione prova child via sole API, confronto aggiornato e limiti export/backup | [`cdm-theme-development`](../../.agents/skills/cdm-theme-development/SKILL.md) | [`wordpress-modifica-rilascio.md#confronto-aggiornato-e-limiti-dellexport-rest`](../../.codex/playbooks/wordpress-modifica-rilascio.md#confronto-aggiornato-e-limiti-dellexport-rest) + [`wordpress-rest-sola-lettura.md`](../../.codex/playbooks/wordpress-rest-sola-lettura.md) | [`docs/serializzazione-gutenberg.md`](../../docs/serializzazione-gutenberg.md) |
| Modifica manuale pagina/articolo | [`cdm-editorial-content`](../../.agents/skills/cdm-editorial-content/SKILL.md) | [`guida-aggiornamento-contenuti-wordpress.md`](../../.codex/playbooks/guida-aggiornamento-contenuti-wordpress.md) | Revisione e diritti prima di pubblicare |
| Collegamento REST staging, DPAPI, inventario/analisi in lettura | [`cdm-rest-media`](../../.agents/skills/cdm-rest-media/SKILL.md) | [`wordpress-rest-sola-lettura.md`](../../.codex/playbooks/wordpress-rest-sola-lettura.md) | [`docs/current-next-increment.md`](../../docs/current-next-increment.md), [`docs/assessment.md`](../../docs/assessment.md) |
| Prova grafica homepage via REST senza cambio tema; ripresa, stili/font/media e ripristino | [`cdm-editorial-content`](../../.agents/skills/cdm-editorial-content/SKILL.md) | [`wordpress-homepage-rest.md`](../../.codex/playbooks/wordpress-homepage-rest.md) | Consenso circoscritto, mapping e snapshot privati; revisione visiva distinta |
| Revisione privata Home/Associazione, link dopo login, revisori e CSS | [`cdm-editorial-content`](../../.agents/skills/cdm-editorial-content/SKILL.md) | [`wordpress-homepage-rest.md#revisioni-editoriali-successive`](../../.codex/playbooks/wordpress-homepage-rest.md#revisioni-editoriali-successive) | `association_review` nel registro privato; locale in [`wordpress-ambiente-locale.md`](../../.codex/playbooks/wordpress-ambiente-locale.md#proposta-wordpress-locale-e-limiti-della-sandbox) |
| Verifica collegamenti pubblicati, redirect e ancore | [`cdm-link-verification`](../../.agents/skills/cdm-link-verification/SKILL.md) | [`wordpress-rest-sola-lettura.md`](../../.codex/playbooks/wordpress-rest-sola-lettura.md) + [`wordpress-homepage-rest.md#link-privati-login-e-redirect-canonico`](../../.codex/playbooks/wordpress-homepage-rest.md#link-privati-login-e-redirect-canonico) | Consenso specifico alla rete per verifiche live; fixture offline altrimenti |
| Media Drive/DriveHub, OAuth limitato, JSON/REST, PDF pubblico/privato e misura plugin/cache | [`cdm-rest-media`](../../.agents/skills/cdm-rest-media/SKILL.md) | [`wordpress-media-drivehub.md`](../../.codex/playbooks/wordpress-media-drivehub.md) | [`docs/roadmap.md#t04--prova-di-fattibilità-google-drive`](../../docs/roadmap.md#t04--prova-di-fattibilità-google-drive), [`docs/assessment.md`](../../docs/assessment.md) |
| CLI editoriale Python, REST, bozze | [`cdm-rest-media`](../../.agents/skills/cdm-rest-media/SKILL.md) | [`cli-editoriale.md`](../../.codex/playbooks/cli-editoriale.md) | [`docs/architecture.md`](../../docs/architecture.md) |
| Staging, CI/CD, promozione selettiva | [`cdm-release-guard`](../../.agents/skills/cdm-release-guard/SKILL.md) | [`staging-ci-cd.md`](../../.codex/playbooks/staging-ci-cd.md) | [`docs/environments.md`](../../docs/environments.md), [`docs/deployment.md`](../../docs/deployment.md) |
| Isolamento logico staging/produzione con database condiviso | [`cdm-release-guard`](../../.agents/skills/cdm-release-guard/SKILL.md) | [`staging-isolation-verification.md`](../../.codex/playbooks/staging-isolation-verification.md) | Evidenze correnti nella voce privata indicizzata dall’operazione |

## Helper di supporto

- Confronto child theme: [`.codex/playbooks/confronta-child-theme.ps1`](../../.codex/playbooks/confronta-child-theme.ps1) (sola lettura/diagnostica).
- Nessun playbook concede da solo autorizzazione a commit, push, merge, deployment o scritture DB/live.
- `docs/history/` e `docs/reference/` conservano gli originali storici e non governano il lavoro corrente.

## Riferimenti V2.5

- Routing modelli Gemini: [`../routing.json`](../routing.json) e [`../skills/cdm-model-routing/SKILL.md`](../skills/cdm-model-routing/SKILL.md)
- Documenti originali: [`docs/agent-operations-v2.md`](../../docs/agent-operations-v2.md), [`docs/model-routing.md`](../../docs/model-routing.md), [`docs/token-budget.md`](../../docs/token-budget.md)
