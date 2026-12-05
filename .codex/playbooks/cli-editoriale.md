# CLI editoriale — contratto proposto

Stato: nessun package o comando editoriale implementato. Python 3.11+ proposto, runtime da verificare nel contesto T03. WP-CLI amministra un'installazione WordPress; la futura CLI editoriale usa REST e non è WP-CLI. Non installare dipendenze in T00.

Prima di implementare leggere T03–T07 in `docs/roadmap.md` e `docs/architecture.md`. T01, staging, accessi, governance e CI/CD restano gate. Per target/segreti leggere `docs/environments.md`.

Flusso: fonte approvata -> validazione metadati/diritti -> rendering e preview locale -> piano dry-run -> bozza staging autorizzata -> revisione mobile protetta -> manifest immutabile -> piano promozione -> bozza produzione autorizzata -> verifica -> pubblicazione separata autorizzata. Preview locale approssimativa finché non verificata in WordPress.

Comandi di progetto (NON eseguibili attualmente): `camalanca doctor --env staging`, `pages list/get`, `preview`, `draft --dry-run`, `draft --env staging --apply`, `promote --revision REV --dry-run`, `promote --revision REV --apply`, `publish --env production --revision REV --apply`. Le forme complete e il target esplicito devono essere validati nell'implementazione; nessuna scrittura per default.

Requisiti: HTTPS, identità/allowed origin validati, niente credenziali su redirect esterno; timeout, paginazione, errori chiari, nessun retry cieco di scritture ambigue. Identità stabile source_id con mapping separato per ambiente; nessun matching solo slug. Conflitto/revisione cambiata o audit non persistibile bloccano l'azione. MVP senza overwrite di pagine già pubblicate e senza cancellazione automatica. Remapping media, parent, URL e link prima della promozione.

Test futuri: HTTP simulato per auth, paginazione, MIME/dimensioni, idempotenza, conflitti, timeout ambigui, remapping, default dry-run, bozza senza pubblicazione e rifiuto di revisioni/approvazioni obsolete. Fixture sintetiche pubbliche; mai esportazioni reali. Mapping/audit e media riservati in storage persistente protetto esterno al Git pubblico; `.gitignore` è solo una difesa locale.
