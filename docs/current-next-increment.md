# Incremento corrente e prossimo passo

Aggiornato al 05/12/2026. **Collegamento diagnostico REST, inventario editoriale e analisi della pagina principale conclusi nei perimetri D18–D21; proposta editoriale privata pronta per revisione.** T01 resta parziale. Nessuna bozza WordPress creata o contenuto modificato. L’operatore ha autorizzato commit e push della documentazione consolidata; nessun consenso a modifiche del sito deriva da questa pubblicazione.

La [roadmap](roadmap.md) resta l’unica fonte del piano; [assessment](assessment.md) indica perimetri e limiti pubblicabili. Per metodo e riuso seguire l’[indice playbook](../.codex/playbooks/README.md), in particolare [REST in sola lettura](../.codex/playbooks/wordpress-rest-sola-lettura.md).

## Decisioni e progressi da riusare

| Ambito | Riferimento |
|---|---|
| Piano | Accessi operatore prima del provider; T03 offline separato da T03a live. PR #1/#2 unite a main; governance T02 ancora da approvare |
| Database D17 | Un DB condiviso con prefissi distinti è il vincolo di progetto scelto. Non richiedere un secondo DB come prerequisito; separazione logica e confini dei privilegi restano gate |
| Collegamento D18/D19 | Gestione della credenziale e verifica diagnostica completate nel perimetro autorizzato; riusare il riferimento privato senza nuove rotazioni o account |
| Inventario D20 | Inventario editoriale in lettura completato; rapporto di riferimento corretto e limiti indicizzati privatamente |
| Analisi e proposta D21 | Analisi della pagina principale e dei riferimenti immagine completata; proposta revisionabile privata, separata dal pubblicato |

## Fonti e custodia

- Perimetri pubblicabili: [punto di ripresa staging](assessment.md#punto-di-ripresa-amministrazione-dello-staging), [inventario](assessment.md#inventario-editoriale-staging--05122026), [analisi pagina](assessment.md#analisi-pagina-principale-e-proposta-editoriale--05122026). Consensi e decisioni in [D14–D21](decision-log.md).
- Dettaglio operativo: registro locale privato `session-index.json`, con target atteso, credenziale DPAPI, helper, rapporti correnti/superati e proposta. L’indice collega anche la copia integrale privata dei documenti della sessione conservata prima della revisione per pubblicazione. Tutto fuori checkout/webroot; percorsi concreti recuperabili dalla consegna della chat.
- Riusare indice e rapporti prima di nuove richieste al sito; non scegliere una copia solo in base alla data. Un rapporto è uno snapshot, non una prova di freschezza continua.
- Nel Git pubblico decisioni, metodi, avanzamento del lavoro e limiti; evidenze sullo stato operativo, diagnostica SQL/hosting, inventario dettagliato, raw, ID, URL operativi, segreti e bozze non approvate restano privati. WordPress resta autorità del pubblicato.

## Prossimo passo concreto

Revisionare la proposta privata e confermare informazioni di visita (accesso, apertura/prenotazione, contatto, accessibilità), immagine/diritti o alternativa tipografica. Eventuale bozza separata e successiva validazione richiedono autorizzazione esplicita e i gate pertinenti; non sovrascrivere il pubblicato o promuovere/pubblicare automaticamente.

Le verifiche residue e le relative evidenze sono nel registro privato; nessun gate di isolamento, rendering, revisione o pubblicazione è completato dalla sola lettura riuscita. T03 richiede approvazione T02 del perimetro; T03a richiede T01b e consenso live; T02a e audit/mapping durevoli restano gate prima delle scritture. Le attività documentali non autorizzano nuovi test live.

## Evitare ripetizioni

Non richiedere altre schermate, ricostruire hosting/accessi o ripetere verifiche DB, uploads, identità, grant, indicizzazione, inventario o analisi già acquisiti. Prima consultare la copia privata dell’assessment e i rapporti indicizzati; proporre un nuovo controllo solo per una lacuna concreta. Non riaprire richieste al provider per completare una checklist. La validazione minima del target prima di una nuova esecuzione autorizzata resta necessaria e non è un nuovo assessment. Provider solo per un limite concreto non risolvibile con accessi e fonti disponibili.
