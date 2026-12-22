# WordPress locale: avvio e controlli

## Ambiente di lavoro confermato dall’operatore

- Il sito locale viene eseguito su **Windows con XAMPP**, installato in `D:\xampp`.
- L’installazione WordPress locale documentata è `D:\xampp\htdocs\ca-di-malanca`. Il checkout Git resta separato.
- L’operatore riferisce anche un’installazione locale di Nginx. Il percorso dell’eseguibile e di `nginx.conf` non è ancora verificato.
- Per questo ambiente non usare Ubuntu o WSL come riferimento operativo. Prima di suggerire comandi Nginx, individuare l’installazione effettiva su Windows o chiedere all’operatore il percorso.
- Le configurazioni locali non attestano le regole del server hosting. Per diagnosticare lo staging occorrono evidenze specifiche dell’hosting.

Non avviare servizi, modificare configurazioni o cambiare ACL come effetto collaterale dei controlli.

## Regole

- XAMPP e MySQL si avviano manualmente dal pannello; non sono avviati da Codex.
- La configurazione WordPress deve usare un DB host loopback. Non usare il database live dal checkout locale.
- Non leggere o stampare `wp-config.php`, `.env`, password, chiavi o valori di connessione completi.
- I comandi elencati sono controlli WP-CLI; non eseguire `db import`, `db reset`, `search-replace`, installazioni, aggiornamenti o migrazioni senza richiesta specifica.

## Percorsi locali

- XAMPP: `D:\xampp\xampp-control.exe`
- PHP CLI: `D:\xampp\php\php.exe`
- WP-CLI: `D:\tools\wp-cli\wp-cli.phar`
- WordPress: `D:\xampp\htdocs\ca-di-malanca`

## Checkout e installazione

- Checkout Git corrente: ricavare la root con `git rev-parse --show-toplevel`. La precedente copia `D:\xampp\htdocs\ca-di-malanca-site` non risultava un repository Git nel controllo della sessione corrente.
- Installazione locale documentata: `D:\xampp\htdocs\ca-di-malanca`; `wp-includes/version.php` presente al controllo del 05/12/2026.
- Non dedurre sincronizzazione o collegamenti del child theme fra le due cartelle. Non copiare file o usare symlink senza un piano richiesto. `git` opera nel checkout; WP-CLI usa `--path` dell'installazione, mai la root Git per supposizione.
- Questi controlli di esistenza non dimostrano raggiungibilità DB, versione attuale o stato operativo. PHP/WP-CLI sotto sono strumenti storicamente rilevati. La CLI REST del progetto è descritta in `cli-editoriale.md`.

## Avvio manuale quando serve lavorare sul sito

1. Apri XAMPP Control Panel.
2. Avvia **MySQL** solo per usare il DB locale; avvia **Apache** solo per visualizzare il sito via browser.
3. Prima di usare WP-CLI, controlla che `DB_HOST` sia loopback senza stampare altri valori di configurazione:

   ```powershell
   & 'D:\xampp\php\php.exe' 'D:\tools\wp-cli\wp-cli.phar' --path='D:\xampp\htdocs\ca-di-malanca' config get DB_HOST
   ```

4. Controlla lo stato WordPress:

   ```powershell
   & 'D:\xampp\php\php.exe' 'D:\tools\wp-cli\wp-cli.phar' --path='D:\xampp\htdocs\ca-di-malanca' --skip-plugins --skip-themes core is-installed
   ```

5. Per inventari DB usa soltanto comandi di lettura come `wp post list`, `wp plugin list` e `wp theme list`; controlla il comando specifico prima di eseguirlo.

## Stato rilevato il 17/10/2026

- PHP CLI 8.2.12 e WP-CLI sono eseguibili; `wp --info` termina correttamente.
- `DB_HOST` è loopback e usa la porta MySQL predefinita 3306; il valore completo non viene registrato qui.
- Non risultano processi MySQL/MariaDB né un listener sulla porta 3306. Il DB locale non è quindi raggiungibile in questo momento.
- `wp core is-installed` termina con errore sui permessi dei file WordPress, anche con plugin e temi saltati. WP-CLI controlla con PHP `is_readable()` il file `wp-includes/version.php` ([codice WP-CLI](https://github.com/wp-cli/wp-cli/blob/main/php/WP_CLI/Runner.php)); il controllo locale restituisce `false`, mentre il percorso esiste. La stessa PHP CLI riesce ad aprire il file in modalità read-only con `fopen()`. Una lettura ACL ha trovato regole Allow applicabili e nessuna regola Deny Read applicabile. `--skip-check` non evita il controllo in questa installazione. La causa della discrepanza tra `is_readable()`, apertura del file e ACL non è ancora determinata; non cambiare ACL in blocco.
- Finché `is_readable()` non viene risolto, `wp core is-installed` si arresta prima del controllo del DB. Quindi non permette ancora di determinarne lo stato d'installazione.
- Il servizio non è stato avviato e nessun database è stato creato o importato.

## Preparazione di un DB locale

Quando si decide di popolare il sito locale, creare/usare un database locale con un nome distinto da quello live, e non riutilizzare credenziali o endpoint remoti. Prima di importare un dump, confermare che sia una copia autorizzata e che non contenga dati personali da esporre. Documentare la provenienza del dump e non aggiungerlo a Git.

## Proposta WordPress locale e limiti della sandbox

Una preview HTML è una prova statica, non una modifica visibile nel WordPress locale. Se la richiesta riguarda quest’ultimo, verificare installazione, tema, contenuto e impostazioni di lettura effettivi: la Home locale può differire dalla proposta staging. Con autorizzazione circoscritta, preparare nuove bozze con template verificato, media locali e collegamenti reciproci, conservando contenuti e assegnazione Home precedenti. Non dedurre che la pagina dal titolo Home sia la front page assegnata.

Un elenco processi vuoto, un timeout HTTP o un `is_readable()` negativo nella sandbox non dimostrano che Apache/MySQL siano spenti o che le ACL siano errate. Nella sessione successiva è riuscito l’accesso WP-CLI/HTTP nel contesto autorizzato esterno alla sandbox. Prima di chiedere nuovi avvii o interventi, distinguere quel confine da un guasto del sito con un controllo mirato e l’eventuale revisione di approvazione prevista dall’ambiente; nessun cambio ACL o avvio servizi come tentativo diagnostico. Questo non cancella il riscontro storico né certifica gli ambienti futuri.

Gli account tecnici e i guard GET già predisposti non vanno ampliati per far passare scritture editoriali. Riutilizzare il canale autorizzato per il nuovo perimetro e conservare snapshot/mapping privatamente. Le revisioni staging successive non sincronizzano automaticamente le bozze locali. Per gli indirizzi condivisibili e i limiti della verifica dopo login usare il [playbook homepage](wordpress-homepage-rest.md#link-privati-login-e-redirect-canonico).
