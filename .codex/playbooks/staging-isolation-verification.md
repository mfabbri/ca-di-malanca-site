# Verifica dell'isolamento logico tra staging e produzione

## Scopo e limite

Usare questa procedura quando staging e produzione condividono un database e un'operazione dipende dall'isolamento dei contenuti. La decisione D17 ammette il database condiviso con insiemi di tabelle distinti. Un prefisso diverso, l'URL staging e una risposta REST corretta non dimostrano da soli che il processo staging non possa scrivere dati di produzione.

La verifica è in sola lettura. Non prova isolamento fisico, disponibilità continua, recuperabilità dell'intero database o assenza di ogni effetto dei plugin. Non invia richieste WordPress di scrittura e non modifica privilegi o configurazioni. Per accedere a hosting o database serve il consenso specifico del relativo perimetro.

## Evidenze da riusare

Prima di iniziare, leggere `docs/current-next-increment.md`, la decisione D17, `docs/environments.md` e l'entry pertinente di `session-index.json`. Riutilizzare inventari, snapshot, audit, credenziali e rapporti già indicizzati. Non ripetere censimenti REST, login o predisposizione di credenziali quando il loro risultato è ancora valido.

La prova è pertinente solo se identifica entrambi gli ambienti, l'installazione staging effettiva, l'account database usato da quell'installazione e la data di acquisizione. Un report che attesta soltanto accesso REST, prefissi attesi o protezione via login non chiude questo controllo.

## Procedura

1. **Confermare le installazioni.** Usare il riferimento operativo già verificato per distinguere l'installazione staging da quella produzione. Verificare il target applicativo con una lettura autenticata già autorizzata. Non ricavare il percorso fisico dal dominio o dal checkout Git.

2. **Esaminare il routing WordPress senza mostrare segreti.** Nell'installazione staging, verificare `$table_prefix`, modalità multisite e gli eventuali drop-in o componenti di routing, inclusi `wp-content/db.php`, `sunrise.php` e i MU plugin pertinenti. Non stampare né copiare credenziali o valori di connessione. Registrare privatamente solo il database effettivo, le tabelle restituite dal runtime WordPress e la provenienza dell'ispezione. Confrontare il routing effettivo con quello di produzione tramite una fonte attuale e verificabile.

3. **Inventariare le tabelle, senza righe di contenuto.** Con una sessione DB in sola lettura dell'account applicativo staging, registrare `SELECT DATABASE(), CURRENT_USER()` e l'elenco `SHOW TABLES`. Confrontare i nomi con le tabelle effettive riportate dal runtime per ciascuna installazione. Identificare tutte le tabelle condivise, comprese quelle utenti/usermeta, multisite, plugin e tabelle globali. Non interrogare contenuti o record personali.

4. **Verificare i privilegi effettivi.** Nella stessa sessione dell'account applicativo staging, acquisire `SHOW GRANTS FOR CURRENT_USER`. Confrontare ogni concessione con l'inventario delle tabelle. Una concessione ampia sul database condiviso, su tutte le tabelle o su tabelle usate anche da produzione lascia aperta la scrittura incrociata e non supera il controllo. Il risultato deve mostrare che l'account staging può operare sulle sole tabelle staging necessarie. Gli account amministrativi usati per l'ispezione non dimostrano i limiti dell'account WordPress.

5. **Verificare gli effetti esterni pertinenti.** Confermare che l'aggiornamento della pagina staging non possa inviare email o attivare webhook, analytics o integrazioni di produzione. Se un'operazione modifica media, verificare anche la directory effettiva, i permessi e l'eventuale condivisione dei file. Non estendere questo controllo ai media se l'operazione non li modifica.

6. **Valutare il risultato.** Il controllo passa soltanto se il routing effettivo è noto, le tabelle staging sono distinte da quelle di produzione per l'operazione considerata e i privilegi dell'account staging non consentono scritture sulle tabelle produzione o condivise. Registrare ogni accesso condiviso residuo e spiegare perché non può essere attivato dall'operazione. Se la prova è incompleta o i privilegi sono ampi, mantenere bloccata la scrittura.

7. **Riconciliare la modifica richiesta.** Dopo il superamento del gate, riusare lo snapshot e il piano già conservati. Rileggere solo i record censiti, verificare che gli hash e le revisioni corrispondano e fermarsi in caso di drift o collisione. Confermare backup puntuale recuperabile e audit persistente prima di applicare. Aggiornare solo i record staging autorizzati, quindi rileggere gli stessi record e confrontare il risultato con il piano. Non accedere o modificare produzione.

## Registrazione e criteri di arresto

Nel registro privato conservare timestamp, identificazione dei due ambienti, provenienza e hash dei materiali di configurazione esaminati, mappatura runtime delle tabelle, inventario dei nomi, grants dell'account applicativo staging, tabelle condivise e privilegi residui, verifica degli effetti esterni e verdetto con motivazione. Conservare output grezzi soltanto nello spazio protetto già previsto. Non inserire in Git database name, prefissi reali, nomi account, hostname operativi, credenziali, query con valori personali, raw o dump.

Nel repository pubblicare soltanto il metodo, l'esito redatto e il riferimento alla voce privata aggiornata. Aggiornare lo stato da `BLOCKED_ISOLATION_UNVERIFIED` soltanto dopo aver archiviato evidenze attuali per tutti i controlli applicabili. Un esito storico relativo a un'altra pagina o a una prova grafica non sostituisce questa verifica.

Se il database è condiviso e i grants dell'account staging coprono anche tabelle produzione, non tentare una scrittura di prova né cambiare grants per aggirare il blocco. Preparare separatamente un piano di privilegi limitati alle tabelle staging, con backup e rollback, e richiedere l'autorizzazione specifica prima di applicarlo. Dopo ogni modifica ai privilegi, ripetere la verifica in sola lettura con l'account applicativo staging.
