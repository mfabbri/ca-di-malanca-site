> ARCHIVIO STORICO: questo documento conserva le verifiche del 17–18 ottobre 2026 e non governa il lavoro corrente. La sola roadmap autorevole è [docs/roadmap.md](../roadmap.md). Originale invariato in [history](../history/2026-10-17-18/docs/wordpress-git/roadmap.md).

# Roadmap: gestione WordPress con Git

## Obiettivo

Proteggere il codice personalizzato con Git e permettere gli aggiornamenti ordinari di pagine, articoli e immagini dall'interfaccia WordPress. Codice, database, media e credenziali restano distinti.

## Decisioni stabili

- Git versiona il codice e le modifiche deliberate; contenuti e database live si gestiscono separatamente.
- Gli aggiornamenti ordinari dei contenuti si fanno dall'interfaccia WordPress, seguendo `.codex/playbooks/guida-aggiornamento-contenuti-wordpress.md`.
- Le modifiche tecniche seguono il flusso Git locale descritto in `.codex/playbooks/wordpress-modifica-rilascio.md`.
- Nessuna sincronizzazione o pubblicazione remota senza revisione, piano di backup/rollback e autorizzazione esplicita.

## Stato di questo repository — 17/10/2026

- La cartella corretta è `D:\xampp\htdocs\ca-di-malanca-site`; il suo `origin` è `github.com/mfabbri/ca-di-malanca-site`.
- Il dominio corretto del sito è `https://camalanca.org/`. Il precedente riferimento a `camalanca.it` era errato e non va usato per le verifiche del live.
- La revisione osservata durante il trasferimento è `98d5ff6`.
- A quella revisione risultano tracciati `functions.php`, `index.php` e `style.css` del child theme, oltre a `README.md`.
- La cronologia `e2888d1` citata nelle note della cartella precedente non è presente qui. L'utente conferma il 18/10/2026 che l'archivio fornito è stato scaricato dal sito il 17/10/2026 e che il codice live non viene modificato da un anno; l'archivio è la baseline dello stato live.
- `wp-config.php` non risulta tracciato alla revisione corrente né compare nei percorsi registrati nella cronologia esaminata.
- I playbook e questa roadmap sono stati copiati qui e risultano nuovi/non tracciati. Gli originali sono ancora nella cartella precedente.
- Il controllo locale del 17/10/2026 trova i client OpenSSH `ssh` e `sftp`; `git-ftp` non è installato. Lo screenshot del pannello Register.it fornito dall'utente mostra SFTP/SSH disabilitato, File Manager disponibile e percorso del sito `/www`.

## Passi

### 0. Protezione dei dati — CONTROLLI LOCALI COMPLETATI

- [x] Aggiungere `.gitignore` per configurazione locale, variabili d'ambiente, dump, backup, upload, cache, aggiornamenti e copia temporanea della baseline.
- [x] Inventariare i nomi dei file presenti e quelli registrati nella cronologia: non sono emersi file corrispondenti a configurazioni, dump, backup, upload o chiavi private. Il controllo non legge né stampa valori riservati.
- [x] Controllare la cronologia per `wp-config.php`: nessun percorso corrispondente risulta registrato. Nessun contenuto di configurazione è stato letto.
- [x] Ripetere il controllo dei nomi nella cronologia il 17/10/2026: nessun percorso riconducibile a configurazioni locali, dump, backup, upload o chiavi private è emerso.
- [ ] Prima di un eventuale push, esaminare i contenuti dei file effettivamente candidati alla pubblicazione; il controllo dei nomi non sostituisce tale revisione.

### 1. Baseline del child theme — COMPLETATA SULLA COPIA FORNITA

- [x] Registrare la baseline locale dei tre file tracciati del child theme: `functions.php`, `index.php` e `style.css` (hash SHA-256 calcolati il 17/10/2026; valori non copiati nella roadmap).
- [x] Registrare il dominio corretto del sito pubblico: `https://camalanca.org/`.
- [x] Ricevere l'archivio `mftp_zip_2026_10_17_12_26_35.zip`, scaricato dal sito il 17/10/2026 secondo conferma dell'utente; contiene `functions.php`, `index.php` e `style.css` sotto `ca-di-malanca-child/`.
- [x] Confrontare percorsi e hash con i tre file tracciati qui, senza sovrascrivere file locali: tutti e tre i file risultano uguali.
- [x] Annotare il risultato: la copia fornita coincide con la revisione locale `98d5ff6` per i tre file del child theme; confronto ripetuto il 18/10/2026, tutti e tre `Uguale`.

I percorsi pubblici diretti sul dominio corretto hanno restituito HTTP 500 per i due file PHP; la baseline è stata completata usando l'archivio fornito. La provenienza dell'archivio e l'assenza di modifiche al codice live nell'ultimo anno sono confermate dall'utente.

### 2. Flusso Git quotidiano — DOCUMENTATO

- [x] Definire il child theme come perimetro predefinito delle modifiche WordPress.
- [x] Documentare branch locale, revisione mirata, stage esplicito e rollback per singolo file.
- [x] Allineare l'indicazione sui messaggi di commit alla cronologia osservata in questo repository.

### 3. Rilascio controllato — DA FARE

- [x] Verifica locale preliminare: non ci sono modifiche tracciate o file in stage; i soli file non tracciati sono `.codex/`, `.gitignore` e `docs/` e non fanno parte del perimetro del child theme.
- [ ] Prima di un eventuale push, rivedere i contenuti dei file candidati e completare la revisione di protezione dei dati.
- [x] Verificare gli strumenti locali: `ssh` e `sftp` sono presenti; `git-ftp` non è installato.
- [x] Verificare dal pannello hosting lo stato SSH/SFTP: disabilitato secondo lo screenshot Register.it fornito il 17/10/2026; il pannello mostra il File Manager.
- [x] Usare l'archivio del tema già fornito come copia di confronto: contiene i tre file previsti e coincide con il checkout.
- [x] Esaminare il menu `Avanzate` nello screenshot Register.it: non mostra una voce Backup/SuperBackup. Per il piano attuale non fare affidamento su un backup automatico del provider.
- [x] Definire il rollback previsto: conservare fuori dalla root pubblica una copia locale dei soli file del child theme e, se necessario, ricaricare quei file tramite File Manager.
- [x] Preparare una procedura locale passo-passo per confronto della baseline, backup pre-rilascio, controllo della capacità di ricaricare file singoli, perimetro di destinazione e verifica successiva (`.codex/playbooks/wordpress-modifica-rilascio.md`).
- [ ] Subito prima di un eventuale rilascio, acquisire dal File Manager una copia aggiornata del child theme e conservarla fuori da `/www`.
- [ ] Prima del rilascio, verificare nel File Manager l'upload e la sovrascrittura dei singoli file necessari al rollback; non eseguire il ripristino di prova sul sito live.
- [ ] Se si sceglie Git-FTP, installarlo/configurarlo solo dopo aver verificato il supporto hosting e limitare `git-ftp.syncroot` al child theme.
- [x] Confrontare la baseline live fornita con la revisione locale `98d5ff6`: tutti e tre i file tracciati coincidono.
- [x] Rilevare il percorso del sito dal pannello: `/www`.
- [x] Documentare file e destinazione esatti, conservazione della copia pre-rilascio, rollback tramite File Manager e verifica successiva. La procedura non autorizza da sola un rilascio.

## Prossimo passo

La baseline dello ZIP scaricato dal sito il 17/10/2026 è stata confrontata con `98d5ff6`: `functions.php`, `index.php` e `style.css` sono tutti identici. Non ci sono variazioni del codice da riconciliare nello stato attuale. Le future modifiche locali al child theme si gestiranno con revisioni Git mirate e confronto dei soli file interessati; prima di un rilascio serviranno ancora una copia pre-rilascio per il rollback, la conferma che il File Manager consenta di ricaricare i singoli file, un candidato esaminato e autorizzazione specifica. Nessun file è stato caricato sul sito.
