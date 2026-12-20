# Verifica offline della serializzazione Gutenberg

Il test locale `tests/gutenberg-serialization.cjs` carica i bundle JavaScript **già presenti nell'installazione WordPress esplicita**, seguendo le dipendenze di `script-loader-packages.php`. Registra i blocchi core reali con `wp.blockLibrary.registerCoreBlocks()`: non sostituisce le funzioni `save()` con stub o con un serializer inventato. Questo commit documentale non pubblica test o codice del candidato: la riproduzione richiede quei file nel checkout locale.

L'esecuzione usa Node e un DOM emulato da jsdom 29.1.1; non avvia né controlla un browser. Le risorse esterne restano disabilitate; fetch/XHR/WebSocket sono bloccati. Non si carica WordPress via HTTP e non si usano configurazioni, credenziali, database o servizi. Nessun pacchetto è stato scaricato per questa verifica: è stata usata una copia jsdom già installata. `tests/package.json` dichiara la dipendenza di test e i requisiti Node; non installa nulla automaticamente.

## Cosa viene provato

L'esportatore PHP locale `tests/support/export-gutenberg.php` costruisce fixture sintetiche dal codice del candidato con gli stub già usati nei test offline. Nessun raw editoriale del DB viene esportato. I riferimenti ai pattern condivisi dei template sono risolti con parser/resolver/serializer PHP core isolati, come fa il controller REST prima di inviarli a Gutenberg.

Le 15 fixture comprendono sei pattern editoriali, due pattern condivisi di header/footer, sei template con i pattern risolti e il `blank` ereditato da TT3. Per tutte:

- `wp.blocks.parse()` deve riconoscere ogni blocco, senza blocchi invalidi o fallback `core/missing`/`core/freeform`;
- parse → serialize → parse deve preservare nomi, attributi e albero dei blocchi, con serializzazione stabile al secondo passaggio;
- titolo/contenuto dinamici dei template, marker Agenda e marker dei link runtime devono essere preservati;
- sui sei pattern editoriali e sei template viene modificato un paragrafo in memoria con `cloneBlock()`, serializzato e riparsato, poi ripristinato: dodici cicli senza scritture WordPress;
- quattro casi negativi devono fallire: markup paragrafo alterato, classe wrapper gruppo mancante, blocco sconosciuto e perdita del marker Agenda. I warning attesi dei casi negativi non valgono come errori del candidato valido.

La formattazione del raw può essere normalizzata dal serializer; non si richiede identità byte per byte con il testo sorgente. Si richiedono equivalenza semantica e stabilità del risultato canonico. Le fixture positive non devono produrre warning/errori.

## Riproduzione

Occorrono PHP, Node compatibile con jsdom 29.1.1 e un'installazione WordPress disponibile **come file**, senza bisogno di avviarla. Indicare il percorso di una copia jsdom esistente:

```powershell
$domModule = 'C:\percorso\locale\node_modules\jsdom'
node tests/gutenberg-serialization.cjs --wp-root D:\xampp\htdocs\ca-di-malanca --php D:\xampp\php\php.exe --jsdom-module $domModule
```

Non eseguire un'installazione di dipendenze da rete per chiamare questa prova offline. Il parametro opzionale `--report` salva JSON in un file nuovo, senza sovrascritture: usare lo spazio privato quando il rapporto contiene percorsi o informazioni di esecuzione. Il rapporto registra versioni, conteggi, hash delle fixture e dei bundle caricati, non segreti.

Eseguire anche il [contratto TT3](contratto-regressione-tt3.md): protegge il parent revisionato, `blank`, i sei template e l'assenza di override della home. Il controllo JS non sostituisce quel contratto.

## Esito e limiti

### Compatibilità WordPress 7.2 e jsdom 29.1.1

Il test riconosce 13 errori di parsing jsdom dei fogli core con livelli
CSS annidati `wp-ui`. La policy verifica versione, tipo, causa, hash e numero
di occorrenze. Fogli nuovi o modificati e altri errori restano bloccanti.
Le impronte sono in `tests/fixtures/gutenberg-jsdom-css.json`.
Il report indica gli avvisi riconosciuti e segnala che il CSS visuale non è
validato. Nessun foglio del core o del child viene modificato.

Con WordPress 7.2 il test aggiornato supera 15 fixture, 240 blocchi,
12 cicli di modifica e ripristino e 4 casi negativi. Per verificare layout
e supporto CSS occorre una prova visuale separata.

Il controllo della policy si esegue con
`node tests/gutenberg-css-policy.cjs`. Il report della serializzazione
include `css_emulation` con le impronte riconosciute e
`visual_css_validated: false`. Dopo un aggiornamento di WordPress o jsdom,
riesaminare gli errori prima di aggiornare le impronte.

Nella sessione di verifica jsdom 29.1.1 è stato installato in una directory
temporanea, con script npm disabilitati. Per il download è stato necessario
usare le CA di Windows mantenendo attiva la verifica TLS. Il test di
serializzazione successivo ha usato soltanto file locali.

Eseguito con WordPress 6.8.2, Node 22.17.1 e jsdom 29.1.1: **PASS**, 15 fixture, 240 blocchi riconosciuti, 12 cicli modifica/ripristino, 4 casi negativi respinti, 45 bundle locali e zero tentativi HTTP. Nessuna modifica al tema installato o alle bozze. Artefatti dettagliati e candidato revisionabile conservati privatamente.

Questo verifica la serializzazione core in un DOM emulato. Non certifica esperienza dell'editor visuale, CSS/layout, impostazioni/plugin dell'editor sul target, salvataggio REST/KSES, output PHP dei blocchi dinamici o qualità dei contenuti. La causa del canvas vuoto osservato in precedenza non viene diagnosticata da questo PASS.

## Preparazione della prova in staging Register

Il candidato supera ora i controlli offline previsti e può essere proposto per una **prova privata di revisione**, non per pubblicazione. Prima di renderlo visibile occorrono, in un perimetro separatamente autorizzato:

1. Riconvalidare via API il solo target staging protetto e lo stato corrente di tema, parent, home e personalizzazioni; gli snapshot disponibili sono storici.
2. Acquisire backup aggiornato dei file coinvolti e definire il trasporto dei soli file child. L'attuale accesso REST editoriale non è un canale per installare/sostituire il codice PHP del tema. Il canale di trasferimento compatibile col vincolo di nessun browser dell'agente deve essere concordato e verificato; non dedurre che sia disponibile da una precedente lettura REST.
3. Approvare il candidato esatto del solo child TT3 con hash e rollback circoscritto, preservando home, `blank`, parent e personalizzazioni. Non distribuire guard/credenziali/DB locali o sovrascrivere file remoti in conflitto.
4. Predisporre le sei demo sullo staging come bozze separate, con mapping/audit privati e controllo degli slug; verificare i media/logo nell'ambiente, senza trasferire l'intero DB o riusare gli ID locali.
5. Rendere disponibili all'operatore le anteprime autenticate per revisione umana desktop/mobile. Testi/media restano dimostrativi; diritti, contenuti, Agenda/galleria reali e compatibilità sul target rimangono da validare. Nessuna automazione browser dell'agente.

Nella verifica offline sopra descritta non sono stati effettuati accessi o scritture su staging/produzione. La successiva preparazione autorizzata in lettura è descritta sotto. T06 resta parziale e il piano non concede autorizzazioni al trasferimento, alla creazione remota delle demo o alla pubblicazione.

## Preparazione autorizzata in sola lettura — esito

Questa sezione conserva lo snapshot precedente alla copia originale e al trasferimento. Sorgenti e parent sono stati poi forniti dall’operatore; candidato riconciliato e prova staging D41/D42 sono conclusi come indicato nella [relazione corrente](template-editoriali.md#prova-staging-via-ftp-autorizzata). Non riprendere il blocco e il prossimo passo storico sotto riportati come stato attuale; usare la [roadmap](roadmap.md) e l’[incremento corrente](current-next-increment.md).

Su autorizzazione distinta acquisiti confronto aggiornato, snapshot REST ed export logico del tema, cifrati e riletti privatamente. Solo GET sullo staging riconvalidato; nessun browser o accesso alla produzione, nessuna richiesta di modifica al tema o ai contenuti. La front page anonima mostra il modulo di accesso senza esporre la home privata: osservazione circoscritta, non certificazione completa dell'isolamento. Home privata, contenuto della home precedente e CSS della prova corrispondono alle evidenze salvate. Nessuna collisione rilevata nei sei slug e nomi template previsti; non sono state create demo remote.

Il parent TT3 è confermato, ma la sua versione remota resta da verificare. I tre file originali del child differiscono sostanzialmente dalla baseline storica anche normalizzando i terminatori di riga; presente inoltre un pattern aggiuntivo. Font, supporti/editor, registrazioni menu/pattern, CSS brand e fallback PHP correnti devono essere preservati. La vecchia baseline e il contratto relativo non dimostrano compatibilità di una sostituzione sullo staging; il candidato ZIP esistente rimane immutato e non trasferibile direttamente.

L'export core copia file del child ma ricostruisce template/parti effettivi e `theme.json` con dati uniti agli stili utente. È un backup logico, non una copia esatta del filesystem né un dump DB/media. Non usarlo come pacchetto di ripristino integrale o come sorgente del `theme.json` del nuovo candidato. Occorre la copia originale dei file coinvolti, con inventario e hash, prima di ogni sovrascrittura.

La discovery corrente espone lettura temi ed export, senza un canale verificato per sostituire codice PHP. Capability di amministrazione e presenza di plugin di backup non attestano un trasporto utilizzabile; nessun endpoint di scrittura o restore provato. Restano da verificare un trasporto cifrato senza browser circoscritto alla directory fisica dello staging e il ripristino dei singoli file. Nessun probe dell'host condiviso o nuova credenziale predisposta.

Prossimo incremento: acquisire tramite tale canale la baseline sorgente esatta, preparare separatamente il candidato riconciliato preservando personalizzazioni, home e blank, rieseguire regressione/serializzazione e verificare la coesistenza della registrazione pattern storica con i nuovi pattern. Solo dopo un nuovo manifest hash/diff/rollback è proponibile l'approvazione del trasferimento. Creazione delle sei bozze e revisione umana desktop/mobile restano passi successivi distinti. Evidenze operative e piano dettagliato conservati nell'indice privato; nessun avanzamento dei gate di pubblicazione.
