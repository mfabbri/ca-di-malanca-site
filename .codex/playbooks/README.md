# Routing dei playbook

Roadmap unica: [docs/roadmap.md](../../docs/roadmap.md). Iniziare da [incremento corrente](../../docs/current-next-increment.md). Leggere solo la riga pertinente, non tutti i playbook.

| Richiesta | Playbook | Approfondimento quando necessario |
|---|---|---|
| Diagnosi e recupero selettivo | [wordpress-troubleshooting-recupero.md](wordpress-troubleshooting-recupero.md) | [Strategia backup](../../docs/backup-ripristino.md) |
| Inventario DB/filesystem, baseline | wordpress-sola-lettura.md | docs/assessment.md |
| XAMPP, PHP, WP-CLI, percorsi locali | wordpress-ambiente-locale.md | Stato storico nello stesso file |
| Codice Git, confronto e rilascio tema | wordpress-modifica-rilascio.md | docs/deployment.md |
| Sorgenti originali, riconciliazione child, upload ordinato e verifica della prova staging | [wordpress-prova-child-staging.md](wordpress-prova-child-staging.md) | Esito corrente e indice privato in docs/current-next-increment.md; autorizzazioni distinte per demo e pubblicazione |
| Preparazione prova child via sole API, confronto aggiornato e limiti export/backup | [wordpress-modifica-rilascio.md](wordpress-modifica-rilascio.md#confronto-aggiornato-e-limiti-dellexport-rest) + [REST in lettura](wordpress-rest-sola-lettura.md) | docs/serializzazione-gutenberg.md; prossimi incrementi solo in docs/roadmap.md |
| Modifica manuale pagina/articolo | guida-aggiornamento-contenuti-wordpress.md | Revisione e diritti prima di pubblicare |
| Collegamento REST staging, DPAPI, inventario/analisi in lettura | [wordpress-rest-sola-lettura.md](wordpress-rest-sola-lettura.md) | docs/current-next-increment.md + evidenze docs/assessment.md |
| Prova grafica homepage via REST senza cambio tema; ripresa, stili/font/media e ripristino | [wordpress-homepage-rest.md](wordpress-homepage-rest.md) | Consenso circoscritto, mapping e snapshot privati; revisione visiva distinta |
| Revisione privata Home/Associazione, link dopo login, accesso revisori e variazioni CSS | [wordpress-homepage-rest.md](wordpress-homepage-rest.md#revisioni-editoriali-successive) | `association_review` nel registro privato; per la prova WordPress locale usare [ambiente locale](wordpress-ambiente-locale.md#proposta-wordpress-locale-e-limiti-della-sandbox) |
| Media Drive/DriveHub, OAuth limitato, JSON/REST, PDF pubblico/privato e misura plugin/cache | [wordpress-media-drivehub.md](wordpress-media-drivehub.md) | [Roadmap T04](../../docs/roadmap.md#t04--prova-di-fattibilità-google-drive), assessment e registro privato |
| CLI editoriale Python, REST, bozze | cli-editoriale.md | docs/architecture.md |
| Staging, CI/CD, promozione selettiva | staging-ci-cd.md | docs/environments.md + docs/deployment.md |
| Isolamento logico staging/produzione con database condiviso | [staging-isolation-verification.md](staging-isolation-verification.md) | Evidenze correnti nella voce privata indicizzata dall'operazione |

La fondazione T03 è implementata e verificata solo localmente/offline, con fixture HTTP obbligatorie; non è inclusa nella pubblicazione documentale. T03a e i comandi di scrittura restano distinti; gli helper privati D25/tema non sostituiscono la CLI. History/reference conservano gli originali, non governano il lavoro. Nessun playbook concede da solo autorizzazione a commit, push, deployment o scritture DB/live.

<!-- CDM AGENTOPS V2.5 BEGIN -->
## Routing V2.5 — Luna First

Per assessment roadmap consultare in modo mirato i documenti originali, con task packet `--compact` facoltativo in sola lettura e ritorno alle fonti nei casi indicati in AGENTS.md; per task espliciti usare la skill pertinente. Indice e riferimenti trasversali solo on demand. [Agent Operations](../../docs/agent-operations-v2.md), [routing](../../docs/model-routing.md), [ambiente XAMPP](wordpress-ambiente-locale.md). Gate invariati.
<!-- CDM AGENTOPS V2.5 END -->
