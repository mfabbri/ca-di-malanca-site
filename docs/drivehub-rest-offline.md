# T04 — adattamento REST DriveHub

## Ambienti supportati dall’adattatore

L’adattatore MU supporta `staging`, `local` e `production`. Rimane inattivo
finché `CDM_DH_ENABLED` non è esplicitamente `true` e non risultano verificati
home, versione DriveHub e digest dei due asset. In `local` l’home deve essere
loopback (`localhost`, `127.0.0.1` o `[::1]`). In `production` serve HTTPS e
anche `CDM_DH_PRODUCTION_ENABLED=true`. La configurazione resta esterna a Git.

Le pagine private devono essere elencate in `CDM_DH_PAGE_IDS` oppure indicate
tramite `CDM_DH_PAGE_ID`. Per le pagine pubblicate in locale o produzione serve
anche `CDM_DH_PUBLIC_PAGES=true`. Questo flag abilita soltanto l’adattatore
degli asset sulle pagine indicate. I permessi dei moduli e dei file restano
gestiti da DriveHub e Google Drive. Verificare accesso anonimo, autenticato e
revoca prima di abilitare contenuti pubblici.

Il collaudo privato di creazione pagine resta separato e limitato allo staging.
L’estensione dell’adattatore non autorizza creazioni o pubblicazioni live.
Per il rilascio usare il processo di promozione con manifest e approvazioni.

I test offline dell’adattatore si eseguono con `php tests/drivehub-rest.php`
seguito da `staging`, `local` o `production` e dagli eventuali casi
`invalid`, `multiple`, `remote`, `production` o `public`.

## Perimetro tecnico

L’adattatore è progettato per DriveHub Free 1.11.10. Verificare sempre versione e
digest del pacchetto effettivamente installato. Il percorso `rest_route` permette
di gestire il caso in cui le URL REST riscritte restituiscano HTML 404.

Il client amministrativo usa `wp.apiFetch` e, per gli upload, XHR. Il frontend concatena la base REST al percorso prima di chiamare `fetch`. Con una base a query, il secondo punto interrogativo altera la route. Il filtro PHP da solo non corregge questa concatenazione.

## Candidato locale

Il MU-plugin limita il filtro a `drivehub/v1` nella schermata DriveHub o nella pagina privata configurata. Richiede ambiente staging esplicito, URL home corrispondente, consenso di configurazione, versione esatta e due asset verificati. In assenza dei gate resta inattivo. Il middleware amministrativo conserva le opzioni e sostituisce soltanto `path` con `url`. Il generatore modifica copie dei bundle per il client frontend e i tre percorsi XHR di upload. Non modifica `fetch`, OAuth, nonce, permessi, AJAX o trasferimenti verso Google.

Il generatore `scripts/drivehub-prepare.py` accetta una directory del pacchetto verificato, i due digest attesi da una fonte privata verificata e una nuova directory di uscita esterna al checkout. Richiede ancoraggi univoci e produce copie con digest. Nessun bundle di terzi viene incluso nel repository. I digest attesi non vanno ricavati da un input non verificato per autorizzarne implicitamente l’uso.

## Gate prima di qualsiasi prova live

Verificare consenso specifico, identità staging, versione e digest del pacchetto effettivamente installato, mapping privato della pagina e accessibilità degli asset generati. Configurare fuori Git `WP_ENVIRONMENT_TYPE`, `CDM_DH_ENABLED`, `CDM_DH_HOME`, `CDM_DH_PAGE_ID`, `CDM_DH_ASSET_DIR`, `CDM_DH_ASSET_URL` e `CDM_DH_ASSET_HASHES`. Quest’ultimo associa i nomi `admin.js` e `frontend.js` ai digest delle copie generate. Verificare che gli URL servano esattamente quei file dalla stessa origine HTTPS e che non siano eseguibili come PHP. Conservare backup recuperabile, mapping e audit privatamente. Verificare eventuali adattamenti precedenti della pagina prima della prova.

Il candidato richiede un collaudo autorizzato di amministrazione, upload semplice e riprendibile, galleria, stream-token, rinnovo nonce e accessi anonimi negati. Audio, ricerca temporale, cache, diritti e revoca restano verifiche separate. Nessuna estensione della condivisione o modifica degli originali.

## Ripristino

Disabilitare il flag privato e verificare che gli handle tornino agli asset originali. Ripristinare gli eventuali adattamenti precedenti solo dal backup verificato. Conservare audit e copie fino alla riconciliazione. La correzione del routing del server resta un intervento distinto.

I test locali usano stub PHP e simulazioni JavaScript. Non certificano il rendering o l’installazione remota. T04 resta aperto.

Il test `tests/drivehub-core.php` carica gli hook e le funzioni REST del core WordPress indicato come primo argomento. Il secondo argomento seleziona `staging` o `production` simulati. Usa opzioni sintetiche e non carica la configurazione, il database o i plugin dell’installazione. Verifica anche la concatenazione XHR originale con il parser PHP. È una prova di integrazione del core in sola lettura.

Il normale ambiente DEV richiede una prova separata di runtime per ordine degli script e rendering. Il candidato resta inattivo su DEV per impostazione predefinita. Un’istanza di prova usa e getta richiederebbe isolamento, dati sintetici e blocco delle connessioni esterne. Il routing dell’hosting richiede comunque un collaudo staging autorizzato.

## Verifiche locali

I test PHP e JavaScript usano dati sintetici per verificare routing, isolamento
della configurazione e rifiuto di asset non validi. Il runtime WordPress richiede
una prova distinta, con database locale verificato e autorizzazione esplicita.
Lo script di prova conserva i dati diagnostici fuori dal checkout.

### Collaudo runtime locale della sessione

Il test autorizzato con DriveHub 1.11.10 è terminato con esito positivo.
Il database e gli URL sono stati verificati come loopback prima
dell’attivazione. Sono stati creati snapshot e backup privati.
Il test ha verificato la registrazione delle route, l’accesso autenticato,
il diniego anonimo e l’adattatore inattivo in DEV. Nei contesti staging
simulati in memoria ha verificato middleware amministrativo, routing,
parametri e selezione degli asset frontend.

Il ripristino circoscritto è terminato e DriveHub è stato riconfermato
inattivo. Il backup resta in custodia privata. Non sono stati verificati
upload reali, riproduzione video, audio o rendering su dispositivi.
Il routing del server staging richiede un collaudo distinto.

## Piano offline per il confronto delle immagini

`camalanca.drivehub_comparison.comparison_plan` riceve identità delle immagini,
digest SHA-256, eventuale ID del modulo da riusare e collocazioni per pagina
con digest della revisione. Rifiuta identità duplicate, collocazioni mancanti
e riferimenti ambigui. Il digest del piano cambia al variare delle revisioni
o delle collocazioni. Usare esclusivamente dati sintetici nei test versionati.

Il piano non verifica i byte remoti, i permessi, la persistenza del backup o
l'approvazione umana e non autorizza scritture. Prima di ogni prova live
servono consenso circoscritto, identità del target, snapshot recuperabile,
mapping e journal privati, confronto delle revisioni e riconciliazione degli
esiti incerti. Le copie devono restare private. Verificare separatamente
resa desktop e mobile, riferimenti originali e consumo netto di spazio.

## Contratti locali per più copie private

L’adattatore accetta una lista esplicita di ID interi positivi tramite
`CDM_DH_PAGE_IDS`. Una lista vuota o non valida disabilita il contesto frontend.
In assenza della lista resta valido `CDM_DH_PAGE_ID`. Ogni pagina deve essere
privata. Gli altri gate di ambiente e asset rimangono attivi.

`camalanca.drivehub_replacement.replacement_plan` prepara sostituzioni di blocchi
immagine espliciti su una copia privata con revisione SHA-256 invariata. Conserva
il contenuto esterno ai blocchi e rifiuta didascalie e strutture non supportate.
Il chiamante deve verificare mapping, accessibilità e identità dei moduli.

`camalanca.drivehub_storage.storage_comparison` confronta inventari di byte
forniti dal chiamante. Il risparmio netto viene restituito solo quando entrambi
gli inventari sono dichiarati completi. Includere cache, anteprime e altri file
nell’identico perimetro di hosting. La completezza richiede verifica esterna.

Questi contratti non eseguono operazioni live. Nessuna approvazione o misura
reale è implicita nei test sintetici.

## Esito della revisione visuale

L’operatore ha confermato le fotografie nella Home privata su desktop e
telefono. Il confronto visivo ha utilizzato un adattamento limitato alla
pagina. Il candidato MU-plugin multi-pagina resta locale e richiede un
collaudo e un rilascio separati. La conferma non autorizza la rimozione degli
originali o la pubblicazione.

La misura storica delle directory del plugin e della cache descrive lo spazio
osservato in quel perimetro. Per il risparmio netto occorrono inventari prima
e dopo comparabili, comprese cache, anteprime e copie locali. Database,
temporanei e traffico richiedono misure distinte.
# Pianificazione delle sostituzioni su pagine private

`camalanca.drivehub_reviewed_batch.reviewed_batch` prepara candidati in memoria
da snapshot REST già acquisiti. Passare dizionari con le stesse chiavi per
pagine, approvazioni e collocazioni. Ogni approvazione contiene `id` e
`sha256` del contenuto raw. Ogni pagina contiene `id`, `status` e
`content.raw`. Le collocazioni usano `original`, `src` e `action`.
Per `replace` serve anche `sha256`, con un mapping media indicizzato per
hash che contenga `src` e `module_id`.

La funzione rifiuta revisioni discordanti, mapping incompleti e blocchi
ambigui. Il risultato mantiene `write_authorized=False`. Gli input e i
candidati reali devono restare nel registro privato. Verificare separatamente
identità e permessi dei moduli, backup, consenso e revisioni correnti prima
di qualsiasi scrittura. Il controllo offline non verifica il rendering.
