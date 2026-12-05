# Decision log
2026-12-05 — proposed decisions (pending PR review)
- D01: Retain WordPress as published-content authority; separate editorial production from deployment.
- D02: CLI first, MCP adapter optional later; prefer direct REST over browser automation.
- D03: Native Gutenberg-compatible rendering and reusable editorial templates, subject to active theme assessment.
- D04: Default dry-run and drafts; explicit approval for live writes and revision-bound publication; no automatic overwrite of published content in MVP.
- D05: Small testable increments; no secrets or real archival corpus in Git; mocked tests first.
- D06: Purocielo exhibition as pilot; historical sources and media rights reviewed by humans.
- D07: Museum digital twin and WebAR separate deferred track; integration only with reviewed Me.Mo.Ri.A exports.
- D08: Python 3.11+ proposed, verify actual runtime in T01; no framework or dependency choice frozen before assessment.

2026-12-05 — staging extension requested by operator; implementation pending
- D09: Protected, Internet-accessible staging is a mandatory MVP gate; local DEV is not a substitute. Prefer native Register.it staging if verified suitable; separate installation fallback.
- D10: Environment isolation, separate identities and secrets; no database push from staging to production.
- D11: GitHub Actions for remote CI and controlled deployment, subject to hosting and GitHub plan validation. Untrusted PRs never receive deployment secrets.
- D12: Selective release manifest promotion with environment-specific IDs, production draft and separate explicit publish. Existing published pages remain read-only in MVP.
- D13: Production approval must be technically enforced; if GitHub environment reviewers unavailable, use separately authorized operator-controlled execution rather than a weaker automatic gate.

2026-12-05 — revisione documentale richiesta dall’operatore dopo review architetturale; nessuna autorizzazione operativa
- D14: Verificare prima con accessi operatore e documentazione contrattuale; provider solo per capacità non determinabili, configurazioni riservate all’hosting o errori persistenti non diagnosticabili con gli strumenti disponibili.
- D15: Separare T03 offline (approvazione T02 del perimetro, HTTP simulato) da T03a read-only su staging (T01b e consenso ai test live). Il runtime Python sarà verificato in T03, aggiornando la collocazione proposta in D08. T02a e persistenza audit/mapping restano gate prima delle scritture T04/T05; nessun gate di produzione rimosso.
- D16: T01 documenta evidenze e limiti assegnati ai gate, senza certificare target non verificati. Eventuali nuove identità/password richiedono un’azione specificamente autorizzata con target, ruolo minimo, custodia e revoca. Verificare lo staging esistente prima di proporre provisioning; baseline tema richiesta prima di rilascio/rendering, non del client offline.

2026-12-05 — vincolo database condiviso richiesto esplicitamente dall’operatore; revisione del piano, nessuna autorizzazione di scrittura
- D17: Assumere un solo database per staging e produzione con prefissi distinti, sostituendo il precedente requisito DB separato e la relativa richiesta al provider. Restano da verificare tabelle effettive incluse users/usermeta, media scrivibili separati, identità applicative, privilegi SQL e assenza di effetti esterni. I prefissi non isolano privilegi, guasti o ripristini dell’intero DB. Non dichiarare completati T01a/T01b; non autorizzare automaticamente scritture o ripristini. La separazione logica va documentata e verificata secondo environments/deployment; nessuna modifica a sito, DB, credenziali, acquisti, commit o push.

2026-12-05 — collegamento REST staging richiesto dall’operatore; autorizzazione circoscritta
- D18: Autorizzata una password applicazione nel profilo staging esistente, custodia locale DPAPI fuori checkout/webroot e test REST GET con validazione target e identità, senza redirect/fallback a produzione. Nessuna modifica ai contenuti, nuovo account/ruolo, provisioning, commit o push. Il test diagnostico T01 può precedere preview mobile e chiusura dei gate operativi; non certifica isolamento o capability di scrittura né completa T01a/T01b/T03a. La password eredita i permessi del profilo; il client consente soltanto GET. Segreti, helper privati e stato operativo dettagliato restano fuori dal repository pubblico; esiti pubblicabili solo redatti. Alla decisione, generazione/salvataggio e verifica erano pendenti; esito successivo concluso con successo in D18/D19 secondo l’assessment. Non riaprire la predisposizione della credenziale.

2026-12-05 — sostituzione credenziale richiesta e autorizzata esplicitamente dall’operatore
- D19: Autorizzata la revoca della sola voce applicazione dedicata creata in D18, il cui segreto non è stato acquisito, e una sola sostituta nello stesso profilo staging. Prima confermare la rimozione, poi creare e custodire privatamente con DPAPI; test GET già autorizzato in D18. Consentito instradamento temporaneo nel client della sola scheda browser verso il routing REST alternativo noto, senza modifiche persistenti al sito. Nessuna revoca cumulativa, retry automatico su esiti ambigui, modifica contenuti, account/ruolo, commit o push. Alla decisione, revoca/sostituzione/custodia/test erano pendenti; successivamente revoca operatore e sostituzione concluse, file DPAPI importato e test GET riuscito, come riportato nell’assessment. Non autorizza ulteriori rotazioni.

2026-12-05 — inventario editoriale staging richiesto e autorizzato dall’operatore
- D20: Usare il collegamento REST verificato per un inventario editoriale in sola lettura e aggiornare la documentazione. Censire metadati minimi di pagine/articoli con stati e gerarchie, tassonomie e media, senza testi completi, download o dati utenti/donatori; custodia del dettaglio cifrata DPAPI fuori checkout/webroot e sola sintesi redatta in Git. Nessuna modifica contenuti, credenziali, commit o push. Inventario eseguito; limiti e prossimo incremento nell’assessment. Nessuna autorizzazione implicita a scritture o implementazione della CLI.

2026-12-05 — analisi pagina principale e proposta editoriale richieste dall’operatore
- D21: Autorizzata l’analisi REST in sola lettura dei blocchi della pagina principale staging e dei riferimenti immagine, preparazione della proposta editoriale e aggiornamento documentale. Nessuna modifica contenuti, template, tema, commit o push. Analisi e proposta concluse; raw/riferimenti cifrati e bozza testuale revisionabile conservati fuori Git/webroot. Nessun testo storico, diritto media, orario o contatto presunto; nessuna bozza WordPress o pubblicazione autorizzata. Revisione e futura bozza separata restano passaggi distinti e soggetti ai relativi gate.
