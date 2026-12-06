# Incremento corrente e prossimo passo

Aggiornato al 06/12/2026. **Homepage di prova privata creata e assegnata sullo staging via REST nel perimetro D25, senza browser e senza richieste alla produzione.** Grafica portata in una pagina nuova, tema attivo e contenuto della Home precedente preservati. Snapshot, mapping, audit e archivio completo conservati privatamente. Controlli REST conclusi; revisione visiva desktop/mobile ancora da eseguire. T01 e la CLI/pipeline di progetto restano parziali. Commit e push della sola documentazione autorizzati in D27; nessuna operazione sul sito inclusa.

La [roadmap](roadmap.md) resta l’unica fonte del piano; [assessment](assessment.md) indica perimetri e limiti pubblicabili. Per metodo e riuso seguire l’[indice playbook](../.codex/playbooks/README.md): [REST in sola lettura](../.codex/playbooks/wordpress-rest-sola-lettura.md) per acquisizioni, [homepage via REST](../.codex/playbooks/wordpress-homepage-rest.md) per ripresa della prova e scritture circoscritte autorizzate.

## Decisioni e progressi da riusare

| Ambito | Riferimento |
|---|---|
| Piano | Accessi operatore prima del provider; T03 offline separato da T03a live. PR #1/#2 unite a main; governance T02 ancora da approvare |
| Database D17 | Un DB condiviso con prefissi distinti è il vincolo di progetto scelto. Non richiedere un secondo DB come prerequisito; separazione logica e confini dei privilegi restano gate |
| Collegamento D18/D19 | Gestione della credenziale e verifica diagnostica completate nel perimetro autorizzato; riusare il riferimento privato senza nuove rotazioni o account |
| Inventario D20 | Inventario editoriale in lettura completato; rapporto di riferimento corretto e limiti indicizzati privatamente |
| Analisi e proposta D21 | Analisi della pagina principale e dei riferimenti immagine completata; proposta revisionabile privata, separata dal pubblicato |
| Prova homepage D22/D25 | Originali preservati; variante portata via REST in nuova homepage privata. Font/media verificati, CSS limitato alla pagina, accesso anonimo negato. Non è installazione del child theme né collaudo visivo |

## Fonti e custodia

- Perimetri pubblicabili: [punto di ripresa staging](assessment.md#punto-di-ripresa-amministrazione-dello-staging), [inventario](assessment.md#inventario-editoriale-staging--05122026), [analisi pagina](assessment.md#analisi-pagina-principale-e-proposta-editoriale--05122026), [prova privata](assessment.md#prova-homepage-rest-privata--06122026). Consensi e decisioni in [D14–D27](decision-log.md).
- Dettaglio operativo: registro locale privato `session-index.json`, con target atteso, credenziale DPAPI, helper e rapporti. La voce `homepage_trial` identifica manifest completato, mapping, LEGGIMI e bundle correnti; usare questi riferimenti per la prova invece dei rapporti editoriali precedenti alla sua creazione. L’indice conserva anche l’archivio documentale precedente alla revisione per pubblicazione. Tutto fuori checkout/webroot; percorsi concreti recuperabili dalla consegna della chat.
- Riusare indice e rapporti prima di nuove richieste al sito; non scegliere una copia solo in base alla data. Un rapporto è uno snapshot, non una prova di freschezza continua.
- Nel Git pubblico decisioni, metodi, avanzamento del lavoro e limiti; evidenze sullo stato operativo, diagnostica SQL/hosting, inventario dettagliato, raw, ID, URL operativi, segreti e bozze non approvate restano privati. WordPress resta autorità del pubblicato.

## Prossimo passo concreto

Revisionare visivamente la prova accedendo allo staging con account autorizzato. Riusare il manifest completato, il mapping e il LEGGIMI dell’archivio privato indicato nella consegna D25: non ricreare pagina, font o media. Per modifiche confrontare stato remoto e snapshot, preservare contenuti/stili estranei; il piano di ripristino è preparato ma non eseguito. Nessun browser da parte dell’agente. Diritti e revisione editoriale restano necessari per un’eventuale pubblicazione futura in produzione, distinta da questa prova privata.

D25 autorizza soltanto questa esecuzione circoscritta via REST, con audit persistente privato; non completa T01a/T01b/T02a o la CLI T03–T07. Restano distinti isolamento SQL/fisico non certificato, controlli logici sulle operazioni della prova effettivamente eseguiti e revisione visiva non svolta. Nessuna autorizzazione a produzione, cambio tema/account/privilegi o ripristino DB.

Consolidamento D26: riesame della sessione e metodo riutilizzabile salvati nei playbook; nessuna nuova lettura live o scrittura sul sito. Limiti della discovery, persistenza cifrata, ripresa e ripristino sono descritti nei playbook, non da ricostruire ripetendo le prove.

## Evitare ripetizioni

Non richiedere altre schermate, ricostruire hosting/accessi o ripetere verifiche DB, uploads, identità, grant, indicizzazione, inventario o analisi già acquisiti. Prima consultare la copia privata dell’assessment e i rapporti indicizzati; proporre un nuovo controllo solo per una lacuna concreta. Non riaprire richieste al provider per completare una checklist. La validazione minima del target prima di una nuova esecuzione autorizzata resta necessaria e non è un nuovo assessment. Provider solo per un limite concreto non risolvibile con accessi e fonti disponibili.
