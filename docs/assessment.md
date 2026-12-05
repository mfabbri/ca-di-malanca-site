# T01 — assessment tecnico in sola lettura

Data: 05/12/2026. **Stato: parziale, controlli operatore ancora necessari.** Fonte documentale: PR #1, commit T00 `d620a6ce87c1988cf9cdc61111b97ebd1b8df7be`, confermato via API come head della PR aperta. Nessuna credenziale richiesta o ricevuta; nessuna modifica a tema, DB, servizi, ambienti o impostazioni GitHub. Aggiornamento documentale integrato nel branch della PR #1 su autorizzazione separata del 05/12/2026 a commit e push; T01 resta parziale.

## Metodo e limiti

Nuova evidenza rispetto ai precedenti errori del web reader: GET HTTPS diretti anonimi con Python urllib e verifica TLS, timeout limitato, campi REST ridotti. Nessun POST/PUT/PATCH/DELETE, login, generazione Application Password, query DB o bootstrap WordPress. Corpi HTTP esaminati in memoria, non salvati; nessun contenuto di pagine/media, account, cookie o configurazione reale incluso nel rapporto. Osservazioni puntuali, non prova di disponibilità continua; risposte possono riflettere cache/proxy. Nessun aggiramento di protezioni.

## Sito pubblico e REST

| Controllo GET anonimo | Esito osservato | Significato e limite |
|---|---|---|
| `https://camalanca.org/` | HTTP 200, HTML, stesso URL finale | Home pubblica con indicazione di sito in costruzione e discovery REST; non revisione editoriale completa |
| `/wp-json/` | HTTP 200, JSON | `url` e `home`: `https://camalanca.org`; namespace `wp/v2`, route pages/media presenti; Application Passwords annunciate |
| `/wp-json/wp/v2/pages?per_page=1&_fields=id,type,status,slug` | HTTP 200, un elemento; X-WP-Total: 2 | Lettura pubblica pages verificata; totale visibile anonimamente, non inventario di bozze/private; nessun contenuto letto |
| `/wp-json/wp/v2/media?per_page=1&_fields=id,mime_type` | HTTP 200, un elemento; X-WP-Total: 4 | Lettura metadati pubblici media verificata; nessun file media scaricato; upload non testato |
| `/wp-json/wp/v2/users/me?context=edit` | HTTP 401, `rest_not_logged_in` | Richiesta anonima non autenticata; nessun elenco utenti richiesto; non verifica header Authorization o capability di un account reale |

Endpoint base REST accessibile: non è stato necessario ripetere il routing alternativo `?rest_route=`. Gli errori del web reader registrati in precedenza non erano status HTTP origin e non dimostravano un guasto REST; restano documentati nello [snapshot precedente](reference/editorial-publishing/docs/assessment.md).

Application Passwords: discovery presente, ma nessuna credenziale utilizzata e nessun permesso di creazione/modifica/pubblicazione dimostrato. Secondo il [manuale WordPress](https://developer.wordpress.org/advanced-administration/security/application-passwords/) l'autenticazione programmatica richiede HTTPS e può essere filtrata per sito/utente; la prova autenticata e la matrice capability restano da eseguire con identità minima autorizzata. Non generare o condividere password in chat.

## Filesystem remoto — evidenze pubbliche, accesso completo non disponibile

La home referenzia asset da `cadimalanca-comingsoon` e `twentytwentyfour`. Il [CSS pubblico del child](https://camalanca.org/wp-content/themes/cadimalanca-comingsoon/style.css), effettivamente collegato dalla home, risponde HTTP 200 e dichiara:

- Theme Name: `Ca di Malanca ComingSoon`;
- Template: `twentytwentyfour`;
- Version: `1.0`.

Questo suggerisce che il rendering pubblico utilizzi quel child e parent; **non è una lettura delle opzioni `stylesheet`/`template` nel DB**. Cache, caricamenti manuali o altri componenti possono influire. Confermare in wp-admin prima di stabilire il tema attivo o un futuro perimetro di deployment. Nessun PHP remoto richiesto, nessun accesso al File Manager e nessun inventario remoto completo.

Metadati HTML pubblici dichiarano AIOSEO 4.9.6.2, Site Kit 1.177.0 e Give 4.3.0; asset plugin da `google-site-kit` e `give`. Non è un elenco completo dei plugin installati/attivi né attestazione delle versioni effettive. Nessuna versione WordPress o PHP live verificata; il server espone nginx ma non X-Powered-By nella risposta osservata. Nessun controllo di vulnerabilità o aggiornamento eseguito.

## Filesystem locale e strumenti — distinti dal live

| Ambito | Risultato osservato |
|---|---|
| Checkout principale | `D:\xampp\htdocs\ca-di-malanca-site`, branch main a `98d5ff6`, file documentali non tracciati preservati |
| Worktree documentale PR | `.tmp-t00-integration`, branch feature/editorial-publishing a `d620a6c` prima delle sole modifiche documentali T01 |
| Installazione WordPress locale | `D:\xampp\htdocs\ca-di-malanca`; file core `wp-includes/version.php` presente, `$wp_version` dichiara 6.8.2; non prova installazione DB funzionante |
| Python | 3.13.17, eseguibile; requisito proposto 3.11+ soddisfatto per il solo interprete, dipendenze/packaging CLI non verificati |
| PHP CLI | 8.2.12, eseguibile; versione PHP live sconosciuta |
| WP-CLI | 2.12.0, `wp --info` riuscito senza bootstrap del sito |
| Lettura PHP core | `is_readable()` su version.php restituisce false nel contesto di esecuzione corrente; causa non diagnosticata, nessuna modifica ACL |
| Processi locali | Nessun processo mysqld/mariadbd/httpd rilevato al controllo; nessun servizio avviato |
| TCP locale 3306 | Tentativo verso 127.0.0.1 non riuscito entro timeout 0,5 s (connect_ex 10035); non dimostra lo stato del DB configurato o di altre porte |

Cartelle temi locali presenti: ca-di-malanca-child, twentytwentyfive, twentytwentyfour, twentytwentythree, twentytwentytwo. Cartella plugin locale presente: akismet. Sono nomi sul disco, non componenti attivi nel DB. Nessun `wp-config.php` o `.env` letto e nessuna connessione SQL effettuata.

I tre file locali functions.php/index.php/style.css di ca-di-malanca-child coincidono byte per byte con quelli del checkout principale. Questo tema Git dichiara parent twentytwentythree e versione 1.0.0; non corrisponde al nome/parent del CSS servito oggi dalla home live. Nessuna sincronizzazione tra installazioni o correzione tema eseguita.

La baseline del 17–18 ottobre (ZIP fornito dall'utente, tre file uguali a `98d5ff6`) rimane valida per quella copia storica. Le evidenze pubbliche odierne non permettono di datarne la divergenza o ricostruire cambiamenti intermedi; non annullano il confronto storico. Prima di scegliere il tema di staging/deployment, chiarire quale codice sia autorevole e ottenere una baseline attuale autorizzata.

## Database

**Locale e live non interrogati.** Versione DB/schema, tema/plugin attivi, template salvati, ruoli/capability, bozze/private e impostazioni site editor restano non verificati. Non dedurre lo stato DB dai file o dai totali pubblici REST. Il prossimo controllo minimo è leggere le informazioni non riservate in wp-admin con l'operatore, senza esportazioni né modifiche.

## GitHub e CI/CD

- API repository: pubblico, default main; risposta del principal collegato riporta admin/push. Questo non garantisce accesso amministrativo dell'integrazione a ogni endpoint.
- PR #1 aperta, non unita, head `d620a6c` al controllo. Nessun file `.github`/workflow nel commit della PR; nessuna pipeline eseguibile introdotta da T00.
- GET repository rulesets: lista vuota; **non prova assenza di protezioni classiche di branch o protezioni di environment**.
- GET protezione main: HTTP 403, `Resource not accessible by integration`; configurazione non leggibile tramite il connettore.
- GET collezione environments e collezione actions/workflows: URL rifiutati dal connettore prima della lettura GitHub; non sono evidenza di assenza di ambienti/workflow. Non tentato aggiramento dei limiti del connettore.
- Il [manuale GitHub](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments) documenta environment e deployment protection per repository pubblici sui piani correnti; piano/account e configurazioni effettive devono essere confermati dall'operatore. Nessun segreto letto o configurato.

## Hosting e staging

La [guida Register.it](https://www.register.it/help/wordpress-gestito-creare-un-ambiente-di-test/) descrive staging con DB dedicato e numero di ambienti dipendente dal piano. Le [caratteristiche dei piani gestiti](https://www.register.it/hosting/hosting-wordpress-gestito/caratteristiche-hosting-wordpress-gestito/) dichiarano rimozione dell'accesso FTP dal pannello e di SSH/phpMyAdmin per quei prodotti. Queste fonti non identificano il contratto effettivamente acquistato per camalanca.org; non trasferire tali caratteristiche automaticamente al sito.

Gli screenshot del 17 ottobre (File Manager, /www, SSH/SFTP disabilitato, nessuna voce backup osservata) restano evidenze storiche, non stato odierno. Staging attuale, URL, protezione, isolamento media/DB, parità, preview mobile e trasporto deployment non verificati. `staging.camalanca.org` resta proposta, non ambiente accertato; nessun URL staging inventato o sondato. Non usare la funzione provider di sostituzione del live con il test.

## Controlli operatore ancora necessari — in ordine

| Priorità | Dove / azione di sola lettura | Evidenza minima da riportare, senza dati riservati |
|---|---|---|
| 1 | wp-admin > Aspetto e Strumenti > Salute del sito > Informazioni | Nome/cartella del tema attivo e parent; versioni WP/PHP; elenco plugin attivi, editor e template DB. Chiarire la differenza ComingSoon/Twenty Twenty-Four contro tema Git/Twenty Twenty-Three |
| 2 | Pannello Register.it del dominio | Nome esatto prodotto/piano; presenza di staging esistente e opzione disponibile; metodo consentito per deployment tema e backup/rollback. Non creare, clonare o sostituire ambienti |
| 3 | Eventuale staging già esistente | URL confermato, HTTPS e preview mobile autenticata; separazione DB/media/account, protezione REST, noindex e blocco email/webhook/analytics. Annotare ciò che richiede prove successive autorizzate |
| 4 | Profilo account WordPress e configurazione accessi | Presenza Application Passwords e ruolo/capability dell'account destinato alla CLI; non generarne una ora. Prova GET autenticata solo dopo predisposizione autorizzata dei segreti fuori chat/Git; nessun upload o creazione bozza in T01 |
| 5 | GitHub Settings > Environments e Rules/Branches, sola consultazione | Piano corrente, environment esistenti, reviewer, branch ammessi, bypass/admin e prevenzione auto-approvazione; account distinto per revisione se disponibile. Nessun cambio impostazioni |
| 6 | Installazione DEV, quando serva | Confermare URL e DB locale loopback senza condividere configurazioni; diagnosticare is_readable prima di WP-CLI sul sito. Non avviare servizi, importare DB o cambiare ACL durante questo assessment |
| 7 | Decisione operativa successiva | Identificare destinazione persistente protetta per audit/mapping e responsabilità di backup/recupero; scelta/implementazione in T02a, non nello storage pubblico Git |

Nessun segreto in chat o screenshot; non fornire dump integrali di Salute del sito, risposte REST o pannelli con identificativi personali. Bastano i campi non riservati della tabella. Non occorre ripetere i GET pubblici già riusciti per sbloccare T01.

## Uscita e prossimo passo

T01 **non completo**: URL pubblico e REST anonimo verificati, strumenti/file locali inventariati e divergenza tema identificata; identità/capability autenticate, stato live autorevole, prodotto/staging e protezioni effettive ancora da confermare. Nessun target sicuro per scritture CLI approvato. T01a richiede chiusura prerequisiti e autorizzazione esplicita al provisioning; poi T01b e T02a dopo governance T02. T03 resta vincolato ai gate della roadmap. Nessun provisioning, promozione o pubblicazione autorizzata da questo rapporto.
