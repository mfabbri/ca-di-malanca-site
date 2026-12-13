# Area di lavoro editoriale

Il checkout Git e l'installazione WordPress sono ambienti distinti. Individuare esplicitamente il percorso dell'installazione prima di usare WP-CLI. Una modifica ai file del checkout non aggiorna automaticamente un sito.

## Conservazione e riconciliazione

Quando si trasferisce un checkout, verificare lo stato Git e conservare separatamente modifiche non committate, file ignorati e dati riservati. Confrontare il lavoro conservato con la nuova base prima di integrarlo. Verificare i collegamenti dei worktree e l'integrità delle copie prima di rimuovere un'origine.

## Verifica delle bozze

La [guida editoriale](editorial-local.md) descrive anteprima, piano e bridge locale. Per verificare il flusso usare dati sintetici e controllare creazione, ripetizione, aggiornamento e gestione dei conflitti. Le prove locali non sostituiscono la revisione visuale o le verifiche e autorizzazioni richieste per gli altri ambienti.

Conservare manifest, mapping, audit, credenziali ed evidenze operative in una sede privata. Non inserirli nel repository pubblico.
