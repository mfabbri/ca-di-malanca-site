# Contratto di regressione offline del child TT3

Questo incremento mantiene `ca-di-malanca-child` su `twentytwentythree`. La copia del parent revisionata è **1.6**: è una versione di riferimento verificata su disco, non un'indicazione di aggiornamento upstream. La [roadmap](roadmap.md) resta l'unico piano. I test proteggono la struttura del candidato; non certificano la resa visuale né lo stato remoto.

Il contratto eseguibile locale è `tests/fixtures/theme-tt3-contract.json`, verificato da `tests/theme-regression.php`. Il runner include anche i test comportamentali di `tests/theme-editorial.php`. Questo commit documentale non pubblica test o codice del candidato: i comandi sotto richiedono quei file nel checkout locale, non sono riproducibili dal solo commit della documentazione.

## Invarianti del candidato

- Identità del child invariata e `Template: twentytwentythree`. Artifact limitato ai 17 file consentiti: nessun guard locale, credenziale, dump, upload o contenuto demo entra nel tema.
- Sei template univoci, selezionabili soltanto per pagine, e sei pattern di contenuto associati ai rispettivi slug. Ciascun template ha wrapper `.cdm-inner` e layout specifico, header/footer condivisi nel namespace del child, un landmark `main`, un solo titolo dinamico H1 e un solo `post-content` nativo.
- `theme.json` registra soltanto i custom template: niente impostazioni o stili globali aggiunti da questo incremento.
- `index.php` resta uguale alla baseline storica dopo normalizzazione LF; il prefisso originale di `functions.php`, che carica gli stili parent/child, resta preservato. I riferimenti sono hash di codice pubblico della baseline, non snapshot editoriali o DB.
- Nessun override child di `front-page`, `home`, `index.html`, `page`, `blank` o altri template generali: l'allowlist ammette soltanto i sei HTML editoriali e i PHP previsti. Un file nuovo richiede revisione esplicita del contratto, anche se non è un override della home.
- Con ogni template editoriale simulato sulla front page, nessun CSS editoriale, classe body editoriale o modifica del blocco contenuto viene aggiunto. I soli hook del modulo sono quelli censiti: nessun ulteriore filtro di risoluzione della home/contenuto/template. I precedenti test proteggono inoltre query della home e link personalizzati estranei.

| Template | Layout | Slug dimostrativo proposto |
|---|---|---|
| cdm-istituzionale | istituzionale | cdm-associazione |
| cdm-storico | storico | cdm-purocielo |
| cdm-eventi | eventi | cdm-agenda |
| cdm-archivio | archivio | cdm-archivio |
| cdm-visita | visita | cdm-visita |
| cdm-persona | persona | cdm-persone |

## Dipendenza blank

`blank` resta **ereditato dal parent**, senza aggiungerne una copia nel child. Il test richiede TT3 1.6 e verifica nel suo file un unico blocco `core/post-content` con layout `constrained`, senza wrapper, titolo, header, footer o altri blocchi. Non vengono eseguiti codice o bootstrap del parent.

Se il parent cambia versione o il suo `blank` cambia struttura, il test fallisce e richiede un confronto: non aggiornare automaticamente fixture/versione attesa soltanto per ottenere un PASS. Le personalizzazioni salvate nel Site Editor possono precedere i file; questo test offline non le legge e non le azzera. Un'eventuale copia di `blank` nel child o migrazione a TT4 richiede un incremento separato.

## Esecuzione

Dalla root del checkout, passando esplicitamente il parser e la copia parent dell'installazione locale documentata:

```powershell
& D:\xampp\php\php.exe tests/theme-regression.php D:\xampp\htdocs\ca-di-malanca\wp-includes\class-wp-block-parser.php D:\xampp\htdocs\ca-di-malanca\wp-content\themes\twentytwentythree
& D:\xampp\php\php.exe -l tests/theme-regression.php
git diff --check
```

Gli argomenti sono obbligatori: non vengono saltati silenziosamente i controlli del parent/parser. Per un'altra macchina passare i rispettivi percorsi verificati. Il checkout non viene trattato come installazione WordPress; non si usa `wp --path`.

Il runner legge solo file del candidato, il parser core isolato e i due file del parent necessari (`style.css`, `templates/blank.html`). Non carica `wp-load.php`, configurazioni, credenziali o database, non richiede Apache/MySQL e non invia richieste HTTP. I 18 casi negativi mutano soltanto copie in memoria: cambio TT4, override home/blank, perdita o duplicazione dei template, cambi a index/enqueue, impostazioni globali, perdita del contenuto/H1, aggiornamento parent non revisionato e alterazioni del blank. Ogni caso deve essere respinto dall'invariante pertinente.

## Esito e limiti

Suite comportamentale, parser e contratto TT3 superati sul candidato corrente, inclusi i 18 casi negativi. Questo incremento modifica soltanto test/contratto e documentazione; i 17 file del tema e le sei bozze locali restano quelli già preparati.

Il successivo [confronto aggiornato sullo staging](serializzazione-gutenberg.md#preparazione-autorizzata-in-sola-lettura--esito) ha rilevato sorgenti differenti dalla baseline storica usata dal contratto. Il PASS resta valido per questo candidato e questa baseline; non autorizza la sostituzione del tema remoto. Un futuro candidato riconciliato richiede revisione esplicita di hash/allowlist e delle personalizzazioni da preservare, con nuovi test di coesistenza della registrazione pattern. Mantenere TT3, isolamento home e dipendenza blank; non aggiornare le fixture soltanto per far passare il codice. Nessun contratto nuovo è stato implementato in questo consolidamento documentale.

Le demo locali sono anteprime di bozze: l'operatore può aprirle dopo login amministrativo. Il menu conserva il fallback alla home finché le destinazioni non sono pubblicate. I link concreti e le identità DB restano nel mapping privato e nella consegna della chat.

La [successiva verifica del serializer JavaScript core](serializzazione-gutenberg.md) è stata eseguita offline separatamente ed è PASS. Restano distinti esperienza dell'editor visuale e sua configurazione sul target, contenuti/diritti, Agenda/galleria con dati reali, parità con il target di rilascio e revisione visuale umana. T06 resta parziale. Nessun test autorizza commit, deploy o pubblicazione. Per annullare questo incremento rivedere e rimuovere soltanto le sue aggiunte a test/documentazione, preservando il lavoro precedente; nessun rollback WordPress è necessario.
