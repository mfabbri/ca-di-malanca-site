# T04 — adattamento REST DriveHub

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
