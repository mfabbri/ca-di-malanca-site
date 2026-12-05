# WordPress: modifica locale e rilascio

## Perimetro del lavoro quotidiano

- Il perimetro predefinito per le modifiche WordPress è `wp-content/themes/ca-di-malanca-child`.
- Modifica altri file solo quando la richiesta li nomina. Non aggiornare o riordinare il core, i temi standard o i plugin come parte di un intervento sul child theme.
- Database, contenuti salvati, upload, credenziali e backup restano fuori dalle modifiche Git ordinarie. Controlla le regole `.gitignore`; non usare `git add -f` per forzare l'aggiunta di dati locali o riservati.
- Prima di preparare un rilascio, controlla i file effettivamente tracciati e presenti nella cartella del tema. Non presumere che una copia di backup locale faccia parte del live o del perimetro di rilascio.
- Non usare `git add -A`: la root può contenere documenti o file locali estranei alla modifica.

## Flusso quotidiano locale

1. Leggi `docs/roadmap.md` e identifica il singolo passo aperto.
2. Parti da una base pulita o da un worktree dedicato. Se ci sono già modifiche locali, identificale prima e non cambiarne branch o contenuto per comodità.
3. Per una nuova modifica, usa un branch locale descrittivo con prefisso `codex/`, per esempio `codex/wp-theme-menu`. Non serve creare un branch per una modifica che l'utente vuole tenere sul branch corrente.
4. Modifica solo i file necessari nel perimetro concordato. Non cambiare database o filesystem remoto.
5. Rivedi stato e diff mirato:

   ```powershell
   git status --short
   git diff -- wp-content/themes/ca-di-malanca-child
   git diff --check -- wp-content/themes/ca-di-malanca-child
   ```

   Per file già in stage, esamina anche `git diff --cached -- <percorsi>`. Controlla che non ci siano file inattesi, configurazioni locali, upload o backup.
6. Quando è stato richiesto un commit, aggiungi solo i percorsi approvati con `git add -- <file>` e ricontrolla `git diff --cached -- <percorsi>` prima del commit. Non includere automaticamente tutte le modifiche del repository.
7. La cronologia osservata qui contiene un messaggio `feat: import WordPress child theme`; non è stata rilevata una convenzione completa. Usa messaggi brevi e descrittivi, per esempio `fix: corregge il menu mobile`. La creazione del commit richiede una richiesta esplicita.
8. Riporta i file cambiati, il risultato della revisione e gli eventuali controlli eseguiti. Esegui i controlli pertinenti alla modifica; per CLI usa HTTP simulato, per documenti verifica link/diff. Test live solo se autorizzati.

## Annullare una modifica locale

- Se la modifica non è stata salvata, usa Annulla nell'editor.
- Se è stata salvata ma non messa in stage, conserva il diff utile e ripristina solo il file modificato da questa attività con `git restore -- <file>`. Il comando elimina le modifiche locali di quel file: controlla il diff e non usarlo se contiene lavoro preesistente da mantenere.
- Se il file è in stage, `git restore --staged -- <file>` lo toglie dall'area di stage ma lascia il contenuto locale. Per eliminare anche la modifica, verifica nuovamente il diff e ripristina solo il file interessato.
- Non usare `git reset`, `git clean` o ripristini ampi per annullare una modifica del tema.
- Per annullare un rilascio remoto serve un backup e un piano di ripristino dei file, oltre ad autorizzazione esplicita. Un ripristino Git locale non modifica il sito.

## Confini di autorizzazione

- La modifica locale dei file richiesti è consentita.
- Commit, push, scrittura nel database, sincronizzazione verso il server e rilascio richiedono una richiesta esplicita per quella specifica azione.
- Non avviare o fermare servizi e non installare o aggiornare plugin o temi come parte di una modifica non correlata.

## Sicurezza Git

- Non leggere o mostrare valori di `wp-config.php`, `.env`, credenziali, token o chiavi.
- In questo repository `wp-config.php` non è tracciato alla revisione controllata durante il trasferimento; il controllo storico del 17/10/2026 sui nomi nella cronologia esaminata non ha rilevato quel percorso. Questo non è una scansione dei contenuti né una garanzia per revisioni successive. Prima di qualunque push, rivedere candidati e rischio di segreti nella cronologia pertinente. Non riscrivere la cronologia senza richiesta esplicita.
- Se si scopre che credenziali reali sono state pubblicate, segnalare la necessità di ruotarle senza riportare i valori nel testo.

## Rilascio

Il perimetro previsto è `wp-content/themes/ca-di-malanca-child`; non sincronizzare la root del repository. Prima del rilascio, verificare il trasporto cifrato supportato dall'hosting e impostare `git-ftp.syncroot` sul child theme se si usa Git-FTP. Non inviare credenziali con FTP non cifrato.

Per un sito già popolato, confrontare prima una copia remota del child theme con la revisione locale. Non usare `git ftp init` come primo passo su un sito esistente. Definire file, destinazione, backup, rollback e verifica successiva; fermarsi prima dell'operazione remota se manca uno di questi elementi o l'autorizzazione specifica.

### Baseline e preparazione del primo rilascio con File Manager

Hosting verificato il 17/10/2026: File Manager disponibile, percorso pubblico `/www`, SFTP/SSH disabilitato secondo lo screenshot Register.it fornito. Non risultava una funzione Backup/SuperBackup nel menu esaminato. Queste osservazioni vanno ricontrollate nel pannello prima di un rilascio.

La baseline disponibile è lo ZIP scaricato dal sito il 17/10/2026. L'utente conferma che proviene dal sito e che il codice non viene modificato da un anno. Il confronto SHA-256 dei tre file tracciati (`functions.php`, `index.php`, `style.css`) con il child theme locale dà `Uguale` per tutti; questo attesta la copia storica, non il live attuale. Prima di un futuro rilascio acquisire una copia aggiornata.

1. Per confrontare un'altra revisione locale, mantenere la copia dello ZIP in `.tmp-wordpress-live-baseline/remote/ca-di-malanca-child/` e lanciare `.codex/playbooks/confronta-child-theme.ps1` dalla root. Esaminare ogni file `Solo remoto`, `Solo locale` o `Contenuto diverso`; non sovrascrivere la copia di baseline.
2. Per un eventuale rilascio futuro, scaricare subito prima una copia aggiornata del tema come backup di rollback e conservarla fuori da `/www`. Nel File Manager verificare che si possano selezionare e ricaricare i singoli file del tema, senza avviare un ripristino sul sito live. Se il pannello non consente di stabilire questa procedura con chiarezza, fermarsi e chiedere al supporto hosting.
3. Annotare la revisione Git scelta e l'elenco esatto dei file candidati. Il percorso di destinazione previsto è `/www/wp-content/themes/ca-di-malanca-child/`; non caricare la root del repository.
4. Prima di sovrascrivere file live, usare il backup del punto 2, controllare i contenuti dei soli file candidati, definire l'ordine di caricamento e il controllo pubblico successivo, e ottenere un'autorizzazione specifica al rilascio. Senza tutti questi elementi non procedere.
5. Se serve il rollback, ricaricare dal File Manager i file corrispondenti alla copia pre-rilascio. Dopo un rilascio autorizzato, controllare `https://camalanca.org/` e le pagine interessate; annotare l'esito. Non usare URL diretti a file PHP come controllo del tema.

## CLI, staging e CI/CD

Per codice CLI/editoriale usare `cli-editoriale.md`; per infrastruttura e promozione `staging-ci-cd.md`. I contratti condivisi sono in `docs/environments.md` e `docs/deployment.md`. Il File Manager è un fallback storicamente osservato, non una pipeline automatica già validata. T01 deve confermare il trasporto effettivo. Staging obbligatorio prima della produzione; artifact tema e promozione contenuti separati, mai DB push. Nessun workflow o deploy implementato da questi documenti.
