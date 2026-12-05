# Staging e CI/CD — procedura proposta

Nessun ambiente o workflow creato in T00. Leggere `docs/environments.md` e `docs/deployment.md` prima di provisioning, pipeline o promozione; consultare `docs/assessment.md` per i blocchi T01. Non assumere che Register.it offra SSH, SFTP o staging nel piano attuale.

1. T01: verificare prodotto/trasporto hosting, controlli GitHub e capacità REST senza cambiamenti. T01a: provisioning solo autorizzato; staging remoto con HTTPS e preview mobile autenticata, DB/media/account separati. Noindex aggiuntivo, non sostituisce autenticazione. Disabilitare email, webhook, analytics e altri effetti produzione; sanificare eventuali cloni autorizzati. Mai usare produzione come staging.
2. T01b: account minimi distinti, isolamento e autenticazione REST verificati anche attraverso la protezione browser. Nessun segreto in Git/chat/log/artifact. DEV locale non sostituisce staging.
3. T02a: CI su PR con lint/schema/test simulati e artifact del solo tema. Nessun segreto live nelle PR; deployment staging solo da ref fidato con autorizzazione scoped, concorrenza serializzata e segreti dell'ambiente. Non eseguire codice PR non fidato con segreti, neppure tramite pull_request_target.
4. Verificare piano/configurazione GitHub, reviewer, branch restriction e bypass. Se manca un gate tecnicamente efficace, usare esecuzione separata controllata dall'operatore; credenziali produzione assenti dal percorso automatico staging. Un solo operatore non equivale a revisione indipendente.
5. Codice: validare artifact/versione su staging, approvare lo stesso artifact immutabile per produzione, conservare precedente versione e rollback. Tema separato da contenuti e template DB; mai copiare il DB staging in produzione.
6. Contenuti: manifest con source/revisione/hash, renderer/tema, media/diritti/metadati e grafo riferimenti; approvazione legata all'hash. Dry-run rileva conflitti e remapping ID/URL. Promozione autorizzata crea solo bozza produzione; pubblicazione richiede consenso separato alla revisione esatta. Modifica dopo review invalida approvazione.
7. Audit redatto e mapping in backend duraturo protetto scelto in T02a; bloccare senza persistenza o identità verificabile. Riconciliare scritture ambigue, non cancellare automaticamente residui. Testare recupero revisioni e rollback tema su staging con autorizzazione.

Questi criteri non sono prova di infrastruttura operativa né autorizzazione a deployment/pubblicazione.
