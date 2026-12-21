# Pacchetto di promozione congelato

Il controllo T07 opera su evidenze locali. Il bundle JSON contiene
`manifest`, `staging`, `production`, `approval`, `content` e `links`,
con gli stessi campi usati da `release-render`.

```powershell
python -m camalanca release-freeze bundle.json
python -m camalanca release-frozen-check package.json --sha256 <HASH_ATTESO> --staging staging.json --production production.json
```

Il primo comando emette il pacchetto completo in JSON su standard output.
Custodirlo in un percorso privato fuori dal checkout. Conservare separatamente
l’hash atteso e la prova dell’approvazione. Il secondo comando accetta anche
il JSON completo emesso dal primo e confronta le osservazioni fornite.

Il controllo verifica integrità e coerenza dei dati forniti. L’hash non è una
firma e non autentica il revisore. Le osservazioni devono essere aggiornate
e verificate indipendentemente prima di un’operazione autorizzata.
Nessun comando accede alla rete o autorizza scritture. Una modifica alle
revisioni o all’inventario richiede un nuovo pacchetto e una nuova revisione.

## Moduli DriveHub

Gli ID dei moduli dipendono dall’installazione. Per contenuti con shortcode
DriveHub, aggiungere al manifest `drivehub`, una lista di record con
`source_id`, `staging_id`, `production_id`, `sha256`, `rights`, `source`,
`access_evidence` e `recovery_evidence`. Gli ultimi due campi identificano
le prove private di accesso e recupero. L’hash riguarda il file associato.

L’inventario di produzione deve includere `drivehub` con record contenenti
`source_id`, `id`, `sha256`, `status`, `access_evidence` e
`recovery_evidence`. L’ID deve corrispondere a `production_id`, lo stato
deve essere `active` e hash e riferimenti devono coincidere con il manifest.
L’approvazione del manifest deve essere rinnovata dopo l’aggiunta del mapping.

Il renderer riscrive gli shortcode semplici con attributo `id` tra virgolette
e rifiuta ID sconosciuti, sintassi non supportata e mapping inutilizzati.
La verifica è offline. Il chiamante deve accertare identità dei moduli,
byte, diritti, accesso e recuperabilità sul target prima di autorizzare il rilascio.
