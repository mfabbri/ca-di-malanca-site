# Strumenti editoriali locali

La CLI accetta `preview fonte.json` per generare blocchi Gutenberg oppure HTML con `--format html`. La fonte richiede `source_id`, `slug`, `title`, `type`, `summary` e `markdown`. Sono supportati paragrafi, titoli, liste piatte e collegamenti HTTPS o ad ancore.

`media check manifest.json` controlla campi editoriali, dimensioni, firme iniziali e duplicati di JPEG, PNG, WebP e PDF. La verifica non attesta diritti o integrità completa del formato.

`media plan manifest.json --snapshot media.json --dry-run` confronta il lotto con un'istantanea esplicita e propone creazione o riuso. L'istantanea contiene `media`, una lista di record con `id`, `source_id`, `sha256`, `mime`, `alt`, `caption`, `rights` e `source`. Il comando rifiuta mapping duplicati e differenze di contenuto o metadati per un'identità già presente. L'istantanea deve essere completa e attendibile. Il piano non carica file, non crea allegati e non collega media alle bozze. Conservare piani e istantanee con dati reali in sede privata.

`draft fonte.json --snapshot stato.json --dry-run` produce un piano per una bozza sulla base di un'istantanea esplicita. Lo snapshot contiene `pages`, con `id`, `source_id`, `slug`, `title`, `status` e `content_sha256`. La completezza e l'attualità dell'istantanea sono necessarie per interpretare il piano.

Il bridge WP-CLI `scripts/editorial/local-draft.php` accetta `snapshot` o `apply` seguito dal percorso del piano. È limitato a installazioni locali con controlli di isolamento e persistenza; non pubblica pagine. Conservare snapshot e piani fuori dal repository quando contengono dati reali.
