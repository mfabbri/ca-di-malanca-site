# Canale di bozza in produzione

Il percorso locale collega il pacchetto congelato al controllo del pilota,
all’inventario e al journal di promozione. `ProductionChannel` usa un trasporto
iniettato. `ProductionHTTPS` limita origine, percorso, metodi e parametri,
verifica TLS e non segue redirect o ripete richieste.

## Evidenze richieste

Il chiamante fornisce destinazione e account attesi verificati indipendentemente,
credenziali custodite privatamente e osservazioni aggiornate dello staging.
Fornisce inoltre il mapping delle identità, gli hash dei media verificati
indipendentemente e le prove dei moduli DriveHub. Le sole risposte REST non
dimostrano l’hash dei file. Il manifest deve includere il titolo approvato.
Il consenso deve essere legato ad attore, target e hash del pacchetto.
L’autorizzatore verifica anche backup recuperabile e custodia del journal.

L’inventario richiede pagine complete con contatori coerenti. I riferimenti
media vengono confrontati con gli URL osservati. La verifica del pilota
richiede riscontri mobili e riferimenti per ciascun modulo. Il journal deve
risiedere in un’area privata persistente. Dopo un esito incerto usare
`reconcile_verified_promotion` con l’operazione registrata. Non ripetere
automaticamente la creazione.

## Endpoint server locale

Il client prevede `POST /camalanca/v1/draft-promotions` e
`GET /camalanca/v1/draft-promotions/{operation}` sotto la radice REST.
Il server deve autenticare e autorizzare l’operazione, accettare solo nuove
bozze, vincolare la chiave operazione al contenuto e verificare atomicamente
conflitti e snapshot atteso. Deve impedire duplicati anche con richieste
concorrenti e conservare una ricevuta durevole con operazione, sorgente e ID.
Un esito `not_applied` è valido solo quando il server può escludere una
scrittura ancora in corso. Stati incerti devono restare bloccati.

Il codice in `wordpress/cdm-draft-promotions` implementa l’endpoint e il
journal delle ricevute. Il normale POST WordPress delle pagine non offre
queste garanzie. Il plugin rimane bloccato senza configurazione privata e
guardia di ambiente. Nessuna installazione è automatica.

Il ruolo deve avere `edit_pages` e la capacità dedicata
`cdm_promote_drafts`. L’endpoint richiede HTTPS e autenticazione tramite
password applicazione. Nessuna capacità viene assegnata dal plugin.

Il file indicato da `CDM_PROMOTION_POLICY_FILE` deve essere custodito fuori
dalla directory pubblica con accesso ristretto. Contiene target, mapping
`sources`, media con hash e URL e approvazioni per sorgente con attore,
scadenza, titolo, slug, genitore, immagine in evidenza e hash di contenuto e
inventario. I file media devono essere leggibili nella directory upload
locale verificata. Per DriveHub serve il filtro
`cdm_promotion_drivehub_snapshot` con osservazioni indipendenti aggiornate.

Il plugin usa un blocco MySQL condiviso per coordinare le scritture.
Controlla che la connessione possieda ancora il blocco prima del commit.
La funzione `cdm_promotion_with_writer_lock` permette alle integrazioni
che controllano un’intera scrittura di usare lo stesso blocco.

Il filtro `cdm_promotion_writer_attestation` deve fornire una funzione
che verifichi la copertura degli autori per il sito indicato e la sicurezza
degli effetti esterni. Il plugin si ferma se la verifica manca o fallisce.
Il blocco da solo non copre il pannello WordPress, altri plugin o modifiche
dirette al database. Occorre integrare e collaudare tutti i percorsi rilevanti
prima di attestare la copertura. Un semplice valore di configurazione non
costituisce una verifica.

Le tabelle coinvolte devono supportare transazioni InnoDB e la cache
oggetti esterna deve essere disabilitata.

Per il collaudo dell’installazione, usare due connessioni indipendenti.
La seconda deve attendere o essere rifiutata mentre la prima scrive.
Verificare anche modifiche dal pannello, REST, media e processi pianificati.
Una perdita del blocco o una scrittura fuori coordinamento impedisce
l’abilitazione del canale. Conservare le prove privatamente.

## Controllo preliminare dei sorgenti

Per esaminare una copia locale autorizzata dei plugin usare
`php scripts/editorial/writer-coverage.php --root <directory> --limit 5000`.
Il comando restituisce conteggi e identificatori derivati dai percorsi.
Non stampa il codice. Il controllo esclude alcune directory comuni e indica
se ha raggiunto il limite. Le chiamate dinamiche, le modifiche dirette al
database e altri percorsi possono sfuggire all’analisi.

I test `tests/writer-guard-process.php` e `tests/promotion-writer-guard.php`
verificano esclusione, rilascio, perdita del blocco e revoca delle prove.
Il primo usa due processi locali con un file temporaneo. Il secondo simula
le connessioni MySQL. La CI esegue entrambi senza accesso al sito.

## Prova su WordPress locale

`scripts/editorial/local-writer-lock-test.php` verifica il blocco con due
connessioni WP-CLI indipendenti. La prima crea una pagina sintetica in una
transazione e mantiene il blocco. La seconda verifica che il blocco non sia
disponibile. Dopo il rollback, una nuova connessione verifica il rilascio e
l’assenza della pagina. La prova locale e il controllo sintattico PHP sono
riusciti.

Il test richiede un ambiente locale, tabelle InnoDB e plugin ordinari esclusi
dal caricamento. Non installa il plugin di promozione. Non verifica quindi
che il pannello, REST, i media e i processi pianificati rispettino il blocco.
Questa verifica resta necessaria prima di abilitare il canale sul target.

Un riferimento al blocco o l’assenza di chiamate riconosciute non dimostrano
che tutte le scritture lo rispettino. Per abilitare il canale servono prove
del comportamento effettivo dell’installazione.

Il chiamante deve fornire una verifica indipendente del contratto tramite
`verify_contract` prima di abilitare la scrittura.

Prima dell’uso live servono collaudo del server e della guardia, verifica
del trasporto e delle capability effettive, backup, mapping e audit persistenti
e consenso circoscritto alla bozza. La pubblicazione richiede autorizzazione
separata. I test del trasporto usano un server simulato. La prova del blocco
su WordPress locale è descritta sopra.
