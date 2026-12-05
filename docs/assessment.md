# T01 — assessment tecnico in sola lettura

Data dei riscontri: 05/12/2026. **Stato: parziale, prerequisiti operatore/provider ancora aperti.** Questa revisione consolida le verifiche iniziali e le successive conferme operatore dopo il merge della PR #1 (`e7088de`). Commit e push autorizzati soltanto per la nuova PR documentale; nessuna approvazione governance T02 o autorizzazione operativa implicita.

## Perimetro e pubblicabilità

Fonti distinte: GET HTTPS anonimi, codice nel checkout, schermate fornite dall’operatore e API/UI GitHub. Gli screenshot non sono versionati. Le informazioni da UI sono conferme operatore, non accesso diretto dell’agente a wp-admin o al DB. Le osservazioni sono puntuali e possono riflettere cache/proxy; nessuna disponibilità continua attestata.

Questa sintesi pubblica esclude dati utenti e profili, credenziali, payload, segnalazioni e corrispondenza riservate, log/estratti, nomi DB/prefissi, percorsi assoluti server, identificativi infrastruttura e configurazioni operative dettagliate. Versioni runtime non pubbliche e inventari completi sono conservati nelle evidenze riservate dell’operatore, fuori dal checkout; non sono allegati o collegati dalla PR. Nessun file privato è stato aggiunto a Git.

Nessuna modifica a tema, DB, servizi, WordPress, staging o impostazioni GitHub. Nessun login dell’agente, generazione credenziali, richiesta di scrittura REST, clonazione, ripristino o deployment. Questa integrazione non ripete le verifiche sul sito e non attesta integrità o idoneità dei target per scritture future.

## Riscontri consolidati

| Ambito | Evidenza acquisita | Limite / controllo residuo |
|---|---|---|
| URL e REST pubblico | Home `https://camalanca.org/`, indice REST, letture minime pages/media: HTTP 200; identità anonima: HTTP 401 `rest_not_logged_in` | Non verifica autenticazione o capability di un’identità CLI |
| Tema attivo | Operatore conferma Ca di Malanca ComingSoon 1.0, parent Twenty Twenty-Four; coerente con nome/parent del CSS pubblico | Baseline dei file attuali e riconciliazione con Git non eseguite |
| Checkout Git | ca-di-malanca-child dichiara parent twentytwentythree, versione 1.0.0 | È un tema diverso da quello live; nessuna sincronizzazione autorizzata |
| Runtime e plugin | Versioni WordPress/PHP live e inventario di 10 plugin attivi e 3 must-use confermati da schermate operatore | Dettagli non pubblici omessi; stato nel filesystem e parità staging non accertati |
| Editor | Editor del sito a blocchi disponibile; accesso a Template e Pattern visibile | Non prova capability REST dell’identità futura |
| Template | 11 schede visibili, attribuite nella UI al tema | Origine child/parent o personalizzazioni DB, assegnazioni e precedenze non determinate |
| Homepage | Impostata sugli ultimi articoli, nessuna pagina assegnata nei campi home/articoli | Non determina da sola il rendering effettivo o la differenza preview/live |
| Staging WordPress | Un ambiente risulta registrato nel plugin; GET anonimo iniziale mostra login; successiva schermata operatore riporta 502 Bad Gateway | Disponibilità, isolamento e preview mobile autenticata non validati |
| REST staging | Routing ordinario dell’indice: 404; indice alternativo: 200 JSON; lettura metadati pages: 503 JSON `wp_die` | Errore non classificato come diniego di autorizzazione; nessuna lettura autenticata o scrittura provata |
| Password applicazioni | Funzione annunciata nell’indice REST e sezione disponibile nella UI operatore | Nessuna password generata; inoltro Authorization, identità minima e capability da verificare |
| Hosting | Pannello identifica la categoria Web Hosting e mostra File Manager; trasporto SFTP/SSH indicato disabilitato | Nome commerciale piano, managed/unmanaged, staging nativo e metodo deployment non confermati |
| Diagnostica | Sezione log e registri visibili nel File Manager; un registro segnalato vuoto; menu mostrato senza anteprima di sola lettura | Nessun contenuto letto/scaricato; registro vuoto non esclude altri errori; diagnosi 502/503 al provider |
| DEV | Installazione WordPress e checkout Git distinti; interpreti e WP-CLI eseguibili nella verifica iniziale | Bootstrap/DB locale non validati; anomalia is_readable osservata, nessuna modifica ACL o servizi |

Le letture pubbliche REST hanno usato campi minimi e paginazione limitata. Nessun contenuto, ID di pagina/media, account o risposta integrale viene pubblicato. Gli errori iniziali del web reader non erano status origin: i successivi GET diretti hanno verificato REST pubblico, senza necessità di ripetere il routing alternativo sul live. La presenza di un plugin staging non dimostra l’isolamento dell’ambiente registrato.

## GitHub e futura CI/CD

- PR #1 unita a main con merge `e7088de`; repository pubblico. Al controllo il commit non contiene workflow `.github`.
- API pubblica branches/main: `protected: false`, `protection.enabled: false`; la precedente lista repository rulesets era vuota. Nessuna regola creata o modificata.
- Screenshot Settings > Branches: nessuna regola classica elencata. Il suggerimento di aggiungere un ruleset non prova l’esistenza di regole.
- Screenshot Settings > Environments: nessun environment configurato. Questo non dice se esistano secret a livello repository o sistemi esterni; non sono stati ispezionati.
- Il connettore non consente alcuni dettagli amministrativi: 403 per la protezione main e rifiuto delle collezioni environments/workflows. Questi limiti non erano prova di assenza; le conclusioni sopra usano fonti alternative lecite, distinte e dichiarate.
- Disponibilità concreta di reviewer, restrizioni e bypass sul piano corrente non testata creando ambienti. La configurazione e verifica dei gate appartiene a T02/T02a con autorizzazione; nessuna pipeline eseguibile o credenziale introdotta da questa PR.

## Confini delle evidenze storiche

Le verifiche del 17–18 ottobre e gli originali documentali restano preservati nella [roadmap storica](wordpress-git/roadmap.md) e negli archivi esistenti. Il confronto dello ZIP fornito dall’utente attestava i tre file del child theme alla revisione `98d5ff6`; non prova che quel tema sia attivo oggi. La divergenza attuale non permette di datarne la modifica né annulla il confronto storico. Non ripetere download o confronto soltanto per ricostruire risultati già registrati.

## Verifiche operatore/provider ancora necessarie

| Priorità | Evidenza richiesta, senza modifiche durante T01 |
|---|---|
| 1 | Conferma provider del piano effettivo, managed/unmanaged, staging nativo, accesso diagnostico e metodo di deployment supportato; chiarimento degli errori 502/503 |
| 2 | Validazione dell’idoneità del target prima di accessi operativi: isolamento DB/media/account, protezione browser/REST, noindex, assenza di effetti esterni e preview mobile autenticata |
| 3 | Baseline attuale del tema live, origine file/DB dei template e strategia di parità con staging; nessuna copia o sincronizzazione automatica |
| 4 | Identità minima e matrice capability per ambiente; GET autenticati soltanto con credenziali già predisposte e gestione segreti autorizzata, senza crearne per proseguire questo assessment |
| 5 | Piano GitHub e disegno verificabile di reviewer/restrizioni/bypass; implementazione futura in T02a, separata dall’assessment |
| 6 | Se necessario al prossimo incremento, diagnosi locale della lettura PHP e validazione del target DEV; nessun avvio servizio, importazione DB o modifica ACL in T01 |

Dati contrattuali, evidenze riservate e risposte provider devono passare da canali privati; pubblicare solo esiti redatti. Non ripetere richieste già documentate senza nuove evidenze. Nessun nuovo controllo live è richiesto dalla preparazione di questa PR.

## Contratti di riferimento

Per i requisiti interni leggere [environments](environments.md), [deployment](deployment.md) e la sola sezione pertinente della [roadmap](roadmap.md). Le fonti esterne già consultate descrivono funzionalità generali, non il contratto acquistato:

- [Register.it: accesso al pannello WordPress](https://www.register.it/help/come-accedere-al-pannello-di-wordpress-gestito/).
- [Register.it: ambiente di test](https://www.register.it/help/wordpress-gestito-creare-un-ambiente-di-test/).
- [Register.it: caratteristiche hosting gestito](https://www.register.it/hosting/hosting-wordpress-gestito/caratteristiche-hosting-wordpress-gestito/).
- [WordPress: Password applicazioni](https://developer.wordpress.org/advanced-administration/security/application-passwords/).
- [GitHub: Environments e protezioni](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments).

## Uscita e prossimo passo

**T01 non completo.** Acquisiti i riscontri pubblici, le conferme operatore sintetizzabili e lo stato GitHub; restano i prerequisiti della tabella. Non è approvato alcun target per scritture CLI. T01a richiede chiusura prerequisiti e autorizzazione al provisioning; T01b e T02a restano subordinati ai rispettivi gate e alla governance T02. T03 resta vincolato alla roadmap. Nessun merge, provisioning, promozione o pubblicazione è autorizzato da questo rapporto.
