# CLI editoriale — primo incremento T03

T02 approvato dall’operatore il 06/12/2026 per la sola fondazione offline. Implementati localmente package Python e `doctor`, `pages list/get`; nessun trasporto di rete, caricamento di credenziali o scrittura WordPress. I file di codice, configurazione e fixture descritti sotto non sono inclusi nella PR documentale: la riproduzione richiede il checkout locale che li contiene. La [roadmap](roadmap.md) resta il piano.

## Riproduzione senza installazioni

Python 3.11+; verificato con 3.13.17. Nessuna dipendenza runtime esterna. Dalla root del checkout:

```powershell
$env:PYTHONPATH = (Join-Path $PWD 'src')
python -m camalanca doctor --config config/editorial.example.json --fixtures tests/fixtures/editorial-http.json
python -m camalanca pages list --config config/editorial.example.json --fixtures tests/fixtures/editorial-http.json
python -m camalanca pages get 42 --config config/editorial.example.json --fixtures tests/fixtures/editorial-http.json
python -m unittest discover -s tests -p test_editorial_cli.py -v
```

`pyproject.toml` definisce il package `src/camalanca` e l’entry point `camalanca`; non è stata eseguita un’installazione o build del package. I comandi sopra usano il modulo dal sorgente. Gli ID 41–43, i testi e il dominio `.example.test` sono interamente sintetici; non corrispondono alle demo WordPress. Le fixture sono lette da file, non da server; una risposta mancante fallisce senza fallback. Non trasferire configurazioni operative o credenziali in questo esempio.

## Contratti verificati

`doctor` confronta URL WordPress, Home e namespace REST con il target fittizio atteso. Tutti gli URL devono usare HTTPS, rispettare l’origine consentita e non contenere credenziali, query, frammenti o percorsi ambigui. Il REST URL di questo primo incremento usa il percorso standard `wp-json` dell’installazione esplicita, anche in sottocartella. Routing alternativo non implementato.

`pages list/get` verifica prima l’identità, usa soltanto GET e `context=edit`, limita i campi e controlla gli ID restituiti. La lista legge `X-WP-TotalPages` con limite configurabile, rifiuta totali cambiati, ID duplicati e risposte incoerenti. Il contenuto raw Gutenberg è incluso solo in `get`. L’output JSON dichiara sempre `mode=offline`; `doctor` indica autenticazione non verificata e integrazione live non testata.

Timeout positivo e finito, massimo 60 secondi, passato al trasporto simulato; nessun retry automatico. Risposte redirect o URL diversi dalla richiesta vengono rifiutati. Errori auth/HTTP/timeout hanno uscita non zero senza stampare body remoti o dettagli delle eccezioni. Questi sono contratti del client: non certificano TLS, timeout di rete o autenticazione reali, che richiedono l’incremento T03a.

## Esito, file e seguito

27 test `unittest` PASS, con accesso socket vietato durante la suite. Eseguiti anche tutti e tre i comandi da shell con fixture. File predisposti: `pyproject.toml`, `src/camalanca/{__init__,__main__,client,cli}.py`, `config/editorial.example.json`, `tests/test_editorial_cli.py`, `tests/fixtures/editorial-http.json`. Nessun file del tema preesistente modificato.

Prossimo passo: revisione e integrazione separata del codice T03. Prima di T03a servono target/accesso idonei, trasporto HTTPS reale, autenticazione con custodia approvata e consenso ai test live. Non riusare automaticamente credenziali o helper diagnostici privati. T02a e audit/mapping restano gate prima delle scritture T04/T05; nessun comando di scrittura o pubblicazione è implementato. Per annullare questo incremento rivedere e rimuovere soltanto i file Python/config/fixture qui elencati, preservando test del tema e modifiche preesistenti; nessun rollback WordPress necessario.
