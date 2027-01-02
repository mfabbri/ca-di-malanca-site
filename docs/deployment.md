# CI/CD and editorial promotion — documented process; deployment execution incomplete

## Stato operativo riconciliato

Non riaprire T01 assessment, la lettura staging T03a o i controlli GitHub T02a
già verificati nel loro perimetro: assessment circoscritto, identità/lettura,
CI e protezione `main`, configurazione degli environment e probe staging.
Per il probe production già eseguito consultare il record privato e non
avviare run duplicate. Il probe è un controllo del gate GitHub, non un
deployment.

Restano distinti e aperti: implementazione e collaudo del workflow FTP
automatizzato per il tema, backend durevole per audit e mapping, verifiche
d’isolamento/capability richieste dalla singola operazione e collaudo
end-to-end T07. Non risultano workflow di deployment staging/produzione. La
verifica dei controlli GitHub non equivale a un deploy.

L’operatore conferma che il piano Register.it attuale non prevede SSH né SFTP;
questo dato è acquisito e non va verificato di nuovo. FTP non cifrato è il
canale di propagazione concordato per file/codice su staging e produzione;
non è richiesta separazione delle credenziali FTP fra ambienti (D91). Le pagine pubbliche
generiche di Register.it presentano File Manager, FTP/SSH e integrazione
Git/AutoGit tra le funzionalità di alcune offerte web hosting
([Web Hosting](https://www.register.it/hosting/web-hosting/),
[comparativa piani](https://www.register.it/hosting/web-hosting/comparativa/)).
Queste pagine non descrivono il piano installato e non contraddicono il dato
account-specifico. FTP non cifrato è deciso; la propagazione deve essere
automatizzata, senza passaggi manuali FTP/File Manager (D92), riusando host,
percorsi e credenziale già custoditi privatamente. La proposta di flusso per
il tema è:

1. Sviluppo e prove sull’installazione WordPress locale, distinta dal checkout.
   Registrare commit e manifest dei soli file del child theme sottoposti a prova.
2. Aprire PR ed eseguire CI. Dopo il merge, usare lo ZIP immutabile prodotto
   dalla CI riuscita su `main` per quel commit. Confrontare commit/digest con
   il manifest locale; se il tema è cambiato dopo le prove locali, ripeterle.
3. Avviare il rilascio staging con `workflow_dispatch`, indicando la run CI
   riuscita su `main`, commit e digest esatti dell’artefatto. Il merge da solo
   non trasferisce file: la dispatch dà l’autorizzazione circoscritta al
   rilascio identificato e evita deploy impliciti a ogni merge. Il job FTP è
   automatico e usa un esecutore privato isolato, riservato a ref fidati e
   capace di accedere alla custodia privata esistente; nessun codice di PR non
   fidata deve girare su quell’esecutore.
4. Serializzare i job per target e vincolare il percorso remoto a quello già
   registrato privatamente. Fare preflight della baseline; fermarsi su deriva,
   collisioni o identità incoerente. Acquisire e rileggere il backup
   recuperabile prima di scrivere. Caricare solo i file inclusi nel manifest e
   diversi dalla baseline, nell’ordine richiesto dalle dipendenze; usare nomi
   temporanei, verificare gli hash e poi rinominare i file nella destinazione
   finale. Non eliminare file remoti fuori dal manifest. Conservare backup,
   audit redatto e riferimenti di recupero fuori da Git/webroot. Verificare
   l’esito remoto e collaudare rollback su staging prima della promozione.
5. Dopo smoke test e revisione visiva staging, attendere il gate di approvazione
   GitHub production. Promuovere lo stesso ZIP e digest, senza ricostruire
   l’artefatto; ripetere backup, verifica e audit sul target production.

La CI conserva oggi gli artefatti per sette giorni. Il workflow deve garantire
che l’artefatto approvato resti disponibile per tutta la finestra di revisione
production oppure conservarne una copia immutabile autorizzata. Le approvazioni
del trigger staging e del gate production non sono upload manuali. D41/D42
documenta una prova FTP sul solo staging, non limita a quell’ambiente il
protocollo concordato.

## Stato della strategia editoriale

La [strategia T07](architecture.md#strategia-di-promozione-confermata) è stata
riesaminata in sola lettura. Il codice disponibile verifica manifest, piano,
riscrittura supportata e approvazione della pubblicazione su dati locali.
L’esecuzione operativa e il collaudo completo restano aperti. Il piano non
concede consenso a scritture, promozione o pubblicazione.

Stato implementazione offline: il comando CLI esposto per T07 è `*-rehearse`
e simula promozione/pubblicazione senza rete. Esistono un executor con
trasporto iniettato e un client HTTPS a rotte limitate, coperti da test
simulati; il client non è collegato a un comando live né a un workflow di
deploy. Journal e mapping hanno controlli di formato e persistenza atomica
nel codice, ma il percorso operativo privato, la custodia e il ripristino sul
target non sono predisposti/collaudati end-to-end. Questo chiude la verifica
offline del contratto, non la promozione reale.
Separate pipelines for code and editorial content. The repository's offline CI runs on pull requests and `main`; the active `Protect main` ruleset requires a PR and the strict `verify` check, with no explicit bypass actors. All changes to `main` must use a pull request. CI passing does not authorize deployment. FTP is the agreed propagation channel for theme code on both staging and production; no separate FTP deploy credentials are required between environments (D91). File transfer must be automated without manual FTP/File Manager steps (D92), reusing the existing privately held host, paths and credential. The accepted flow is local WordPress testing, PR/CI, then an explicit `workflow_dispatch` for staging using the successful `main` CI artifact pinned by commit and digest. After staging review, GitHub's production approval gate authorizes automated transfer of that same artifact. Prefer an isolated private release runner with access to the existing credential custody; it must never execute untrusted PR code. Back up each target before transfer, verify the remote result, retain redacted audit/recovery references privately, and test rollback on staging. Any release must use a trusted ref, explicit scoped authorization and concurrency control. The workflow and these checks remain to be implemented. Both GitHub environments allow only `main` and no tags, with administrator bypass disabled. `staging` has no required reviewer; `production` requires `mfabbri` and permits self-review by intentional operator decision. The production gate probe does not deploy. No staging/production deployment workflow is established.

Offline T03 development with mocked HTTP does not depend on completed CI/CD or staging. The scoped T03a read-only staging check is complete; do not rerun it as a generic prerequisite. Any new target or live test requires its own scope and consent. The T02a GitHub controls are verified; deployment transport and durable audit/mapping remain separate gates before T04/T05 live writes. No change to production approval or publication gates.

## Collaudo manuale dei gate environment (T02a)

La PR #21 è stata unita a `main`; `verify` sulla PR e la CI sul merge sono passati. Il workflow `Environment gate probe (no deployment)` è attivo. Per l’esito production fare riferimento al record privato; l’approvazione dell’environment, quando richiesta, spetta all’approvatore con la propria sessione. Non usare credenziali Codex e non avviare run duplicate. Il workflow non fa checkout, non usa secrets o credenziali e non accede a WordPress, FTP o database: prova solo il gate GitHub, non un deployment o il sito.

Shared database (D17): operations and recovery must be scoped to verified staging tables and writable files. No whole-database restore, prefix-wide rename or staging refresh over production. Prefixes alone do not restrict SQL privileges: verify actual privilege boundaries and document residual shared access before authorizing a live operation. No test writes are authorized by this design revision.

Code release: validate theme artifact and version on staging, approve same artifact for production, retain last known good version and documented restore procedure. Do not copy DB or site-wide settings automatically. Review database-held template changes separately.
Editorial release: approved source package and staging page revision/content hash, source commit, renderer/theme version, media bytes/hash/rights/alt/caption, parent/link graph and target identity in immutable manifest. Staging preview must be accessible on mobile with authentication. Approval binds manifest hash and reviewed revision; changes invalidate approval. Dry-run promotion identifies production conflicts and missing dependencies; remap media IDs, featured images, block URLs, parent IDs and internal links. Fail closed if unresolved or drifted. Production promotion creates a draft only; verify rendered draft and separately authorize publication of the exact approved content. Existing published pages are read-only in MVP. Never bulk push database.
Persist redacted audit and environment-scoped identity mapping in durable protected state (not ephemeral runner or public Git artifacts); choose backend in T02a. Reconcile ambiguous writes, serialize promotions per target, refuse when audit cannot persist. Record actors, hashes, IDs, timestamps and outcomes. Partial failures leave recoverable drafts/media; no automatic deletion. Document WordPress revision recovery and theme rollback, test on staging. No live production deployment until gates verified.

## Backup and recovery

Before updates or releases, verify a relevant recoverable backup, integrity and rollback procedure. Keep private manifests and credentials outside the public repository. See the [backup strategy](backup-ripristino.md) and [recovery playbook](../.codex/playbooks/wordpress-troubleshooting-recupero.md).
