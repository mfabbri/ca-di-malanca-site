# WordPress — media Google Drive e DriveHub sullo staging

Metodo ricavato dal collaudo dell’08/12/2026 su DriveHub gratuito 1.11.10. Non concede accessi o modifiche: riusare i consensi applicabili della sessione senza estenderli a nuovi target. Piano e verifiche aperte soltanto in [roadmap T04](../../docs/roadmap.md#t04--prova-di-fattibilità-google-drive); risultati nell’[assessment](../../docs/assessment.md#prova-media-google-drive-e-drivehub--08122026), confini in [D52–D56](../../docs/decision-log.md). Per le scritture private seguire il [playbook homepage REST](wordpress-homepage-rest.md), per custodia e letture il [playbook REST](wordpress-rest-sola-lettura.md). Restano applicabili [environments](../../docs/environments.md) e [deployment](../../docs/deployment.md).

## Ripresa, campioni e versione

Consultare `drive_storage_trial` e `drivehub_trial` nell’indice privato fuori checkout/webroot: mapping pagina, moduli, file copiati, stato PDF, inventari e audit. Riconciliare gli stati dopo ogni arresto; non ricreare pagina/cartella/file perché la UI iniziale non li mostra.

Distinguere originali e copie autorizzate con ID, nome, MIME, dimensione e hash quando disponibile. Verificare i file locali prima della prima scrittura. Un errore nome/dimensione/hash precedente a ogni richiesta non è un upload fallito; una richiesta partita con esito incerto richiede invece riconciliazione prima del retry. Confermare gli upload con elenco remoto e mapping, non col testo “Preparazione completata” presente nel codice incollato.

Persistere intent prima della modifica, risposta ed esito dopo; rileggere configurazione e permessi effettivi. Bloccare su identità, conflitti, perimetro o audit non verificabili. Aggiornare subito il mapping, conservando gli snapshot precedenti. Se il repository consegna una versione diversa da quella esaminata, fermarsi prima dell’attivazione, riconciliare il pacchetto effettivo e riprendere senza reinstallare quanto già riuscito.

Free comprende Gallery, List ed Embed Documents. Distinguere il video nel lightbox della galleria dal Media Player dedicato e dall’integrazione Media Library Pro; verificare funzioni/licenza della versione candidata prima di promettere un flusso editoriale.

## OAuth limitato e autenticazione WordPress

Il percorso “Selected folders” provato usa `drive.file`: consente nuovi file dell’app ma non mostra automaticamente ogni file già presente o aggiunto direttamente a Drive. Nella prova si sono usate copie caricate tramite DriveHub. Non passare a “Whole Drive” come rimedio implicito a un errore.

Separare login/capability WordPress, nonce del plugin e consenso Google effettivo. Una password applicazione non equivale a cookie/nonce wp-admin: alcune scritture file richiedono il nonce browser anche con credenziale REST valida. Non disabilitare nonce, ampliare ruoli o aggiungere endpoint esecutivi. Se necessario l’operatore esegue il flusso supportato nella propria sessione; il browser dell’agente resta escluso finché non autorizzato diversamente.

`scope=file` salvato e `needs_reconnect=false` non certificano tutti i permessi del token. “Request had insufficient authentication scopes” richiede verifica del consenso sui soli file usati dall’app; riconnessione nello stesso perimetro, senza password/codici/token in chat. Il controller esaminato può rimappare a HTTP 401 un messaggio contenente “auth”: non dedurne una sessione WordPress scaduta. Il 403 del selettore Google non ha avuto causa accertata; non attribuirlo a hosting, Google o account senza riscontri.

## Risposte JSON non valide e routing REST

Confrontare in lettura lo stesso endpoint autenticato tramite percorso pretty e `?rest_route=`: codice HTTP, tipo di risposta e JSON reale. HTML 404 sul primo e JSON 200 sul secondo indicano una differenza di routing, non perdita dell’account o insufficienza del ruolo. Non avviare nuovamente setup/login per la sola schermata vuota causata dal caricamento API fallito.

La correzione temporanea di una scheda con `wp.apiFetch` si perde al reload; anche il menu può riaprire la pagina. Per convertire `path` in `url`, eliminare `path` dalla richiesta inoltrata: lasciarlo può consentire a un altro middleware di sovrascrivere l’URL. Un URL alternativo esplicito, senza `path`, evita tale dipendenza. Preservare metodo, corpo, query, header, nonce e credenziali della sessione.

Frontend e amministrazione usano client distinti: correggere `wp.apiFetch` non corregge automaticamente il `fetch` dei moduli. Restringere ogni adattamento di prova a origin/percorso staging, namespace DriveHub e pagina privata; testare offline produzione esclusa, altre API invariate e conservazione dei parametri. Il codice concreto resta privato. La correzione di pagina non ripara permalink/rewrite e non è automaticamente promuovibile. Niente cambi globali a `.htaccess`, permessi o configurazione per deduzione.

## Pagina privata, moduli e permessi Google

Prima di modificare la pagina posseduta dalla prova confrontare stato privato, hash e template col mapping; preservare i confronti precedenti. Salvare i moduli e inserirne gli shortcode, poi verificare raw persistito, contenitori renderizzati e diniego REST anonimo. Questi controlli non certificano il rendering browser. Separare visibilità video da audio e ricerca temporale.

Login/ruoli WordPress e condivisione Drive sono impostazioni diverse. Per moduli riservati verificare “Keep Files Private” e, quando applicabile, emissione del token stream vincolato al modulo. Il controllo amministratore può seguire un ramo diverso dai visitatori: HTTP 200 da solo non prova il vincolo. Verificare anche il diniego anonimo alle API e, nel perimetro autorizzato, gli URL diretti. La cache immagine su disco richiede una verifica propria per contenuti riservati: la pagina privata non ne prova la protezione.

L’Embed PDF provato usa il visualizzatore Google; con “Keep Files Private” il plugin mostra intenzionalmente l’avviso di documento privato. Non è lo stesso problema REST né prova di file errato. Foto/video possono funzionare tramite proxy senza rendere pubblico il documento.

Quando è già autorizzata la condivisione di una specifica copia PDF:

1. Verificare ID/nome/dimensione della copia, distinti dall’originale, e acquisire i permessi precedenti. Non condividere cartella, account, archivio o altri campioni.
2. Applicare soltanto lettura a chiunque abbia il link e rileggere il permesso effettivo. Il wrapper di creazione permessi esaminato può assorbire errori e restituire un indicatore generico: la risposta di scrittura da sola non basta.
3. Adeguare soltanto il modulo PDF a “Follow Site Setting”, lasciando disattivata la condivisione automatica globale; pagina privata e moduli foto/video invariati. Aggiornare nota del test e mapping.
4. Ricaricare completamente la pagina: `usePreviewAccess` conserva lo stato “private” nella sessione corrente. Riprovare visualizzazione, zoom e download su desktop/telefono.

HTTP 206 anonimo con firma PDF verifica l’accesso ai byte; HTTP 200 del visualizzatore senza redirect login non prova da solo il rendering nel modulo. Assenza di richiesta login riferita dall’operatore non equivale a prova svolta senza sessione Google.

## Misura dello spazio e della banda

Distinguere plugin, cache, eventuali copie locali, database, temporanei e traffico. Drive non sostituisce MySQL per pagine, impostazioni e moduli. La galleria esaminata salva anteprime nella directory `drivehub-cache` sotto uploads e inoltra lo stream tramite hosting. Il pruning giornaliero delle anteprime più vecchie di sette giorni deriva dai sorgenti esaminati, non è una garanzia di occupazione massima.

Site Health può riusare `dirsize_cache`: valori filesystem identici dopo installazione non provano spazio nullo. Le proprietà del File Manager possono mostrare la sola dimensione della directory, per esempio 4 KB, non il totale ricorsivo. La dimensione locale del pacchetto è distinta da quella remota. Il DB condiviso non consente di attribuire il suo delta al solo staging.

Per una misura FTP autorizzata:

- Recuperare dall’indice percorso staging già verificato e accesso esistente, senza stampare/eseguire come codice configurazioni riservate. Verificare TLS prima di inviare credenziali quando non già stabilito; nessun fallback automatico a FTP in chiaro e nessuna generalizzazione dell’eccezione del rilascio child. Il consenso media è distinto e riguarda soltanto la lettura delle due directory.
- Confinare il client alle directory fisiche confermate del plugin e della cache staging. Verificare tipi con MLST/MLSD; rifiutare symlink, traversal, tipi sconosciuti, nomi duplicati e percorsi produzione. Non seguire link fuori dal perimetro.
- Consentire solo autenticazione/navigazione e metadati; escludere STOR, DELE, rinomina, creazione directory, SITE e RETR. Sommare `size` dei soli file da MLSD, ricorrendo a SIZE se necessario. Un 550 non prova directory assente o dimensione zero.
- Imporre limiti a profondità, file, directory e tempo. Testare i guard offline con trasporto simulato; audit e inventari dettagliati restano privati, senza segreti.
- Registrare byte, file, directory, inizio/fine e stato della scansione. Sono dimensioni logiche dei file, non blocchi allocati o una transazione atomica del filesystem. Una scansione incompleta non è un totale affidabile.

La scansione dopo i test non è un confronto cache fredda/calda né un benchmark. Per nuove prove usare baseline e campione rappresentativo, senza cancellare cache o media per iniziativa implicita. Misurare separatamente byte trasmessi e tempi: file piccoli su disco non escludono proxy e consumo di banda. Nuovi accessi/modifiche seguono il perimetro autorizzato nella sessione.

## Custodia e uscita

Rapporti, script concreti, ID account/file/modulo/pagina, URL, credenziali, token, screenshot e hash operativi restano nello spazio privato, non in Git. Nel pubblico conservare metodo, esiti redatti e limiti. Una richiesta di consolidamento non autorizza nuovi test live, installazioni, condivisioni, scritture WordPress, commit, push o pubblicazione. Le autorizzazioni concluse non diventano permessi permanenti.

Il collaudo riguarda versione e campioni indicati. Confrontare risultati reali con requisiti per foto, PDF pubblici/riservati e audio/video; i criteri di adozione, stabilità, editing, versionamento, backup e promozione restano nella roadmap unica.

Fonti, distinte dai risultati: [Free/Pro](https://sovlix.com/docs/what-is-the-difference-between-drivehub-free-and-pro/), [scheda plugin](https://wordpress.org/plugins/drivehub/), [scope Drive](https://developers.google.com/workspace/drive/api/guides/api-specific-auth), [conteggio ricorsivo WinSCP](https://winscp.net/eng/docs/ui_properties).
