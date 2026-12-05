# T00 — Repository consolidation

Data: 05/12/2026. La sola roadmap autorevole è [roadmap.md](roadmap.md). Il [diff preliminare](t00-review.diff) conserva il confronto del consolidamento locale prima dell'integrazione; il diff Git del commit/PR descrive la revisione finale.

## Integrazione autorizzata nella PR #1

Dopo il consolidamento iniziale, l'utente ha autorizzato commit e push sul branch della PR, escludendo merge, deployment, tema e DB. Verificata via API la PR aperta su `feature/editorial-publishing`, ancora a `2dfe7b8`, e aggiornati i ref con fetch TLS verificato. Preparato worktree isolato `.tmp-t00-integration` per preservare i file non tracciati del checkout principale. Integrazione limitata ai 40 file documentali T00, playbook e .gitignore; copie storiche preservate. Revisione dei candidati e controllo pattern di credenziali senza segnalazioni; nessun dump, configurazione reale, media, audit o stato applicativo incluso. Nessun workflow eseguibile presente o aggiunto.

T00 documentale incluso nel branch della PR; T01 resta parziale e T02 proposto. La conferma del push e l'identificativo del commit sono riportati nel resoconto della sessione. Nessuna approvazione governance o pubblicazione WordPress implicita.

Le sezioni seguenti conservano il resoconto del consolidamento **prima** dell'autorizzazione a commit/push; le dichiarazioni di mancata integrazione e la proposta finale si riferiscono a quella fase.

## Git status, remote e fetch

- Branch `main`; HEAD e origin/main `98d5ff6e9f7003f2e739c3ef49bf8ad1476b0a0f`. Origin: repository pubblico `github.com/mfabbri/ca-di-malanca-site`.
- Prima: `.codex/`, `.gitignore`, `docs/` non tracciati, nessuna modifica tracciata o in stage. Dopo: stessi gruppi più nuovo `AGENTS.md`; nessuna modifica ai file tracciati o allo stage.
- Primo fetch impedito dall'accesso sandbox a FETCH_HEAD; esecuzione autorizzata ha incontrato errore CA OpenSSL. `git -c http.sslBackend=schannel fetch origin` riuscito con TLS verificato; nessun cambio di configurazione persistente. Fetch aggiorna metadati Git, non checkout/working tree.
- Branch PR letto con `git show`, senza checkout/merge: `origin/feature/editorial-publishing`, commit `2dfe7b87a75d7d92d1dd62f084db3e10d19cb6a4`. Tutti gli otto documenti sotto docs e AGENTS.md letti e preservati in [reference](reference/editorial-publishing/README.md).
- Nessun commit, push, merge, deployment, modifica tema/DB, provisioning, avvio servizi o modifica ACL. La PR non è stata modificata; stato mergeability/CI corrente non verificato tramite API.

## Confronto e consolidamento documentale

| Fonte | Divergenza | Risultato |
|---|---|---|
| Roadmap locale ottobre | Git/child theme e rilascio manuale; baseline storica conclusa | Originale byte-identico in history; vecchio percorso marcato archivio con rimando alla sola roadmap corrente |
| Roadmap PR #1 | T01–T15, CLI, staging, CI/CD; nessuna baseline ottobre | Nuova docs/roadmap.md conserva task/gate e aggiunge T00, evidenze storiche e confini verificati |
| Playbook locali | Nessun routing per CLI/staging/CI-CD; riferimento alla vecchia roadmap | Indice per richiesta, due playbook nuovi, raccordi mirati nei quattro playbook; originali preservati |
| Istruzioni PR | Contratti proposti e T01 parziale | Contratti architecture/environments/deployment/assessment/decision-log copiati dal commit fonte; AGENTS e procedura sessione consolidati |
| Sicurezza rilascio locale | Controllo cronologia descritto in modo incoerente; baseline presentata come attuale | Esplicitati limiti del controllo nomi e validità storica della baseline; backup nuovo prima del rilascio |
| .gitignore locale | WP/dump/cache; niente Python, audit o stato editoriale | Aggiunte esclusioni per Python, segreti annidati, audit/log/stato e percorsi privati/bozze/media riservati |

Gli originali locali sono in [history](history/README.md); gli snapshot remoti sono consultivi e non istruzioni attive. I contratti tecnici non sostituiscono la roadmap. Staging remoto resta obbligatorio per il percorso editoriale; DEV non lo sostituisce. Nessuna CLI o pipeline operativa introdotta da T00.

## Installazione WordPress e checkout Git

- Checkout: `D:\xampp\htdocs\ca-di-malanca-site`; solo tre file tema tracciati e README alla base controllata. Core `wp-includes/version.php` assente.
- Installazione locale documentata: `D:\xampp\htdocs\ca-di-malanca`; stesso file core presente al controllo T00.
- WP-CLI deve puntare all'installazione; Git opera nel checkout. Non è stato verificato alcun collegamento/sync del tema fra i percorsi. Nessuna deduzione su tema attivo, versione attuale o disponibilità DB.
- Lo stato PHP/WP-CLI/MySQL e l'anomalia is_readable del 17 ottobre restano evidenze storiche; non sono stati rieseguiti comandi WordPress o cambiati permessi.

## Routing e uso dei token

Ingresso breve: AGENTS -> current-next-increment -> riga pertinente dell'indice playbook -> sezione roadmap/contratto necessaria. Non leggere archivi e reference a ogni sessione. Non ripetere tentativi REST già falliti senza nuove evidenze. CLI/API prima del browser, ricerca mirata, test simulati, log compatti. Nessun modello o diritto di account presupposto; nessuna delega automatica introdotta.

## Verifiche e limiti

- Fetch riuscito; stato finale senza modifiche tracciate o in stage; tema invariato rispetto a HEAD.
- Snapshot remoti confrontati byte per byte con git show; testo storico della roadmap e script confronto preservati; altri originali locali salvati prima delle modifiche.
- Link Markdown locali attivi risolti; controlli whitespace sul diff di revisione e git diff --check.
- git check-ignore su percorsi sintetici: Python, segreti/config, audit/stato, bozze/media riservati e baseline esclusi; esempi .env.example, documenti, script e config non segrete restano candidabili.
- Revisione dei documenti candidati senza credenziali reali o contenuti editoriali riservati rilevati. Nessun dump, config reale, media o baseline copiato negli snapshot documentali. Non è una scansione completa dei contenuti storici Git.
- Nessun test applicativo: modifica solo documentale e di esclusioni. Nessun test REST, DB o deployment eseguito.
- git diff ordinario è vuoto perché i documenti sono non tracciati: il diff allegato confronta i file correnti con gli originali locali e i documenti PR con il commit fonte. Archivi byte-identici esclusi dal diff per ridurre rumore; report e nuovi documenti inclusi.

## Criticità residue

1. T01 parziale: confermare piano Register.it e capacità attuali, REST/autenticazione/capability, tema/plugin/versioni/template DB. Errori web-reader non equivalgono a status HTTP origin.
2. Staging non verificato/provisionato; isolamento DB/media, preview mobile protetta e accessi minimi ancora da provare. Nessuna sostituzione live con staging.
3. T02 governance proposta, non approvata. T01a/T01b/T02a e T03 restano gate; nessuna CLI, workflow o segreto configurato.
4. Trasporto deployment, protezioni GitHub e fallback approvazione devono essere validati. Backend audit/mapping duraturo protetto da scegliere prima delle scritture; .gitignore non ne garantisce persistenza.
5. .gitignore non protegge file già tracciati né dati privati con nomi non previsti: usare storage esterno protetto, revisione esplicita dei candidati e controllo segreti prima del push. Nessuna riscrittura cronologia autorizzata.
6. Errore CA del backend Git OpenSSL predefinito ancora presente; workaround schannel usato soltanto per questo fetch. Nessuna disabilitazione TLS.
7. Script di confronto storico preservato ma non rieseguito; baseline ottobre non prova attualità live. Prima di rilasciare: backup nuovo, prova della procedura di rollback e consenso specifico.

## Proposta di integrazione nella PR #1 — non eseguita

Titolo suggerito: `docs: consolidate T00 governance and WordPress publishing workflow`.

Descrizione proposta: «Consolida docs/roadmap.md come unica roadmap autorevole, mantenendo le verifiche del 17–18 ottobre e gli originali locali/remoti. Integra routing e playbook con CLI REST, staging isolato e CI/CD controllato; estende le esclusioni per Python, segreti, stato e materiali riservati. Distingue checkout Git e installazione WP. T01 resta parziale e T02 proposto; nessun tema o workflow eseguibile modificato. Verifiche: integrità snapshot, link documentali, whitespace, esclusioni sintetiche e tema invariato. Nessun test live.»

Dopo autorizzazione specifica a branch/commit/push: partire dal branch PR in checkout isolato senza scartare gli untracked correnti; confrontare un nuovo fetch con il commit fonte e riapplicare solo la documentazione consolidata, preservando eventuali aggiornamenti umani. Includere AGENTS, docs attive, archivi documentali, .codex/playbooks e .gitignore con stage esplicito, dopo revisione pubblicabilità. Non aggiungere baseline ZIP, DB, configurazioni reali, audit/stato o media. Riesaminare il diff della PR e i gate, poi aggiornare titolo/descrizione; niente merge o deployment implicito.
