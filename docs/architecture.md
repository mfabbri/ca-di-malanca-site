# Architecture — v0.3, offline scope approved

WordPress stays the published-content authority; repository stores publishing code, schemas, templates, tests and optional reviewed source packages. Do not assume Git is the canonical store for CMS edits. Initial target Python 3.11+ (confirm local runtime in T03), standard package with a small HTTP client and CLI; avoid extra services until needed.

## Flow
Reviewed editorial material -> structured page source (Markdown + validated metadata) -> deterministic renderer -> local preview/plan -> media upload and Gutenberg-compatible draft on protected staging via REST -> authenticated mobile WP preview -> immutable reviewed release manifest -> production promotion plan -> explicit approval -> production draft with remapped references -> verification -> explicit publish -> audit. Me.Mo.Ri.A supplies only reviewed export material with provenance; no writeback.

## Proposed CLI

Il testo seguente conserva il progetto iniziale di T03. Per i comandi
attualmente disponibili vedere [la guida editoriale](editorial-local.md) e
la strategia di promozione in fondo al documento.
The operator approved T02 only for offline T03. A local Python foundation implements `doctor` and `pages list/get` with mandatory synthetic HTTP fixtures, fictitious configuration, target validation, bounded pagination and a timeout contract. No network transport or credential loading is wired in this increment. Code/tests are excluded from the documentation-only PR; see [offline CLI](cli-offline.md) for reproduction and limits.

Future design targets: preview SOURCE; draft SOURCE --env staging --dry-run; draft SOURCE --env staging --apply; diff SOURCE_ID; promote SOURCE_ID --revision REV --dry-run; promote SOURCE_ID --revision REV --apply; publish SOURCE_ID --env production --revision REV --apply. These commands remain unimplemented. Default no writes. All writes require explicit environment/target and --apply. Production write requires operator approval; promote targets production explicitly in its validated plan and creates only a draft in MVP. A separate publish action is required. Publication checks exact reviewed revision and current remote state, refuses stale or unexpected changes. No auto-publish or automatic deletion. Existing published pages are read-only in MVP; later update workflow needs separate review and rollback design.

## REST integration
Use /wp-json/wp/v2/pages and /media; discover availability from REST index (including alternative routing if required). HTTPS application passwords with least privilege; secrets only in environment/secret manager. Bound request timeouts, retry only safe operations unless reconciliation proves no duplicate, pagination, clear status errors, no logging auth headers. Store environment-scoped durable mapping source ID -> remote page/media ID and content hash; verify remote modified/revision and content before update. Reconcile ambiguous writes, fail closed on conflicts, avoid slug-only identity. Record operation ID, target, IDs, hashes, result and timestamps in redacted local audit. Do not commit operational state or private assets.

## Content contract (proposed)
Stable source_id, slug, title, type, optional parent, summary, ordered sections, media references with alt/caption/rights/source, bibliographic references, editorial approval metadata. No arbitrary scripts or raw untrusted HTML. Validate paths and allowed media types; escape content. Prefer native Gutenberg blocks and reusable block patterns; actual theme integration depends on T01. Local preview is approximate until WordPress staging rendering confirms it.

## Tests and deployment
T03 builds the offline foundation after scoped T02 approval, using synthetic fixtures and mocked HTTP without staging, CI/CD or a running local WordPress. T03a separately validates read-only staging integration after T01b and explicit live-test consent. T02a and durable audit/mapping precede T04/T05 live writes. Theme divergence must be resolved before theme release and rendering validation; it does not block the generic offline REST client.

Mock REST responses for auth failures, pagination, media validation, idempotency, conflicts, ambiguous timeouts, draft-only behavior and publish gates. Staging smoke tests with explicit consent; live production changes separately approved. Document recovery using WordPress revisions or saved pre-change state; never promise rollback of media deletion. Keep museum Three.js/WebAR independent of CLI, share reviewed content only through a defined export.

## Archiviazione dei media

L’obiettivo dell’operatore è ridurre lo spazio occupato sull’hosting.
Per i nuovi contenuti preferire Google Drive tramite DriveHub per immagini e
PDF quando il percorso è verificato sul target e soddisfa accessibilità,
diritti, permessi, prestazioni e requisiti editoriali. Conservare metadati,
provenienza e riferimenti di versione nel mapping privato per ambiente.
Verificare lo spazio effettivo, incluse cache e anteprime. Se il percorso non
è idoneo, documentare il limite e usare la Libreria media WordPress quando
necessario. I moduli DriveHub richiedono mapping propri per ambiente.

La preferenza non autorizza a spostare o eliminare media esistenti, ampliare
la condivisione o modificare la produzione. Per ogni trasferimento servono
perimetro autorizzato, backup recuperabile, verifica di integrità e rendering,
aggiornamento controllato dei riferimenti e audit. Conservare gli originali
fino alla verifica e a un’eventuale autorizzazione distinta alla rimozione.
Il collaudo DriveHub resta parziale. Vedi [verifiche](drivehub-rest-offline.md).

## Environment and promotion contracts

See docs/environments.md and docs/deployment.md. Staging is mandatory before production. Release manifest binds source ID, reviewed staging revision/content hash, source commit, renderer/theme version, media bytes and metadata, reference graph and target identity. Promotion remaps IDs and URLs; never copies database or staging credentials. Fail closed if references cannot resolve, staging changed, production drifted, or audit/state cannot persist. No secrets in manifests. Existing published pages remain read-only in MVP. Separate theme deployment from content promotion.

## Flusso di rilascio del codice tema

Il rilascio del child theme è distinto dalla promozione editoriale T07. Le prove
partono dall’installazione WordPress locale, distinta dal checkout; staging
resta il passaggio obbligatorio prima della produzione.

1. Provare localmente il commit candidato e registrare commit e manifest dei
   file del child theme coperti dalle prove.
2. Eseguire PR e CI. Dopo il merge, usare l’artefatto ZIP immutabile prodotto
   dalla CI riuscita su `main` per quel commit. Confrontare commit/digest con
   il manifest locale; ripetere le prove locali se il tema è cambiato.
3. Avviare staging con `workflow_dispatch`, indicando la run CI e l’artefatto
   esatto. Non distribuire automaticamente solo perché il merge è riuscito.
   L’upload FTP è automatico e usa un esecutore privato isolato, riservato a
   ref fidati e con accesso alla custodia privata esistente; non esegue codice
   di PR non fidate.
4. Acquisire e verificare un backup prima di ciascun trasferimento; distribuire
   solo i file del child theme, verificare gli hash remoti e conservare audit e
   riferimenti di recupero in sede privata. Provare il rollback su staging.
5. Dopo smoke test e revisione visiva staging, attendere l’approvazione
   dell’environment production e trasferire lo stesso artefatto e digest,
   senza ricostruirlo. Ripetere backup e verifica per il target production.

La durata attuale dell’artefatto CI è sette giorni. Il processo deve conservarlo
fino alla decisione production, senza sostituirlo con una ricostruzione. FTP,
credenziale comune e assenza di upload manuali sono già decisi in D90–D92;
implementazione del workflow, runner, backup, audit e rollback verificato
restano da completare.

## Strategia di promozione confermata

La revisione architettonica in sola lettura ha confermato il percorso T07.
Le dipendenze operative restano T05, T06 e T02a. La roadmap governa l’ordine
del lavoro. I controlli locali non chiudono questi gate.

1. Completare i prerequisiti e revisionare la pagina sullo staging protetto,
   anche da mobile. La consultazione manuale dalla console WordPress è la
   modalità accettata dall’operatore.
2. Fissare un manifest con identità della fonte e dei target, revisione e hash
   del contenuto, commit, versioni del renderer e del tema, media con diritti
   e metadati, genitore e collegamenti. Legare l’approvazione al digest e alla
   revisione. Una modifica richiede nuova revisione.
3. Confrontare inventari aggiornati e generare il piano senza scritture.
   Risolvere ID e URL di produzione per media, genitore e collegamenti.
   Bloccare conflitti, riferimenti mancanti e revisioni cambiate.
4. Dopo autorizzazione circoscritta, creare una nuova bozza in produzione.
   Verificarne contenuto e rendering. Le pagine pubblicate restano in sola
   lettura nel perimetro MVP.
5. Richiedere un consenso separato alla pubblicazione della precisa revisione
   verificata. Registrare esiti e recuperare eventuali operazioni ambigue prima
   di qualsiasi nuovo tentativo.

### Copertura attuale

`release-check`, `promote-plan`, `release-render` e `publish-check`
validano dati forniti in locale. Il piano e la riscrittura coprono i blocchi
immagine e i collegamenti dichiarati nel formato supportato. Il manifest non
ha un campo dedicato all’immagine in evidenza. I digest non autenticano
approvatori o freschezza degli inventari.

Restano da progettare e verificare l’esecutore operativo, la gestione
dell’immagine in evidenza, la custodia durevole di audit e mapping, la
serializzazione per target e il recupero su esiti ambigui. Il collaudo
end-to-end richiede perimetro, backup recuperabile e consensi distinti.

## Flusso di lavoro locale, staging e produzione

Il checkout Git contiene il codice del tema e degli strumenti. L’installazione
WordPress locale è separata. Il lavoro sui contenuti parte da una copia locale
selettiva della revisione staging, con mapping degli ID per ambiente.

1. Acquisire in sola lettura la pagina privata staging e conservarne snapshot
   cifrato, hash, revisione, template, genitore e riferimenti media.
2. Confrontare le pagine locali esistenti. Dopo backup recuperabile e consenso
   alla scrittura locale, creare una bozza separata o aggiornare soltanto la
   bozza esplicitamente mappata. Non sovrascrivere pagine per somiglianza del titolo.
3. Modificare la bozza in locale. Verificare blocchi, collegamenti, template e
   media. Conservare il mapping fra identità editoriale, ID locali e ID staging.
4. Prima di scrivere sullo staging, rileggere la revisione corrente e confrontarla
   con la baseline. Fermarsi in caso di modifiche concorrenti. Preparare backup
   e piano di ripristino circoscritto alla pagina e ai media interessati.
   La scrittura staging richiede consenso specifico.
5. Sullo staging protetto verificare rendering desktop/mobile, fonti e diritti.
   Congelare manifest e hash della revisione approvata. Tracciare separatamente
   moduli DriveHub, file, permessi e shortcode per ciascun ambiente.
6. Preparare il piano T07 contro inventari aggiornati. Dopo autorizzazione
   distinta creare una nuova bozza in produzione, verificarne contenuto e
   rendering e richiedere un’ulteriore approvazione per pubblicare.
7. Conservare mapping e audit in sede privata. In caso di esito incerto
   riconciliare prima di riprovare. Non copiare o ripristinare per intero il
   database condiviso. Il rilascio del codice segue un percorso separato.

Le modifiche successive invalidano l’approvazione della revisione precedente.
I controlli operativi T02a e T07 restano necessari per i rispettivi rilasci.

La [guida tra ambienti](flusso-editoriale-ambienti.md) raccoglie il flusso
selettivo, i confini delle autorizzazioni e le configurazioni ancora mancanti.
