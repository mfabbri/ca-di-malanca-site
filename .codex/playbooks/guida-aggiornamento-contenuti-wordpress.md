# Guida semplice: aggiornare una pagina o un articolo

Questa guida serve per le modifiche normali ai contenuti del sito. Si lavora dall'area di amministrazione WordPress: non servono Git, file del sito o comandi.

## Chi deve accedere

Non è necessario che ogni volontario entri in WordPress. L'associazione può incaricare una sola persona, o un piccolo gruppo di referenti, di inserire le modifiche. Gli altri inviano al referente il testo corretto, il nome della pagina o dell'articolo e le eventuali immagini; il referente controlla la richiesta e la aggiorna seguendo questa guida. Solo chi svolge davvero questo compito ha bisogno di un account WordPress personale.

Se nessun referente può occuparsi dell'inserimento, si può chiedere aiuto a una persona autorizzata che gestisce il sito. La richiesta dovrebbe indicare chiaramente cosa cambiare e quale versione sostituisce quella attuale. Non condividere password tra volontari: ciascun editor deve usare il proprio account.

## Prima di iniziare

1. Apri l'indirizzo di amministrazione del sito e accedi con il tuo account personale.
2. Dal menu, scegli **Pagine** per cambiare una pagina del sito oppure **Articoli** per un contenuto pubblicato come notizia o aggiornamento.
3. Cerca il titolo del contenuto. Se la lista è lunga, usa il campo di ricerca e premi **Cerca**.
4. Apri il contenuto corretto e controlla il titolo e il testo prima di modificarlo. Se non sei sicuro che sia quello giusto, fermati e chiedi a chi gestisce il sito.

## Modificare testo e titolo

1. Seleziona il titolo o il blocco di testo da aggiornare.
2. Scrivi la modifica mantenendo chiari paragrafi, titoli ed elenchi. Per aggiungere un paragrafo, usa il pulsante **+** e scegli **Paragrafo**; per un sottotitolo scegli **Titolo**.
3. Per un collegamento, seleziona le parole che devono essere cliccabili, premi l'icona del collegamento e inserisci o incolla l'indirizzo. Riapri il collegamento per controllare che l'indirizzo sia corretto.
4. Controlla il titolo della pagina o dell'articolo e il testo aggiornato. Non cambiare l'indirizzo (slug) o le impostazioni di pubblicazione se non ti è stato chiesto.

## Aggiungere o sostituire un'immagine

1. Seleziona il punto in cui vuoi l'immagine e usa **+** > **Immagine**.
2. Scegli **Carica** per un nuovo file oppure **Libreria media** per un'immagine già presente. Prima di caricare, scegli una foto adatta e con dimensioni ragionevoli; non caricare documenti con dati personali o immagini per cui non hai il permesso di pubblicazione.
3. Dopo averla inserita, controlla che l'immagine sia quella giusta e che si veda bene nell'anteprima.
4. Aggiungi una breve descrizione nel campo **Testo alternativo** quando l'immagine comunica informazioni. Se è puramente decorativa, lascia il campo vuoto.
5. Per sostituire un'immagine esistente, selezionala e usa il comando per sostituirla. Controlla che didascalia, testo alternativo e dimensione restino corretti.

## Controllare e pubblicare

Prima di salvare, fai questi controlli:

- hai aperto la pagina o l'articolo giusto;
- titolo, testo, date, nomi e collegamenti sono corretti;
- immagini e didascalie sono corrette e si leggono bene;
- non sono rimasti appunti, testo provvisorio o duplicati;
- l'anteprima appare corretta anche su uno schermo stretto, se WordPress offre l'anteprima mobile.

Poi:

1. Premi **Anteprima** per rivedere il risultato senza pubblicare la modifica.
2. Se tutto è corretto, premi **Aggiorna** per una pagina o un articolo già pubblicato. Se il contenuto è nuovo e deve essere pubblicato, usa **Pubblica** e conferma solo dopo aver ricontrollato titolo e stato.
3. Riapri la pagina pubblica in una nuova scheda e verifica che la modifica sia visibile. Se non lo è, aggiorna la pagina una volta e ricontrolla.

## Se qualcosa non va

- Se non trovi **Aggiorna** o **Pubblica**, controlla di aver effettuato l'accesso con l'account corretto; non cambiare ruoli o impostazioni.
- Se hai salvato una modifica sbagliata, riapri subito il contenuto. WordPress può offrire **Revisioni** nella barra laterale: scegli una versione precedente e controllala prima di ripristinarla. Se non trovi la versione giusta, chiedi aiuto prima di fare altre modifiche.
- Se un'immagine o un collegamento non funziona, correggi solo quell'elemento e ripeti l'anteprima.
- Se non sei sicuro, non pubblicare: lascia la schermata aperta e chiedi supporto a chi gestisce il sito.

Queste istruzioni riguardano soltanto i contenuti. Modifiche a tema, plugin, impostazioni tecniche o codice seguono il flusso Git separato descritto in `wordpress-modifica-rilascio.md`.

## Revisione editoriale assistita

Per nuove pagine preparate tramite la futura CLI, usare staging protetto e revisione umana di fonti storiche, diritti immagini e anteprima mobile prima della promozione. La bozza produzione non equivale alla pubblicazione: serve approvazione separata della versione esatta. La guida manuale non autorizza Codex a premere Aggiorna/Pubblica. Non inserire bozze o media riservati nel repository pubblico; il percorso tecnico è in `cli-editoriale.md` e `staging-ci-cd.md`.
