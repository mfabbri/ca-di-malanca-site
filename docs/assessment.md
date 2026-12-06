# T01 — assessment: perimetro pubblico e punto di ripresa

Aggiornato al 06/12/2026. **T01 resta parziale; prova privata D25 eseguita nel solo perimetro autorizzato.** Questo documento conserva soltanto perimetri di lavoro, criteri e riferimenti pubblicabili. Cronologia completa, inventari, diagnostica e artefatti della prova sono nello spazio privato indicizzato dalla sessione, fuori Git/webroot. Il consolidamento non approva governance T02 o nuovi target per scritture.

## Perimetro e pubblicabilità

WordPress resta autorità dei contenuti pubblicati. Il repository pubblico ospita piano, contratti e metodi riutilizzabili; non è il registro operativo dell’hosting. Non includere account, configurazioni, topologia effettiva, privilegi rilevati, log, payload, inventari dettagliati, rapporti d’audit, percorsi/URL operativi o bozze non approvate.

Fonti distinte: dichiarazioni dell’operatore, osservazioni browser, letture REST autorizzate e verifiche locali. Non trasformare una conferma UI in prova di isolamento o una singola risposta in disponibilità continua. Non eseguire nuovi test per aggiornare un documento.

## Decisioni applicabili

| Decisione | Effetto sul piano |
|---|---|
| D14–D16 | Accessi operatore e fonti disponibili prima del provider; T03 offline distinto da integrazione live; evidenze e limiti assegnati ai gate senza certificazioni implicite |
| D17 | Un solo DB condiviso con prefissi distinti è il vincolo scelto dall’operatore. Non richiedere un secondo DB; privilegi effettivi, tabelle utenti e media richiedono verifica pertinente prima di operazioni dipendenti |
| D18–D19 | Predisposizione circoscritta della credenziale, sua sostituzione autorizzata e collegamento diagnostico conclusi; nessun nuovo account o consenso permanente a rotazioni |
| D20 | Inventario editoriale in sola lettura concluso nel perimetro richiesto; non è un censimento di ogni tipo di dato o una prova di parità con produzione |
| D21 | Analisi e proposta privata concluse nel perimetro di sola lettura; la successiva prova operativa ha consenso distinto D25 |
| D22–D24 | Originali del pacchetto preservati; riesame delle interfacce e scelta del porting REST per la prova grafica, senza confonderlo con installazione del child theme |
| D25 | Nuova homepage privata staging realizzata con audit/mapping e preservazione del preesistente; revisione visiva e pubblicazione produzione distinte |

## Punto di ripresa: amministrazione dello staging

Partire da [incremento corrente](current-next-increment.md) e [playbook REST in sola lettura](../.codex/playbooks/wordpress-rest-sola-lettura.md), oppure dal [playbook homepage](../.codex/playbooks/wordpress-homepage-rest.md) per la prova già realizzata. L’indice locale privato `session-index.json` identifica credenziale, target, helper, rapporti e proposta; `homepage_trial` identifica il risultato corrente della prova, mapping e bundle. Collega anche l’archivio documentale precedente alla revisione per il Git pubblico. I percorsi concreti restano nella consegna privata della chat.

Consultare quelle evidenze prima di ripetere verifiche di hosting, login, DB, uploads, permessi, indicizzazione o collegamento. Se manca un dettaglio necessario, recuperare il solo riferimento dalla chat, senza chiedere altre schermate o password. L’indice non sostituisce il consenso e la validazione del target prima di una nuova esecuzione live autorizzata.

L’uso di un DB condiviso non dimostra né rinuncia all’isolamento. Il contratto in [environments](environments.md) indica i controlli; il registro privato ne contiene gli esiti e i limiti. Ulteriori indagini vanno motivate dall’operazione proposta, senza riaprire una sequenza di controlli inconcludenti o una richiesta generica al provider.

## Inventario editoriale staging — 05/12/2026

D20 completato: metadati minimi di pagine/articoli con stati e gerarchie, tassonomie, media e definizioni dei tipi nel perimetro autorizzato. Esclusi testi completi, download media, utenti, donatori e contenuti di tipi aggiuntivi. Paginazione e conteggi verificati; rapporto dettagliato cifrato Windows DPAPI fuori checkout/webroot. La copia di riferimento corretta è indicizzata esplicitamente; non usare un’acquisizione superata o ricreare l’inventario per ricostruire il contesto.

Un inventario non è una transazione atomica del DB, non prova isolamento o disponibilità dei file e non autorizza modifiche. Metodo e accortezze di filtraggio/paginazione nel playbook, dettagli nel rapporto privato.

## Analisi pagina principale e proposta editoriale — 05/12/2026

D21 completato: raw della sola pagina identificata tramite il rapporto precedente, albero dei blocchi, collegamenti/ancore e confronto con metadati media. Analisi locale isolata, senza bootstrap WordPress/DB o esecuzione di HTML/script del contenuto. Nessuna richiesta a domini immagine esterni o produzione e nessun download media.

Raw, hash, riferimenti concreti e riscontri sono nel rapporto cifrato privato. La proposta revisionabile è separata e non approvata per pubblicazione; comprende struttura, testi, alternative immagine, informazioni mancanti e criteri di accettazione. Nessuna fonte storica, apertura, recapito o diritto media è stato inventato o dichiarato approvato. Un’analisi raw non collauda template, homepage assegnata, contrasto, mobile o disponibilità HTTP dei file.

## Governance e gate

La [roadmap](roadmap.md) è l’unica fonte di dipendenze. T03 offline richiede approvazione T02 del perimetro e HTTP simulato; T03a richiede T01b e consenso live. T02a e persistenza audit/mapping precedono scritture e rilasci; revisione, promozione a bozza e pubblicazione conservano consensi separati. Un helper privato diagnostico non è implementazione della CLI o accettazione di un incremento successivo.

## Uscita e prossimo passo

Revisionare visivamente la prova privata D25 con account autorizzato. Riusare mapping e snapshot per eventuali modifiche; non ricreare pagina/font/media o sovrascrivere la Home precedente. Informazioni pratiche, fonti e diritti restano da revisionare per un’eventuale futura pubblicazione. Non ripetere predisposizione credenziale, inventario, analisi o controlli DB già acquisiti per un’attività documentale.

Nessun merge, provisioning, scrittura sul sito, promozione o pubblicazione deriva da questo rapporto. Il precedente commit/push documentale autorizzato è concluso; dopo il consolidamento locale D26, l’operatore autorizza in D27 commit e push della sola documentazione corrente. Rapporti operativi e contenuti privati restano esclusi dal Git pubblico.

## Prova homepage REST privata — 06/12/2026

Nel perimetro D25 è stata realizzata e assegnata una nuova homepage privata sullo staging, portando la grafica scelta nel tema esistente tramite REST. Il contenuto della Home precedente e il tema attivo sono stati confrontati e preservati. Verificati template vuoto remoto, canali disponibili, destinazioni logiche dello storage e hash dei byte di font/media. Verificati contenuto renderizzato REST senza collegamenti editoriali/menu/moduli, CSS limitato alla pagina e accesso anonimo negato. Snapshot, mapping, intent/risposte delle scritture, manifest e artefatti sono conservati fuori Git/webroot nel registro privato.

Nessun browser, richiesta alla produzione, query SQL o cambio tema/account/privilegi. Non è il collaudo del child theme ZIP né una certificazione dell’isolamento SQL/fisico. Rendering visivo desktop/mobile non verificato; ripristino predisposto ma non eseguito. Non completa la CLI/pipeline della roadmap e non autorizza pubblicazione in produzione. Prossimo passo: revisione visiva dell’operatore e riuso del mapping per successive prove.

Il riesame D24 ha corretto una conclusione troppo ampia: permessi amministratore e metodi esposti sono distinti; la sola lettura nella rotta temi non impedisce il porting grafico mediante altre API. La prova D25 ha riusato i riscontri DB preesistenti, senza ripetere query non determinanti o richiedere nuovamente dati già acquisiti. Metodo e accortezze di discovery, filtri, storage, CSS, audit e ripresa sono nel playbook dedicato; la cronologia operativa dettagliata resta privata.

**Seguito del 06/12/2026:** l’operatore approva la Home D25 su desktop e telefono («approvata anche su mobile»), senza correzioni segnalate. Chiusa la sola revisione visiva umana; nessun browser dell’agente o nuova richiesta al sito. Esito registrato e riletto anche nel registro privato, senza modificare il manifest originale. Il limite visuale del precedente controllo REST sopra riportato descrive lo stato alla sua conclusione. Diritti media, isolamento e futura pubblicazione mantengono i propri gate; T06 del child theme resta separato e parziale.

## Prova child successiva — esito redatto

Il candidato riconciliato sui sorgenti originali forniti dall’operatore è stato trasferito nel solo child staging, senza cambiare identità del tema attivo o parent. D41 registra l’eccezione FTP non cifrato accettata dall’operatore per questa sola prova, dopo il rifiuto della negoziazione TLS; D42 registra l’esito. Backup/confronto e hash finali verificati, con audit persistente privato. REST prima/dopo conferma disponibilità dei sei template dai file e conservazione dei campi acquisiti di Home, impostazioni, stili, navigazione e personalizzazioni. [Dettagli metodologici e limiti](template-editoriali.md#prova-staging-via-ftp-autorizzata).

Nessuna demo remota creata, richiesta REST di scrittura, comando DB, browser o operazione produzione. La verifica visuale della Home era precedente al trasferimento: resta il ricontrollo manuale successivo, oltre al collaudo editoriale dei nuovi template. Queste evidenze non certificano ogni risorsa, isolamento SQL/fisico, diritti o intera pipeline; T06 rimane parziale. Per la ripresa usare `theme_ftp_trial` nel registro privato, senza ripetere l’upload o la predisposizione degli accessi.
