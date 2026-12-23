# Strumenti editoriali locali

Per congelare e ricontrollare il piano T07 consultare
[Pacchetto di promozione congelato](release-freeze.md).

## Confronti delle revisioni private

Gli script `diagnose-staging-revisions.ps1` e
`compare-staging-editorial.ps1` in `scripts/editorial` usano GET REST sul
perimetro previsto. Richiedono consenso specifico alla lettura live e il
riferimento privato della sessione. Il primo confronta stato e hash delle
revisioni. Il secondo confronta testo e struttura HTML per le pagine selezionate.
L’output del confronto può contenere testo editoriale privato e va custodito
come tale.

Per approvare una nuova base conservare snapshot raw recuperabile, hash e
consenso associato. I timestamp aiutano a rilevare variazioni, ma da soli non
identificano con certezza il contenuto revisionato. In caso di conflitto fermare
le scritture e sottoporre le differenze all’operatore.

Gli strumenti di verifica DriveHub distinguono configurazione del modulo,
identità del file, permessi e prova dei byte. Tipo e ruolo redatti dei permessi
possono essere coerenti senza consentire il confronto dell’identità del
proprietario. La corrispondenza di nome e dimensione non attesta l’hash remoto.
Prima di applicare un piano confrontare la trasformazione prevista con la base
corrente. Se coincidono, registrare la riconciliazione privata senza riscrivere.

Il servizio `camalanca.drivehub_reviewed_batch.reviewed_batch` prepara
candidati in memoria da snapshot privati, approvazioni per ID e hash,
collocazioni e mapping media. Richiede lo stesso perimetro di pagine per
snapshot, approvazioni e collocazioni. Conserva le immagini marcate
`retain` e blocca moduli mancanti o associati a hash diversi. Il risultato
non autorizza scritture e non verifica i moduli sul server.

## Strumenti offline

La CLI accetta `preview fonte.json` per generare blocchi Gutenberg oppure HTML con `--format html`. La fonte richiede `source_id`, `slug`, `title`, `type`, `summary` e `markdown`. Sono supportati paragrafi, titoli, liste piatte e collegamenti HTTPS o ad ancore.

`media check manifest.json` controlla campi editoriali, dimensioni, firme iniziali e duplicati di JPEG, PNG, WebP e PDF. La verifica non attesta diritti o integrità completa del formato.

`media plan manifest.json --snapshot media.json --dry-run` confronta il lotto con un'istantanea esplicita e propone creazione o riuso. L'istantanea contiene `media`, una lista di record con `id`, `source_id`, `sha256`, `mime`, `alt`, `caption`, `rights`, `source` e `url` HTTPS. Il comando rifiuta mapping duplicati e differenze di contenuto o metadati per un'identità già presente. L'istantanea deve essere completa e attendibile. Il piano non carica file né crea allegati. Per collegare media già presenti, la fonte può dichiarare `media: ["source-id"]`; `preview` e `draft` accettano `--media-plan piano.json` e producono blocchi immagine per JPEG, PNG e WebP riusabili con ID e URL HTTPS. Per i PDF riusabili producono un collegamento in un paragrafo. Il tipo MIME deve essere dichiarato nel piano. Questa serializzazione richiede allegati WordPress effettivi e non rappresenta moduli DriveHub. Dopo un'operazione autorizzata, `media reconcile --plan piano.json --snapshot dopo.json` confronta il piano con un nuovo inventario: verifica i riusi, riconosce le creazioni già persistite e segnala quelle mancanti, senza ripetere scritture. Drift o identità mancanti per un riuso bloccano la riconciliazione. Gli elementi `create` mancanti richiedono una decisione operativa esplicita; il comando non li carica.

Il servizio `camalanca.media_apply.apply_media_plan` consuma il piano esistente e richiede un uploader esplicito iniettato dal chiamante; non contiene trasporto HTTP o credenziali e non è esposto dalla CLI. Prima dell'upload riapre e ricontrolla i byte, poi persiste mapping e audit JSON atomici in un percorso privato fuori dal checkout. Una risposta incerta resta marcata come ambigua e blocca retry automatici; un piano successivo basato su uno snapshot aggiornato può chiudere l'intent come recuperato soltanto quando identità, hash e metadati corrispondono. I test usano soltanto uploader sintetici. Nessuna scrittura live è stata eseguita; il percorso ledger va scelto e protetto dall'operatore prima di un'integrazione reale.

Prima dell'apply il servizio verifica nella directory del ledger scrittura,
sincronizzazione, sostituzione atomica e rilettura di un file temporaneo.
Un errore blocca l'upload. La prova non certifica ACL, backup o recuperabilità
del supporto. Su Windows la custodia effettiva richiede verifica separata
dei permessi della directory da parte dell'operatore.

Conservare piani, snapshot, mapping, audit e rapporti con dati reali in sede privata.

`draft fonte.json --snapshot stato.json --dry-run` produce un piano per una bozza sulla base di un'istantanea esplicita. Lo snapshot contiene `pages`, con `id`, `source_id`, `slug`, `title`, `status` e `content_sha256`. La completezza e l'attualità dell'istantanea sono necessarie per interpretare il piano.

Il bridge WP-CLI `scripts/editorial/local-draft.php` accetta `snapshot` o `apply` seguito dal percorso del piano. È limitato a installazioni locali con controlli di isolamento e persistenza; non pubblica pagine. Conservare snapshot e piani fuori dal repository quando contengono dati reali.

## Riconciliazione dei metadati WordPress T04

`camalanca.media_metadata.media_description` genera il marcatore CDM1 nella descrizione dell'allegato, associando identità, hash dichiarato e metadati editoriali. La fonte resta nel manifest privato. L'uploader lo usa quando riceve l'identità dal piano.

`attachment_snapshot` converte record REST autenticati in formato snapshot usando i metadati attesi dal manifest privato. Richiede descrizione e didascalia raw, alt, MIME e URL HTTPS della stessa origine. Rifiuta duplicati e divergenze. Il marcatore verifica la coerenza dei metadati dichiarati e non prova l'hash dei byte sul server. L'inventario completo, la conservazione dei metadati da WordPress e la custodia del ledger richiedono verifica sul backend autorizzato. Nessun comando live è esposto.

## Importazione offline dell'inventario T04

`media inventory --export export.json --expected expected.json --origin https://staging.example.test`
produce su standard output lo snapshot utilizzabile da `media plan` e `media reconcile`.
L'export contiene `origin`, `per_page` e `pages`. Ogni pagina contiene
`page`, `total`, `total_pages` e `records`. I totali provengono dagli header
WordPress e i record dalla risposta REST con `context=edit`. Per una raccolta
vuota si conserva la prima risposta con `total_pages=0`. L'elenco atteso
contiene oggetti con `source_id`, `sha256`, `mime`, `alt`, `caption`,
`rights` e `source`.

Il controllo richiede pagine consecutive, totali coerenti e ID univoci.
Verifica origine e metadati degli allegati gestiti. La completezza rispetto
agli allegati visibili dipende dai totali e dai permessi dell'export fornito.
Il comando non contatta WordPress e non certifica l'identità della sessione
o i byte remoti. Conservare export, metadati e output reali fuori dal checkout.

`camalanca.media_rest.WordPressMediaInventory.collect(expected)` raccoglie
lo snapshot tramite GET autenticati, dopo la verifica di sito e account.
Richiede `upload_files`, usa `context=edit` e rispetta `per_page` e
`max_pages` del target. Verifica totali, ordine degli ID, pagine e metadati.
Una raccolta incompleta o incoerente si interrompe. Il risultato ha lo stesso
formato di `media inventory` e può essere salvato in sede privata per
`media plan` e `media reconcile`. La completezza riguarda gli allegati
visibili all'account. Il marcatore non verifica i byte remoti.
Il servizio non è esposto dalla CLI. Il trasporto è verificato con HTTP
simulato. L'accesso reale richiede consenso e target verificato.

## Riconciliazione bozze T05

`draft-inventory --export export.json --identities ids.json --target https://stage.example.test`
converte un export REST fornito in uno snapshot per `draft`. L’export contiene
`target`, `per_page` e `pages`. Ogni elemento di `pages` contiene
`page`, `total`, `total_pages` e `records`. I record richiedono `id`,
`slug`, `status`, `title.raw` e `content.raw` da risposte con
`context=edit`. I totali provengono dagli header REST. Per un elenco vuoto
conservare la prima pagina con `total_pages=0`.

Il file delle identità contiene `target` e `sources`, una lista di oggetti
con `id` e `source_id` verificati indipendentemente. Le pagine non associate
restano nello snapshot con identità nulla. Il comando rifiuta mapping assenti
dall’export, duplicati e paginazione incoerente. L’operatore deve verificare
provenienza, completezza e attualità degli input. Il comando non contatta il sito.

`draft-diff --plan piano.json --snapshot stato.json` confronta il piano
offline e restituisce i nomi dei campi cambiati. Un conflitto richiede revisione.
`draft-batch --source prima.json --source seconda.json --snapshot stato.json --dry-run`
pianifica fino a 100 fonti senza scritture, rifiutando identità o slug duplicati.
Il digest del lotto è deterministico.

Il lotto accetta anche `--media-plan piano-media.json` per fonti che
referenziano media già riusabili. Il piano è condiviso fra le fonti e ogni
riferimento deve risolversi a un allegato univoco. Non vengono caricati file.

`draft-batch-reconcile --plan lotto.json --baseline prima.json --snapshot dopo.json`
confronta il lotto con lo snapshot originale e quello aggiornato. Distingue
bozze recuperate, non applicate e invariate. Modifiche estranee al lotto,
stati inattesi o contenuti divergenti bloccano la riconciliazione. Conservare
baseline e lotto reali in sede privata. Il risultato non autorizza retry o scritture.

`draft-reconcile --plan piano.json --snapshot dopo.json` confronta il piano
offline con un nuovo inventario. Restituisce `not_applied` se lo snapshot è
invariato, `recovered` se la bozza corrisponde alla proposta o `unchanged`
per una proposta già identica. Identità, slug, stato o contenuto in conflitto
richiedono revisione. Il risultato non autorizza un retry.

## Manifest e piano di promozione T07

`release-check manifest.json` valida e normalizza il manifest e restituisce
il digest canonico. I campi richiesti sono `source_id`, `slug`,
`staging_target`, `production_target`, `revision`, `content_sha256`,
`source_commit`, `renderer_version`, `theme_version`, `media`, `parent`
e `links`. Ogni media contiene `source_id`, `sha256`, `staging_id`,
`alt`, `caption`, `rights` e `source`. Il genitore può essere null.

`promote-plan manifest.json --staging staging.json --production production.json --approval approval.json --dry-run`
confronta osservazioni fornite dal chiamante. Lo staging contiene `target`,
`source_id`, `revision`, `content_sha256`. L'approvazione contiene
`manifest_sha256`, `revision`, `target`, `approver`. La produzione
contiene `target`, `pages` e `media`. Le pagine hanno `source_id`,
`id`, `slug`, `status`, i media hanno `source_id`, `id`, `sha256`, `url`.
I riferimenti di pagina devono essere pubblicati e i media già disponibili
con hash corrispondente. Una pagina esistente blocca il piano.

Il piano propone una nuova bozza e restituisce i mapping per la futura
riscrittura dei riferimenti. Il digest verifica coerenza dei dati forniti,
senza autenticare il revisore o certificare la freschezza degli inventari.
Acquisizione delle evidenze, riscrittura effettiva dei blocchi, audit durevole,
verifica del rendering e pubblicazione restano gate separati.

## Riscrittura e verifica pubblicazione T07

`release-render` riceve manifest e i file `--staging`, `--production`,
`--approval`, `--content` (testo Gutenberg UTF-8) e `--links` (lista JSON).
Ogni collegamento contiene `source_id`, `production_id`, `staging_url` e
`production_url`. Gli URL devono appartenere ai rispettivi target.
Il comando verifica l'hash del contenuto, riscrive i blocchi immagine nel
formato del renderer e i collegamenti dichiarati. Blocca riferimenti staging
residui e formati immagine non riconosciuti. Restituisce contenuto e hash
proposti senza scrivere su WordPress.

`publish-check` accetta gli stessi argomenti e richiede `--draft` e
`--publication-approval`. La bozza osservata contiene `target`, `source_id`,
`id`, `status`, `revision`, `content_sha256`. L'approvazione contiene gli
stessi campi escluso `status`, più `manifest_sha256` e `approver`.
Il controllo richiede una bozza con hash del contenuto riscritto e una
approvazione separata della revisione. Restituisce un esito di verifica.
L'autenticità del revisore, la provenienza e la freschezza delle osservazioni
richiedono controlli operativi esterni prima di qualsiasi pubblicazione.
Il file di inventario produzione usato nel rendering è quello precedente
alla creazione della bozza. Conservare dati reali e approvazioni in sede privata.

## Prova riproducibile dei tempi T09

Dalla root del checkout, con Python configurato per il progetto, eseguire
`$env:PYTHONPATH='src'; py -3 -m camalanca timing-compare tests/fixtures/editorial-timing.json`.
La fixture contiene tempi sintetici. Il risultato atteso include due coppie
e una mediana del risparmio per coppia di 50 secondi.

Per una misura reale registrare in sede privata il compito, i tempi manuali
e assistiti per campioni comparabili e la revisione della qualità di ciascun
esito. Usare lo stesso `sample_id` nei due metodi per ogni coppia. Il confronto
resta descrittivo e non dimostra da solo un miglioramento causale.
Per campioni abbinati, `paired_distribution` riporta il numero di coppie
più rapide, invariate e più lente, oltre all’intervallo del tempo risparmiato.

Per T08, `pilot-check` richiede inoltre `media_reviews` quando il manifest
contiene media. Ogni chiave è un `source_id` del manifest e il valore contiene
`sha256`, `reviewer` ed `evidence`. I riferimenti devono identificare la
revisione umana dei diritti per quella versione del file. Il controllo verifica
la coerenza dei riferimenti, senza autenticare il revisore.

## Riconciliazione di una promozione interrotta T07

`promotion-reconcile` usa gli stessi argomenti di `release-render` e richiede
anche `--current` e `--draft`. `--production` indica l'inventario precedente
all'operazione. `--current` indica quello successivo. Il file draft contiene
`null` se non è stata osservata una bozza, oppure i campi della bozza richiesti
da `publish-check`.

Il risultato è `not_applied` quando l'inventario è invariato e non esiste
una bozza osservata. È `recovered` quando una sola nuova bozza coincide
con identità, slug e hash del contenuto riscritto e il resto dell'inventario
è invariato. Le altre variazioni richiedono revisione. Il confronto dipende
dalla completezza e dalla provenienza degli inventari forniti. Nessuna
scrittura, ripetizione automatica o pubblicazione viene eseguita.

## Pubblicazione controllata T07

`camalanca.publication_apply` verifica la revisione approvata, registra
l’intento e riconcilia l’esito mediante inventario e pagina osservata.
`execute_publication` richiede un osservatore aggiornato, un controllo
indipendente di consenso e backup recuperabile e un trasporto di pubblicazione
condizionale alla revisione e all’hash approvati. Se il trasporto non può
garantire la condizione al momento della scrittura, deve rifiutare.
L’autorizzazione deve verificare identità, target e approvazione umana.
Il journal privato deve essere unico per target e conservato in modo durevole.
Un esito incerto richiede `reconcile_publication_intent` prima di riprovare.

`publication-rehearse bundle.json --lost-response` usa solo una simulazione
in memoria. Il bundle contiene `manifest`, `staging`, `production`,
`promotion_approval`, `content`, `links`, `draft` e
`publication_approval`. La revisione osservata deve coincidere con quella
approvata anche dopo la pubblicazione. Se il sistema cambia il token di
revisione, serve una verifica operativa esplicita.
Nessun trasporto live è collegato.

## Esecutore locale T07

`execute_promotion` in `camalanca.promotion_apply` riceve manifest,
osservazioni, approvazione, contenuto, collegamenti e un journal privato.
Il chiamante fornisce `observe()` e `create_draft(payload)`. La prima
funzione restituisce osservazione staging, inventario produzione e bozza
eventuale. La seconda deve creare esclusivamente una nuova bozza.
Il journal deve essere unico e condiviso per target, su storage protetto
e persistente fuori dal checkout. Il lock serializza i processi che usano
lo stesso journal. Dopo un errore ambiguo, `reconcile_intent` risolve
l’operazione tramite osservazioni aggiornate senza scrivere su WordPress.
Per confermare la creazione o riconciliare l’intento, la bozza osservata deve
includere `parent_id`, con zero per una pagina senza genitore.

Il campo facoltativo `featured_media` identifica un media del manifest
tramite `source_id`, oppure vale null per rimuovere l’immagine.
Quando presente, la bozza osservata deve includere `featured_media_id`.
Il chiamante deve verificare separatamente identità, autorizzazione,
autenticità delle evidenze e recuperabilità del journal. Non è collegato
alcun trasporto live o comando di pubblicazione.

`promotion-rehearse bundle.json` simula l’esecutore con un inventario in
memoria e un journal temporaneo. Il bundle contiene `manifest`, `staging`,
`production`, `approval`, `content` e `links`. L’opzione `--lost-response`
simula una risposta persa e verifica la riconciliazione. Nessuna richiesta
WordPress viene inviata. `promotion-journal-status <journal> --target <target>`
legge soltanto i conteggi del journal privato associato al target.

## Collaudo congiunto T07

`release-rehearse bundle.json --lost-promotion --lost-publication` esegue
promozione e pubblicazione sullo stesso inventario simulato. Le due opzioni
provocano risposte perse indipendenti e attivano la riconciliazione senza
ripetere la scrittura. Il bundle usa i campi di `publication-rehearse` e
richiede una bozza coerente con la creazione simulata. L’ID è il massimo
ID di pagine e media più uno, la revisione è `simulated-1` e `parent_id` è
obbligatorio. L’approvazione di pubblicazione fornita deve corrispondere alla
bozza effettivamente simulata. Le approvazioni non vengono generate dal comando.
I journal temporanei e il consenso simulato non attestano autorizzazioni reali.
Nessun trasporto di rete viene utilizzato.

## Verifiche successive T07–T09

`publication-journal-status <journal> --target <target>` restituisce conteggi
redatti e numero di intenti da riconciliare. Richiede un journal esistente
fuori dal checkout e il target corrispondente. Non modifica il journal.

`pilot-check <manifest> --review <review> --require-mobile` richiede almeno
un riscontro mobile con larghezza, navigazione, overflow, media ed evidenza.
`release-rehearse <bundle> --pilot-review <review>` richiede gli stessi
riscontri prima della simulazione congiunta. I riferimenti devono riguardare
la revisione del manifest. La verifica non autentica il revisore.

`timing-study` riporta anche la copertura delle attività con campioni abbinati
e i conteggi di miglioramenti, parità e peggioramenti per tali campioni.
`timing-audit <file>` verifica uno studio abbinato con i riferimenti alle
misure. Il file contiene `study` nel formato di `timing-study`,
`study_sha256` calcolato con `camalanca.release.digest(study)`, `protocol`
come identificatore della procedura e `evidence` indicizzato per `task_id`,
poi per `sample_id`, con riferimenti `manual` e `assisted`. Ogni misura deve
avere `quality_reviewed` vero. Conservare le evidenze reali in sede privata.
Il controllo verifica coerenza e hash forniti, senza attestare l'origine
delle misure o il raggiungimento di un risparmio reale.

# Sostituzioni DriveHub in memoria

`camalanca.drivehub_batch.replacement_batch` prepara copie private da
revisioni raw, blocchi immagine esatti e mapping forniti dal chiamante.
Ogni immagine richiede `source_id`, `sha256`, `src` e `module_id`.
Ogni pagina richiede `page_id`, `revision_sha256`, `raw`, `status` e
`placements` con `source_id` e `block`. Il risultato contiene i contenuti
proposti e gli hash prima e dopo. Trattare il risultato come materiale privato.

Il controllo è offline. Identità e permessi effettivi dei moduli, consenso,
backup e rilettura delle revisioni richiedono verifiche separate prima di
qualsiasi scrittura.
`check_revision_baseline` confronta le mappe complete delle revisioni della
proposta e della base corrente prima di preparare il lotto.

`html_placement_plan` gestisce immagini semplici in blocchi Gutenberg con
didascalia testuale. Conserva esplicitamente le immagini con azione `retain`.
Per `replace` senza modulo restituisce un conteggio delle collocazioni
pendenti e nessun contenuto candidato. Con un modulo fornito produce un blocco
shortcode e conserva la didascalia in un paragrafo. Verificare alt, accessi e
resa visuale del modulo prima di ogni uso.

Il parser PHP locale può verificare una fixture sintetica con
`php tests/support/drivehub-block-parser.php <percorso-wp-includes>`
passando su stdin i blocchi shortcode e paragrafo. Il controllo usa i file
core locali senza avviare WordPress o accedere al database.

`drivehub_readiness` controlla permessi forniti rispetto agli utenti approvati,
SHA-256 dei byte forniti e osservazioni di rendering con cache fredda e calda.
Le osservazioni devono riferirsi allo stesso file, modulo e revisione.
`replacement_readiness` richiede anche confronto revisioni e backup verificato.
Il risultato è destinato alla revisione e non autorizza scritture. Il chiamante
deve acquisire evidenze complete e attendibili e conservarle in sede privata.

## Copie private locali e sostituzioni staging

Gli ID dei moduli DriveHub appartengono all’ambiente che li ha creati.
Un modulo presente nello staging non è automaticamente utilizzabile nel
WordPress locale. Anche pagine con lo stesso titolo possono avere contenuti
diversi. Confrontare identità, stato e hash del contenuto prima di ogni modifica.

`scripts/editorial/apply-drivehub-private.py` prepara le sostituzioni delle
fotografie sui soli ID privati mappati. Conserva i loghi marcati `retain`,
verifica revisioni, configurazione dei moduli e permessi dei file, salva un
backup cifrato prima della scrittura e rilegge il contenuto dopo ogni modifica.
Il piano rifiuta blocchi complessi o ambigui e conserva le didascalie testuali
in paragrafi. Occorre ancora verificare alt e resa dei moduli.

Il controllo `--plan-only` non scrive. `--apply-authorized` richiede consenso
specifico, destinazione HTTPS verificata tramite `--expected-site` e custodia
privata funzionante. Il flag `--accept-unverified-bytes` registra una rinuncia
esplicita dell’operatore alla verifica dei byte remoti. Non attesta l’identità
dei byte. In assenza di tale decisione verificare gli originali con un canale
autenticato autorizzato. Su risposta incerta consultare il journal cifrato e
rileggere la pagina prima di qualsiasi nuovo tentativo. Il ripristino riguarda
solo il contenuto privato interessato e richiede il confronto con la revisione
corrente.

Il processo richiede `CDM_SESSION_INDEX`, `CDM_PRIVATE_MEDIA_FOLDER` e
`CDM_PRIVATE_EDITORIAL_CLEANUP` impostati dall’operatore su riferimenti privati
verificati. Non inserire i loro valori in Git o negli argomenti condivisi.

`scripts/editorial/create-local-private-copies.py` prepara nuove pagine
private nel WordPress locale documentato. `--plan-only` controlla il piano
senza scrivere, mentre `--apply-authorized` crea le copie tramite WP-CLI.
Passare `--php`, `--wp-cli` e `--wp-root` con i percorsi verificati della
propria installazione. Il processo usa i riferimenti privati indicati sopra.
Il bridge verifica host e URL loopback, richiede capacità editoriali locali e
usa un identificatore privato per evitare duplicati. Non sovrascrive le pagine
editoriali esistenti. Se trova una copia già creata, interrompere e riconciliare
il journal prima di riprendere.

Le copie locali di questo flusso incorporano immagini locali con hash
verificato nel contenuto privato. Servono per la revisione visiva mentre
DriveHub locale non è configurato. Non collaudano OAuth, moduli o accessi
DriveHub. La conversione a shortcode richiede una configurazione locale
autorizzata e un mapping separato. Le immagini incorporate aumentano il
contenuto del database e delle eventuali revisioni. Custodire backup e
contenuti locali di conseguenza.

La verifica del rendering core controlla i riferimenti prodotti da WordPress.
La resa effettiva del tema va verificata in una sessione locale autenticata.
Una foto visibile nella Home originale non prova l’uso di DriveHub. Nella
pagina di confronto, l’editor mostra il blocco shortcode e la preview
autenticata mostra il risultato. Una prova visiva con cache calda non attesta
il caricamento a cache fredda né l’identità dei byte originali.

WP-CLI richiede il database locale raggiungibile. Un errore di connessione
va distinto da un controllo di leggibilità dei file fallito nella sandbox.
Verificare il target loopback e la porta nel contesto autorizzato. L’avvio di
MySQL tramite XAMPP è manuale. Apache serve per la visualizzazione nel browser.
