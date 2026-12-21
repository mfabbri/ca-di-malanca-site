# Verifica editoriale del pilota T08

Per Purocielo riusare la proposta e il mapping privato corrente indicizzati in `association_review`. Le revisioni staging successive prevalgono sulle vecchie copie locali. Verificare con i responsabili testi, fonti storiche, diritti media e resa mobile. Conservare materiale, riferimenti di revisione e approvazioni in sede privata.

Il comando offline seguente verifica la coerenza dei riferimenti di revisione con il manifest. Non acquisisce contenuti, non autentica i revisori e non pubblica.

```powershell
python -m camalanca pilot-check manifest.json --review review.json
```

Il file di revisione contiene `source_id`, `revision`, `manifest_sha256` e `reviews`. Quest’ultimo contiene `texts`, `sources`, `media_rights` e `mobile`. Ogni voce contiene `reviewer` ed `evidence`, identificatori di riferimenti custoditi privatamente. Il digest si ottiene con `release-check`. I riferimenti devono corrispondere a revisioni umane effettivamente svolte sul manifest indicato.

Quando il manifest contiene media, aggiungere `media_reviews`. Ogni voce
è indicizzata per `source_id` del media e contiene `sha256`, `reviewer`
ed `evidence`. Il controllo verifica la corrispondenza degli hash.

Quando il manifest contiene moduli DriveHub, aggiungere `drivehub_reviews`.
Le chiavi corrispondono ai `source_id` dei moduli. Ogni voce contiene
`sha256`, `reviewer` ed `evidence`. Il controllo rifiuta moduli mancanti,
aggiuntivi o con hash diverso. Riutilizzare i riferimenti alle verifiche già
svolte quando corrispondono al manifest.

La verifica della coerenza lascia aperti promozione T07, verifica della bozza di produzione e autorizzazione distinta alla pubblicazione. Usare `publish-check` per il controllo della revisione della bozza e dell’approvazione separata. Il comando produce solo un esito offline.

Facoltativamente `mobile_checks` contiene una lista di riscontri con
`width` in pixel, `overflow`, `navigation`, `media` e `evidence`.
Per ogni larghezza distinta fino a 768 pixel i tre esiti devono essere
`pass`. Il riferimento identifica la prova custodita privatamente.
La presenza del campo non dimostra l’esecuzione della prova sul dispositivo.

Per verificare anche la revisione del pilota durante il controllo della bozza
di produzione, aggiungere `--pilot-review <file>` a `publish-check`.
Il comando verifica entrambi i gruppi di riferimenti sullo stesso manifest
e richiede almeno un riscontro in `mobile_checks`. Per richiederlo anche
in `pilot-check` usare `--require-mobile`.

## Riutilizzo delle verifiche umane

L’operatore ha confermato di aver verificato tutti i media, inclusi i PDF,
e la corrispondenza delle immagini. Riutilizzare queste verifiche per gli
elementi effettivamente esaminati. Il mapping associa ogni punto d’uso alla
copia di destinazione. Confrontarlo con il manifest e con le copie osservate
prima della promozione. Non richiedere nuovamente la verifica umana degli
stessi elementi senza una modifica pertinente.

La conferma dell’operatore non misura da sola l’hash dei file remoti.
Conservare riferimenti e mapping nel registro privato.
