# CLI editoriale — primo incremento T03

T02 approvato dall’operatore il 06/12/2026 per la sola fondazione offline. Il package Python e i comandi `doctor`, `pages list/get` sono integrati in `main` tramite PR #9. Questi comandi usano ancora fixture, senza trasporto di rete o credenziali reali. Il candidato T03a `src/camalanca/staging.py` è separato dalla CLI e richiede gate e collaudo live dedicati; il workflow locale media/preview/draft è documentato in [editorial-local.md](editorial-local.md). Stato verificato staticamente sul commit `961a919` del 13/12/2026, senza riesecuzione dei test. La [roadmap](roadmap.md) resta il piano.

## Riproduzione senza installazioni

Python 3.11+; verificato con 3.13.17. Nessuna dipendenza runtime esterna. Dalla root del checkout:

```powershell
$env:PYTHONPATH = (Join-Path $PWD 'src')
python -m camalanca doctor --config config/editorial.example.json --fixtures tests/fixtures/editorial-http.json
python -m camalanca pages list --config config/editorial.example.json --fixtures tests/fixtures/editorial-http.json
python -m camalanca pages get 42 --config config/editorial.example.json --fixtures tests/fixtures/editorial-http.json
python -m unittest discover -s tests -p test_editorial_cli.py -v
```

`pyproject.toml` definisce il package `src/camalanca` e l’entry point `camalanca`. I comandi sopra usano il modulo dal sorgente. Gli ID 41–43, i testi e il dominio `.example.test` sono interamente sintetici; non corrispondono alle demo WordPress. Le fixture sono lette da file, non da server; una risposta mancante fallisce senza fallback. Non trasferire configurazioni operative o credenziali in questo esempio.

## Contratti verificati

`doctor` confronta URL WordPress, Home e namespace REST con il target fittizio atteso. Tutti gli URL devono usare HTTPS, rispettare l’origine consentita e non contenere credenziali, query, frammenti o percorsi ambigui. Il REST URL di questo primo incremento usa il percorso standard `wp-json` dell’installazione esplicita, anche in sottocartella. Routing alternativo non implementato.

`pages list/get` verifica prima l’identità, usa soltanto GET e `context=edit`, limita i campi e controlla gli ID restituiti. La lista legge `X-WP-TotalPages` con limite configurabile, rifiuta totali cambiati, ID duplicati e risposte incoerenti. Il contenuto raw Gutenberg è incluso solo in `get`. L’output JSON dichiara sempre `mode=offline`; `doctor` indica autenticazione non verificata e integrazione live non testata.

Timeout positivo e finito, massimo 60 secondi, passato al trasporto simulato; nessun retry automatico. Risposte redirect o URL diversi dalla richiesta vengono rifiutati. Errori auth/HTTP/timeout hanno uscita non zero senza stampare body remoti o dettagli delle eccezioni. Questi sono contratti del client: non certificano TLS, timeout di rete o autenticazione reali, che richiedono l’incremento T03a.

## Esiti storici, file e seguito

Le verifiche sottostanti sono resoconti locali precedenti all'integrazione pubblica, non nuovi esiti. L'albero corrente contiene 32 metodi di test T03 e 10 metodi di test T03a; gli altri test editoriali sono separati.

Il candidato aggiornato ha superato sei verifiche in una directory temporanea: costruzione e inventario della distribuzione sorgente, build offline della wheel da quell’archivio, confronto byte per byte dei quattro moduli e verifica di metadati ed entry point, installazione isolata, esecuzione dei tre comandi e dei due percorsi d’errore da fuori checkout, esecuzione dei 32 test contro il pacchetto installato. Python 3.13 ha eseguito il collaudo; il requisito dichiarato nel pacchetto è Python 3.11+.

Ultima revisione T03. Configurazione limitata a 64.000 byte e fixture a 2.000.000 byte durante la lettura. Il JSON troppo annidato produce un errore CLI gestito. Gli URL di risposta nelle fixture e i namespace nell’indice REST devono essere stringhe. Suite dai sorgenti con 32 test superati.

Prima dell’integrazione tramite PR #9, i candidati di codice erano `pyproject.toml`, i quattro moduli in `src/camalanca/`, `config/editorial.example.json`, `tests/test_editorial_cli.py` e `tests/fixtures/editorial-http.json`. L’inventario Git locale ha confermato questi otto percorsi. Aggiungere solo i documenti T03 pertinenti dopo aver esaminato le modifiche preesistenti nei documenti condivisi.

Verifica d’integrazione locale: (1) assemblata una copia temporanea dei quattro moduli e del manifest di build, (2) costruita la wheel con `pip wheel --no-index --no-deps --no-build-isolation`, (3) controllati inventario ed entry point della wheel, (4) installata la wheel in una directory temporanea con `pip install --no-index --no-deps --target`, (5) eseguiti i tre comandi installati con fixture sintetiche da fuori checkout, (6) verificati fixture obbligatoria e risposta mancante, poi rieseguiti i 31 test contro il pacchetto installato. Tutti i controlli superati. L’integrazione in Git è poi avvenuta tramite PR #9.

La revisione successiva ha verificato quattro controlli: URL senza delimitatori vuoti o separatori di percorso ripetuti, chiavi JSON univoche, elenco `responses` obbligatoriamente di tipo array e stato HTTP 200 per le letture con corpo JSON. La suite aggiornata passa 31 test con HTTP simulato.

Tre incrementi di revisione locale verificati con 30 test HTTP simulati: rifiuto delle intestazioni di paginazione ambigue o eccessive, validazione del timeout anche per interi JSON molto grandi e verifica di `content.raw` in `pages get`. Una stringa vuota rappresenta una pagina senza contenuto e rimane valida.

Revisione locale del 12/12/2026: il parser delle fixture controlla esplicitamente il tipo della route; la paginazione rifiuta header duplicati con diversa capitalizzazione e valori numerici troppo lunghi prima della conversione. La suite aggiornata comprende 29 test PASS con HTTP simulato. Il controllo della route rende esplicito un rifiuto già gestito; non costituisce una nuova funzionalità. Nessuna integrazione live o pubblicazione del codice è stata eseguita.

27 test `unittest` PASS, con accesso socket vietato durante la suite. Eseguiti anche tutti e tre i comandi da shell con fixture. File predisposti: `pyproject.toml`, `src/camalanca/{__init__,__main__,client,cli}.py`, `config/editorial.example.json`, `tests/test_editorial_cli.py`, `tests/fixtures/editorial-http.json`. Nessun file del tema preesistente modificato.

T03 è integrato in main. T03a dispone di un candidato HTTPS read-only con test simulati; prima del collaudo reale servono target/accesso idonei, autenticazione con custodia approvata e consenso ai test live. `verify_staging` non è un comando della CLI pubblica. Non riusare automaticamente credenziali o helper diagnostici privati. T02a e audit/mapping restano gate prima delle scritture T04/T05; nessun comando CLI di scrittura remota o pubblicazione è implementato; il bridge WP-CLI locale è distinto. Per un eventuale revert Git considerare le dipendenze introdotte dopo PR #9; non cancellare i file condivisi dal workflow editoriale successivo.
