# T01 — assessment: perimetro pubblico e punto di ripresa

Aggiornato al 05/12/2026. **T01 resta parziale.** Questo documento conserva soltanto perimetri di lavoro, criteri e riferimenti pubblicabili. La cronologia completa dei riscontri dell’operatore e delle letture, gli inventari e la diagnostica dell’ambiente sono nello spazio privato indicizzato dalla sessione, fuori Git/webroot. Il consolidamento non approva governance T02 o target per scritture.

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
| D21 | Analisi della pagina principale e proposta privata concluse; proposta non applicata, nessuna bozza WordPress o pubblicazione autorizzata |

## Punto di ripresa: amministrazione dello staging

Partire da [incremento corrente](current-next-increment.md) e [playbook REST in sola lettura](../.codex/playbooks/wordpress-rest-sola-lettura.md). L’indice locale privato `session-index.json` identifica la credenziale esistente, il target atteso, gli helper, i rapporti di riferimento e la proposta. Collega anche la copia integrale dei documenti della sessione conservata prima della revisione per il Git pubblico. I percorsi concreti restano nella consegna privata della chat.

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

Revisionare la proposta privata e confermare le informazioni pratiche e la scelta dell’immagine con diritti, oppure l’alternativa tipografica. Solo dopo un’eventuale autorizzazione pertinente preparare una bozza separata rispettando i gate; mai sovrascrivere silenziosamente il pubblicato. Non ripetere predisposizione credenziale, inventario o analisi per un’attività documentale.

Nessun merge, provisioning, scrittura sul sito, promozione o pubblicazione deriva da questo rapporto. L’operatore autorizza commit e push della sola documentazione consolidata; tale consenso non rende pubblicabili i rapporti operativi o le bozze private.
