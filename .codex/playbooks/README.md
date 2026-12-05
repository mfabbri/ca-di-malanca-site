# Routing dei playbook

Roadmap unica: [docs/roadmap.md](../../docs/roadmap.md). Iniziare da [incremento corrente](../../docs/current-next-increment.md). Leggere solo la riga pertinente, non tutti i playbook.

| Richiesta | Playbook | Approfondimento quando necessario |
|---|---|---|
| Inventario DB/filesystem, baseline | wordpress-sola-lettura.md | docs/assessment.md |
| XAMPP, PHP, WP-CLI, percorsi locali | wordpress-ambiente-locale.md | Stato storico nello stesso file |
| Codice Git, confronto e rilascio tema | wordpress-modifica-rilascio.md | docs/deployment.md |
| Modifica manuale pagina/articolo | guida-aggiornamento-contenuti-wordpress.md | Revisione e diritti prima di pubblicare |
| Collegamento REST staging, DPAPI, inventario/analisi in lettura | [wordpress-rest-sola-lettura.md](wordpress-rest-sola-lettura.md) | docs/current-next-increment.md + evidenze docs/assessment.md |
| CLI editoriale Python, REST, bozze | cli-editoriale.md | docs/architecture.md |
| Staging, CI/CD, promozione selettiva | staging-ci-cd.md | docs/environments.md + docs/deployment.md |

I comandi editoriali sono proposti, non implementati. History/reference conservano gli originali, non governano il lavoro. Nessun playbook concede da solo autorizzazione a commit, push, deployment o scritture DB/live.
