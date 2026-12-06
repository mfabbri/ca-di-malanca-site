# Incremento corrente e prossimo passo

## Priorità approvate dall’operatore — 06/12/2026

**Home D25: revisione visiva chiusa.** L’operatore approva la prova privata su desktop e telefono («approvata anche su mobile»), senza correzioni segnalate. È una revisione umana della pagina esistente, non un test browser dell’agente o un’autorizzazione alla pubblicazione. Manifest, mapping e artefatti D25 restano validi per riprendere senza ricreare pagina/media; diritti e futura produzione mantengono i propri gate.

**Git:** consolidamento di `codex/template-editoriali` e riepiloghi riallineati nella PR esclusivamente documentale #3 verso `main`; merge autorizzato dall’operatore. Codice tema/test e fondazione T03 locale sono esclusi. Consultare l’esito Git nella consegna della chat.

**Codice:** T02 approvato soltanto per la fondazione offline T03. Primo incremento locale verificato: package Python, `doctor`, `pages list/get`, configurazione fittizia, identità/allowed origin, timeout e paginazione con HTTP simulato; 27 test PASS. Non pubblicato con la PR documentale, nessun trasporto di rete o caricamento credenziali reali. Riproduzione e limiti in [CLI offline](cli-offline.md). Prossimo passo di codice: revisione e integrazione separata di questi file; T03a richiede ancora target/accesso idonei e consenso ai test live.

**T06 parallelo:** resta parziale. Dopo la prima indicazione FTPS, l’operatore precisa che la connessione disponibile è solo FTP e che il percorso fisico staging non è noto. Riferimento alla connessione recuperato privatamente, senza stampare valori; nessuna connessione eseguita, nessuna credenziale inviata in chiaro. Alternativa: acquisizione manuale dei sorgenti originali via File Manager HTTPS, con directory staging identificata e archivio privato; poi riconciliazione TT3 offline. L’export REST è logico e non basta al ripristino esatto. Non contattati i siti né trasferiti file in questa sessione. Le sezioni seguenti conservano evidenze e percorsi T06 precedenti: non sostituiscono la priorità T03 della [roadmap](roadmap.md).

## Preparazione della prova privata staging — 06/12/2026

Confronto aggiornato e acquisizione REST in sola lettura conclusi su autorizzazione, senza browser né richieste alla produzione. Confermati TT3, home privata e conservazione dei contenuti/CSS della prova precedente; nessuna collisione rilevata nei sei slug e nomi template previsti. Snapshot ed export logico cifrati, riletti e indicizzati privatamente. Nessun tema o contenuto modificato.

**Trasferimento bloccato:** il tema staging attuale differisce sostanzialmente dalla baseline storica nei tre file originali e contiene un pattern aggiuntivo; il candidato non va sostituito direttamente. L'export REST materializza template/stili effettivi e non certifica un backup esatto del filesystem. Non verificato un canale per trasferire file PHP senza browser. Prossimo incremento: verificare trasporto cifrato circoscritto allo staging e backup dei sorgenti originali, poi riconciliare il candidato offline preservando le personalizzazioni prima di approvare qualsiasi trasferimento. [Esiti e limiti](serializzazione-gutenberg.md#preparazione-autorizzata-in-sola-lettura--esito). Nessuna demo remota creata; T06 resta parziale.

Vincolo corrente: sole API e strumenti offline, nessun browser dell'agente. Consensi e confini recenti in [D28–D32](decision-log.md); metodo di confronto/backup nel [playbook rilascio](../.codex/playbooks/wordpress-modifica-rilascio.md#confronto-aggiornato-e-limiti-dellexport-rest), acquisizioni e ripresa nel [playbook REST](../.codex/playbooks/wordpress-rest-sola-lettura.md). Consolidamento documentale concluso senza nuove richieste ai siti o modifiche tema/DB.

## Incrementi precedenti del candidato — sintesi storica, 06/12/2026

I prossimi passi descritti in questa sezione rappresentano il momento dei singoli incrementi; per l'azione corrente valgono il punto di ripresa sopra e la roadmap. Gli esiti offline non sono stati estesi al tema staging divergente.

Serializzazione Gutenberg core verificata offline mantenendo TT3: 15 fixture (sei pattern editoriali, due condivisi, sei template risolti e blank), 240 blocchi validi, 12 cicli modifica/ripristino, 4 casi negativi respinti; zero HTTP/browser/bootstrap WordPress. Contratto TT3 ancora PASS. ZIP revisionabile dei soli 17 file e manifest hash preparati privatamente, non installati o trasferiti. [Metodo, esiti e preparazione staging](serializzazione-gutenberg.md). Prossimo passo proposto: predisporre una prova privata su staging con consenso distinto, backup/confronto aggiornati e canale di trasferimento file del tema verificato; nessun gate di pubblicazione superato.

Contratto di regressione TT3 formalizzato e test offline aggiunti: sei template/mapping/pattern, blank ereditato da TT3 1.6, assenza di override generali/home, preservazione index/enqueue e isolamento della front page. Suite comportamentale/parser/contratto e 18 casi negativi superati. Modificati solo test/fixture e documentazione; tema installato e bozze non modificati. [Contratto e comando](contratto-regressione-tt3.md). La verifica successiva della serializzazione core è conclusa come indicato sopra; restano Agenda, configurazione editor sul target e revisione editoriale, senza avanzamento dei gate di pubblicazione.

Confronto offline con baseline concluso: 14 file aggiunti, 2 modificati, index.php identico e nessuna rimozione. Fonti e hash della prova precedente riconciliati. La differenza TT3/TT4 è fra baseline del child e pacchetto grafico, non una migrazione del tema attestata dalle evidenze salvate. Raccomandato mantenere il parent TT3 già nel candidato, preservare la dipendenza dal template blank e formalizzare un contratto di regressione offline; nessuna modifica al tema o nuova richiesta ai siti. [Proposta e limiti](template-editoriali.md#confronto-offline-con-baseline-e-parent).

Manifest tecnico REST locale autenticato completato dopo approvazione specifica di account tecnico, guard GET/loopback e credenziale DPAPI. Verificate sei bozze/stati/template/hash, sei template effettivi, logo e 17 file del candidato; contenuti, menu, revisioni demo e impostazioni home preservati. Acquisizione con 16 GET riuscite e una GET fuori perimetro respinta. Manifest, risposte e credenziale custoditi privatamente e rilettura verificata. Nessun browser, staging o produzione. T06 resta parziale: editor visuale e compatibilità col target di rilascio non certificati. Il successivo confronto offline è concluso come indicato sopra; nuove modifiche e operazioni remote rimangono separate.

Vincolo operativo aggiornato dall'operatore: nessuna automazione o utilizzo del browser sul PC; proseguire tramite API WordPress e strumenti offline. La prova Chrome è annullata prima di modificare le bozze. Le precedenti osservazioni visuali restano evidenze storiche, non autorizzano ulteriori interazioni UI. Il test di modifica visuale resta non certificato; una prova REST non può sostituirlo. Riesame architetturale concluso: candidato locale coerente, T06 ancora parziale. L’incremento del manifest REST è ora concluso come indicato sopra; nessuna nuova scrittura editoriale di prova eseguita.

Seguito autorizzato: backup privati, aggiornamento/attivazione del child e sei demo in bozza; ripetizione senza duplicati e contenuti preesistenti preservati. Verificate tutte le anteprime autenticate a 1440×1000 e 390×844: layout senza overflow orizzontale, menu mobile e fallback funzionanti. Il logo locale mancante è stato corretto su autorizzazione usando quello del pacchetto fornito, con nuovo backup e verifica di header/footer su tutte le dodici anteprime. Testi/media editoriali restano segnaposto. Home locale confrontata desktop/mobile: il cambio del tema attivo ne modifica il rendering e non equivale alla home di staging. Nessuna modifica remota. [Stato e limiti](template-editoriali.md#prova-locale-successiva--verifica-visiva-conclusa-con-riserve); backup, mapping e audit restano privati. Prossimo passo: completare contenuti/diritti e le verifiche di editing e rendering ancora aperte; nessun gate di pubblicazione superato.

Verifica Gutenberg successiva: su tutte le sei demo provati modifica, salvataggio in bozza, riapertura e ripristino esatto del contenuto nell’editor del codice. Stato/template e contenuti confermati nel DB locale; revisioni di test conservate. Canvas visuale vuoto nel browser integrato: modifica diretta dei blocchi non certificata, causa non identificata; la successiva prova Chrome è stata annullata al login senza modifiche. Nessun ulteriore uso del browser da parte dell’agente. [Esiti distinti](template-editoriali.md#verifica-successiva-di-salvataggio-gutenberg). Nessuna operazione remota.

Preparazione offline precedente (stato storico prima della prova locale):

Su richiesta dell'operatore, predisposti nel child theme sei template editoriali e sei pattern Gutenberg, header/footer condivisi e navigazione risolta per ambiente. Conservati parent e codice della home; nessuna pagina o menu creato nel DB, nessuna copia nell'installazione locale, nessuna operazione su staging/produzione. Font DM Sans e palette del pacchetto riusati; logo dall'installazione, testi e immagini sostituiti da segnaposto fino a revisione di fonti/diritti. Lint e contratti offline verificati; collaudo visivo desktop/mobile e confronto della home ancora da svolgere. Dettagli e rilascio/rollback in [template editoriali](template-editoriali.md); avanzamento T06 parziale in [roadmap](roadmap.md#preparazione-tema-t06--06122026).

Prossimo passo dell'incremento: prova autorizzata in ambiente funzionante con backup e controllo delle personalizzazioni Site Editor. I servizi locali non sono stati avviati. Nessun completamento dei gate T05/T06/T07. La precedente prova privata della home resta separata e preservata; il suo punto di ripresa segue sotto.

## Punto di ripresa precedente — prova homepage privata

Aggiornato al 06/12/2026. **Homepage di prova privata creata e assegnata sullo staging via REST nel perimetro D25, senza browser e senza richieste alla produzione.** Grafica portata in una pagina nuova, tema attivo e contenuto della Home precedente preservati. Snapshot, mapping, audit e archivio completo conservati privatamente. Controlli REST conclusi; revisione visiva desktop/mobile ancora da eseguire. T01 e la CLI/pipeline di progetto restano parziali. Commit e push della sola documentazione autorizzati in D27; nessuna operazione sul sito inclusa.

La [roadmap](roadmap.md) resta l’unica fonte del piano; [assessment](assessment.md) indica perimetri e limiti pubblicabili. Per metodo e riuso seguire l’[indice playbook](../.codex/playbooks/README.md): [REST in sola lettura](../.codex/playbooks/wordpress-rest-sola-lettura.md) per acquisizioni, [homepage via REST](../.codex/playbooks/wordpress-homepage-rest.md) per ripresa della prova e scritture circoscritte autorizzate.

## Decisioni e progressi da riusare

| Ambito | Riferimento |
|---|---|
| Piano | Accessi operatore prima del provider; T03 offline separato da T03a live. PR #1/#2 unite a main; T02 approvato solo per T03 offline |
| Database D17 | Un DB condiviso con prefissi distinti è il vincolo di progetto scelto. Non richiedere un secondo DB come prerequisito; separazione logica e confini dei privilegi restano gate |
| Collegamento D18/D19 | Gestione della credenziale e verifica diagnostica completate nel perimetro autorizzato; riusare il riferimento privato senza nuove rotazioni o account |
| Inventario D20 | Inventario editoriale in lettura completato; rapporto di riferimento corretto e limiti indicizzati privatamente |
| Analisi e proposta D21 | Analisi della pagina principale e dei riferimenti immagine completata; proposta revisionabile privata, separata dal pubblicato |
| Prova homepage D22/D25 | Originali preservati; variante portata via REST in nuova homepage privata. Font/media verificati, CSS limitato alla pagina, accesso anonimo negato. Non è installazione del child theme né collaudo visivo |

## Fonti e custodia

- Perimetri pubblicabili: [punto di ripresa staging](assessment.md#punto-di-ripresa-amministrazione-dello-staging), [inventario](assessment.md#inventario-editoriale-staging--05122026), [analisi pagina](assessment.md#analisi-pagina-principale-e-proposta-editoriale--05122026), [prova privata](assessment.md#prova-homepage-rest-privata--06122026). Consensi e decisioni in [D14–D27](decision-log.md).
- Dettaglio operativo: registro locale privato `session-index.json`, con target atteso, credenziale DPAPI, helper e rapporti. La voce `homepage_trial` identifica manifest completato, mapping, LEGGIMI e bundle della prova homepage; `theme_trial_preparation` indica rapporto, manifest corrente, audit e candidato della successiva preparazione tema. Usare ciascun riferimento per il proprio perimetro, senza confondere le due prove. Il manifest aggiornato della preparazione corregge il primo mantenendolo come evidenza precedente; il log dell'ultima invocazione non sostituisce l'audit cumulativo. L’indice conserva anche l’archivio documentale precedente alla revisione per pubblicazione. Tutto fuori checkout/webroot; percorsi concreti recuperabili dalla consegna della chat.
- Riusare indice e rapporti prima di nuove richieste al sito; non scegliere una copia solo in base alla data. Un rapporto è uno snapshot, non una prova di freschezza continua.
- Nel Git pubblico decisioni, metodi, avanzamento del lavoro e limiti; evidenze sullo stato operativo, diagnostica SQL/hosting, inventario dettagliato, raw, ID, URL operativi, segreti e bozze non approvate restano privati. WordPress resta autorità del pubblicato.

## Prossimo passo storico della sola prova homepage — revisione ora chiusa

La revisione visiva proposta in precedenza è ora approvata dall’operatore su desktop e telefono come indicato in apertura. Per riprendere la prova riusare il manifest completato, il mapping e il LEGGIMI dell’archivio privato indicato nella consegna D25: non ricreare pagina, font o media. Per modifiche confrontare stato remoto e snapshot, preservare contenuti/stili estranei; il piano di ripristino è preparato ma non eseguito. Nessun browser da parte dell’agente. Diritti e revisione editoriale restano necessari per un’eventuale pubblicazione futura in produzione, distinta da questa prova privata.

D25 autorizza soltanto questa esecuzione circoscritta via REST, con audit persistente privato; non completa T01a/T01b/T02a o la CLI T03–T07. Restano distinti isolamento SQL/fisico non certificato, controlli logici sulle operazioni della prova effettivamente eseguiti e revisione visiva non svolta. Nessuna autorizzazione a produzione, cambio tema/account/privilegi o ripristino DB.

Consolidamento D26: riesame della sessione e metodo riutilizzabile salvati nei playbook; nessuna nuova lettura live o scrittura sul sito. Limiti della discovery, persistenza cifrata, ripresa e ripristino sono descritti nei playbook, non da ricostruire ripetendo le prove.

## Evitare ripetizioni

Non richiedere altre schermate, ricostruire hosting/accessi o ripetere verifiche DB, uploads, identità, grant, indicizzazione, inventario o analisi già acquisiti. Prima consultare la copia privata dell’assessment e i rapporti indicizzati; proporre un nuovo controllo solo per una lacuna concreta. Non riaprire richieste al provider per completare una checklist. La validazione minima del target prima di una nuova esecuzione autorizzata resta necessaria e non è un nuovo assessment. Provider solo per un limite concreto non risolvibile con accessi e fonti disponibili.
