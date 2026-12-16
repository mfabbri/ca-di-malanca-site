# Strumenti editoriali locali

La CLI accetta `preview fonte.json` per generare blocchi Gutenberg oppure HTML con `--format html`. La fonte richiede `source_id`, `slug`, `title`, `type`, `summary` e `markdown`. Sono supportati paragrafi, titoli, liste piatte e collegamenti HTTPS o ad ancore.

`media check manifest.json` controlla campi editoriali, dimensioni, firme iniziali e duplicati di JPEG, PNG, WebP e PDF. La verifica non attesta diritti o integrità completa del formato.

`media plan manifest.json --snapshot media.json --dry-run` confronta il lotto con un'istantanea esplicita e propone creazione o riuso. L'istantanea contiene `media`, una lista di record con `id`, `source_id`, `sha256`, `mime`, `alt`, `caption`, `rights`, `source` e `url` HTTPS. Il comando rifiuta mapping duplicati e differenze di contenuto o metadati per un'identità già presente. L'istantanea deve essere completa e attendibile. Il piano non carica file né crea allegati. Per collegare media già presenti, la fonte può dichiarare `media: ["source-id"]`; `preview` e `draft` accettano `--media-plan piano.json` e producono blocchi immagine solo per riusi con ID e URL HTTPS. Dopo un'operazione autorizzata, `media reconcile --plan piano.json --snapshot dopo.json` confronta il piano con un nuovo inventario: verifica i riusi, riconosce le creazioni già persistite e segnala quelle mancanti, senza ripetere scritture. Drift o identità mancanti per un riuso bloccano la riconciliazione. Gli elementi `create` mancanti richiedono una decisione operativa esplicita; il comando non li carica.

Il servizio `camalanca.media_apply.apply_media_plan` consuma il piano esistente e richiede un uploader esplicito iniettato dal chiamante; non contiene trasporto HTTP o credenziali e non è esposto dalla CLI. Prima dell'upload riapre e ricontrolla i byte, poi persiste mapping e audit JSON atomici in un percorso privato fuori dal checkout. Una risposta incerta resta marcata come ambigua e blocca retry automatici; un piano successivo basato su uno snapshot aggiornato può chiudere l'intent come recuperato soltanto quando identità, hash e metadati corrispondono. I test usano soltanto uploader sintetici. Nessuna scrittura live è stata eseguita; il percorso ledger va scelto e protetto dall'operatore prima di un'integrazione reale.

Conservare piani, snapshot, mapping, audit e rapporti con dati reali in sede privata.

`draft fonte.json --snapshot stato.json --dry-run` produce un piano per una bozza sulla base di un'istantanea esplicita. Lo snapshot contiene `pages`, con `id`, `source_id`, `slug`, `title`, `status` e `content_sha256`. La completezza e l'attualità dell'istantanea sono necessarie per interpretare il piano.

Il bridge WP-CLI `scripts/editorial/local-draft.php` accetta `snapshot` o `apply` seguito dal percorso del piano. È limitato a installazioni locali con controlli di isolamento e persistenza; non pubblica pagine. Conservare snapshot e piani fuori dal repository quando contengono dati reali.

## Riconciliazione dei metadati WordPress T04

`camalanca.media_metadata.media_description` genera il marcatore CDM1 nella descrizione dell'allegato, associando identità, hash dichiarato e metadati editoriali. La fonte resta nel manifest privato. L'uploader lo usa quando riceve l'identità dal piano.

`attachment_snapshot` converte record REST autenticati in formato snapshot usando i metadati attesi dal manifest privato. Richiede descrizione e didascalia raw, alt, MIME e URL HTTPS della stessa origine. Rifiuta duplicati e divergenze. Il marcatore verifica la coerenza dei metadati dichiarati e non prova l'hash dei byte sul server. L'inventario completo, la conservazione dei metadati da WordPress e la custodia del ledger richiedono verifica sul backend autorizzato. Nessun comando live è esposto.
