# WordPress — prova child staging da sorgenti originali

Metodo ricavato dalla riconciliazione e dalla prova D38–D42. Stato in [incremento corrente](../../docs/current-next-increment.md), piano soltanto nella [roadmap](../../docs/roadmap.md), consensi nel [decision log](../../docs/decision-log.md). Non è una pipeline di deployment o una nuova autorizzazione. Per i contratti leggere [environments](../../docs/environments.md) e [deployment](../../docs/deployment.md); gli esiti e i limiti della prova sono nella [relazione template](../../docs/template-editoriali.md#prova-staging-via-ftp-autorizzata).

## Riprendere dalle evidenze giuste

Prima di chiedere un nuovo download leggere il registro privato: separare baseline storica, pacchetto grafico, candidato adattato, export REST logico, sorgenti originali e manifest della prova completata. Gli ZIP del File Manager possono avere nomi generici: verificarne l’indice senza estrarre, poi confrontare hash/provenienza; il nome del pacchetto o la data non ne attestano il ruolo. Cercare nelle sole ubicazioni note del progetto o indicate dall’operatore, senza inventariare archivi estranei.

Il vecchio ZIP del child non rappresenta automaticamente lo staging attuale. L’export REST può conservare PHP/CSS ma materializza template, parti e `theme.json` uniti agli stili utente: non usarlo come ripristino integrale o come sorgente della configurazione. Se manca solo l’originale di quei file, chiedere quella copia, senza rifare assessment, login o download già acquisiti.

Nel File Manager distinguere radice account, root pubblica e ramo staging; cartelle generiche come `logs` non identificano l’installazione. Una schermata della radice non prova che lo staging sia stato eliminato. Usare percorso confermato dall’operatore e confronti con le fonti salvate, senza dedurlo dall’URL. Una visita manuale dell’operatore non autorizza il browser dell’agente.

## Baseline e candidato separato

1. Conservare il download originale fuori checkout/webroot. Verificare CRC, limiti di dimensione, nomi duplicati, radice attesa, assenza di traversal e link; inventariare tutti i file. Estrarre soltanto nello spazio privato.
2. Confrontare i sorgenti con l’acquisizione precedente per hash e, separatamente, con terminatori normalizzati. Un header parent fornito dall’operatore può verificare nome/versione e identità con il file locale testato; non certifica l’intero parent o la freschezza continua del server.
3. Costruire il candidato separatamente, preservando byte dei file non coinvolti e impostazioni/CSS/font/supporti/menu del target. Unire soltanto i nuovi `customTemplates` nel `theme.json` sorgente, senza impostazioni globali aggiunte per deduzione. Non cambiare parent, home/blank o personalizzazioni DB.
4. Riesaminare il caricatore storico dei pattern: un `include` generico può emettere header/footer a markup durante `init`. Circoscrivere il caricamento manuale ai pattern PHP storici e lasciare al core quelli con metadata, verificando nomi distinti e assenza di output fuori rendering. Non importare contenuti o fotografie senza revisione.
5. Richiedere baseline esplicita ai test del candidato riconciliato: preservare le impostazioni originali, senza allentare il vecchio contratto. Verificare coesistenza dei hook, isolamento home, parser/serializer, negativi e lint. Distinguere runtime con stub, core in DOM emulato e collaudo WordPress visuale sul target.

Manifest revisionabile con hash di sorgenti/candidato/ZIP, diff e piano per file; mantenere i manifest precedenti. Il checkout, l’installazione locale e il candidato remoto possono contenere versioni diverse: non sincronizzarli implicitamente. Test e rapporti privati non entrano nello ZIP del solo child.

## Trasporto e autorizzazione

Decisione successiva D90: FTP è il canale di propagazione concordato per
staging e produzione. La prova D41/D42 descrive l’esecuzione staging già
completata e non rende FTP un’eccezione limitata allo staging. Questa scelta
di protocollo non autorizza una nuova scrittura; restano i gate del singolo
rilascio.

FTP non cifrato è il protocollo di propagazione concordato per staging e produzione (D90); la verifica TLS non è un prerequisito per riaffermare questa decisione. D41/D42 documenta che sull’endpoint allora provato la negoziazione TLS era stata rifiutata. Non disabilitare la validazione certificato per mascherare o reinterpretare un esito. Per ogni trasferimento applicare comunque i gate di target, backup, rollback e consenso.

La prova D41 fu una sola esecuzione su child staging; D90 stabilisce che FTP non cifrato è la modalità generale per la propagazione file sia in staging sia in produzione, quindi il protocollo non è limitato a quel candidato. Per ogni rilascio, registrare target e perimetro prima dell’autenticazione; la scelta di protocollo non sostituisce consenso specifico, backup e ripristino. Credenziali soltanto in memoria dalla fonte privata indicata, mai eseguita come codice o stampata; nessun nuovo account/plugin o cambio ACL come effetto collaterale.

## Preflight e caricamento per file

- Verificare target e identità REST staging con le sole GET necessarie; snapshot cifrati di Home, impostazioni, stili, personalizzazioni, navigazione e metadati pertinenti. Usare gli stessi campi prima/dopo e dichiarare limiti/paginazione; niente reset Site Editor.
- Confinare il client file al ramo staging confermato. Controllare directory/tipi e rifiutare link o inventari inattesi; queste verifiche logiche non certificano isolamento SQL o fisico. Confrontare tutti i sorgenti con il manifest e rileggere il backup prima di scrivere. Fermarsi su drift/collisioni.
- Provare il trasporto con mock. Se servono nomi temporanei e rinomina, verificarne prima il comportamento su marker propri senza dati sensibili. Verificare proprietà/hash prima di eliminare quei marker; non ripiegare automaticamente su sostituzioni non atomiche.
- Persistere intent con percorso e hash precedente/atteso, caricare a nome temporaneo, rileggere/hashare, rinominare e rileggere/hashare il risultato; registrare esito e inventario finale. Su timeout ambiguo riconciliare target e temporaneo prima di ripetere. Non usare `git ftp init`, una sincronizzazione della root o estrazione indiscriminata dello ZIP sul server.

Per la struttura riconciliata della prova, l’ordine è vincolato:

1. Aggiungere modulo editoriale, asset e template nuovi, dopo verifica di assenza collisioni.
2. Sostituire `functions.php`: il modulo richiesto deve già esistere e il caricatore storico va ristretto prima dei nuovi pattern.
3. Aggiungere soltanto i due pattern markup condivisi nella cartella esistente, conservando il pattern storico.
4. Applicare configurazione unita e stylesheet versionato. Preservare i file fuori dal diff approvato.

L’ordine del recupero non è un semplice elenco inverso: prima di ripristinare il vecchio caricatore rimuovere soltanto i nuovi pattern markup di proprietà del rilascio, poi ripristinare configurazione/stile e `functions.php`; rimuovere il modulo richiesto soltanto dopo aver ripristinato il vecchio `functions.php`. Controllare modifiche successive e consenso al recupero; nessuna cancellazione generica o restore dell’intero DB.

## Verifica e consegna

Rileggere tutti gli hash del candidato installato, inclusi i file preservati; verificare assenza di temporanei. Confrontare snapshot REST coerenti, origine dei nuovi template e accesso anonimo circoscritto alla front page. Non dichiarare “DB immutato” solo perché il client non invia scritture: CMS e metadati possono aggiornarsi internamente.

La preservazione REST non sostituisce revisione visuale desktop/mobile, interazione editor, media reali o diritti. Un’approvazione Home precedente al trasferimento non certifica la nuova situazione. Demo in bozza, scritture editoriali e pubblicazione sono perimetri distinti; una prova tema riuscita non completa T03/T05/T06/T07.

Indicizzare esito, backup, audit e limiti della prova completata; riprendere da quella voce senza ripetere upload o predisposizione credenziali. Il riepilogo pubblico contiene metodo e progressi; percorsi, identità, raw, hash operativi, sorgenti e rapporti restano privati. Per cache e ripresa degli snapshot seguire [REST in lettura](wordpress-rest-sola-lettura.md#contenitori-grandi-cache-e-ripresa-dellaudit).
