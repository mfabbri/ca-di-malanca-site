# WordPress: inventario in sola lettura

## Obiettivo

Raccogliere solo le informazioni necessarie per capire lo stato del sito, senza modificare WordPress e senza esportare dati sensibili.

## Fonti da tenere distinte

- **Database live:** contenuti, opzioni attive, template salvati e tipi di contenuto registrati nei dati.
- **Filesystem remoto:** codice effettivamente installato sul server.
- **Filesystem locale:** checkout disponibile in questo repository.

Non dedurre che due fonti coincidano. Riporta le differenze in modo esplicito.

## Database

- Usa PHPMyAdmin con il database corretto selezionato.
- Esegui esclusivamente query `SELECT` mirate.
- Per inventari, preferisci conteggi e campi identificativi come tipo, stato, slug e titolo.
- Non selezionare `post_content`, `postmeta`, utenti, sessioni, token o opzioni non necessarie.
- Per plugin e tema attivi, leggi solo `active_plugins`, `template` e `stylesheet` da `wp_options`.
- Non usare Importa, Esporta, modifica righe o comandi DDL/DML.

## Filesystem remoto

- Usa il file manager o un accesso SFTP in sola lettura.
- Per il primo confronto, raccogli solo i nomi delle cartelle in `wp-content/plugins` e `wp-content/themes`.
- Non scaricare `wp-config.php`, dump, backup, upload o contenuti non necessari.
- Distingui cartelle installate da plugin/tema attivi nel database.

### Baseline del child theme

1. Scarica dal File Manager HTTPS solo `wp-content/themes/ca-di-malanca-child` e colloca la copia in `.tmp-wordpress-live-baseline/remote/ca-di-malanca-child/`.
2. Non estrarre sopra il tema locale e non includere `wp-config.php`, upload o dump.
3. Esegui dalla root del repository:

   ```powershell
   .\.codex\playbooks\confronta-child-theme.ps1
   ```

   Lo script confronta percorsi relativi e hash SHA-256; stampa solo i nomi dei file e lo stato (`Uguale`, `Contenuto diverso`, `Solo locale`, `Solo remoto`). Non modifica le due cartelle.
4. Se il download usa una struttura di cartelle diversa, passa i percorsi esplicitamente con `-Locale` e `-Remoto`.
5. Considera la baseline definita solo quando ogni differenza è stata esaminata e il commit locale scelto corrisponde ai file remoti.

## Risultato

Riporta tre sezioni: database, filesystem remoto, filesystem locale. Evidenzia discrepanze e indica il prossimo controllo minimo. Non correggere le discrepanze durante l'inventario.

## REST e assessment

Per T01 leggere `docs/assessment.md` prima di nuovi tentativi: gli errori del web reader storici non sono status HTTP del server. Verificare separatamente REST pubblico e capacità autenticate, senza leggere contenuti riservati. Preferire campi minimi e conteggi; redigere risultati aggregati. Non dedurre tema attivo dal tema nel checkout. Per CLI futura consultare `cli-editoriale.md`; staging e CI/CD richiedono il playbook dedicato e non si provisionano durante un inventario.
