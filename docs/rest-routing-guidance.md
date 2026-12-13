# Diagnosi del routing REST

Per individuare la causa di un errore REST, confrontare le risposte delle forme di routing disponibili e verificare l'identità dell'applicazione. Un codice HTTP o un header isolato non identifica necessariamente il livello responsabile.

Quando servono ulteriori verifiche, esaminare la mappatura delle richieste e il passaggio al front controller nell'ambiente autorizzato. Una modifica alla configurazione deve preservare percorso, query, metodo e autenticazione.

Prima di applicare una correzione, revisionare la configurazione proposta e predisporre backup, verifica e rollback. Dopo la modifica verificare accesso autorizzato e diniego anonimo secondo il piano approvato.
