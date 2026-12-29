# Misurazione editoriale e percorsi opzionali

## T09 — tempo editoriale

Registrare in sede privata la durata effettiva di attività equivalenti manuali e assistite, dopo la revisione della qualità. Usare lo stesso perimetro e annotare condizioni, correzioni e interventi umani. Il confronto è descrittivo e non dimostra causalità.

`python -m camalanca timing-compare observations.json` legge un oggetto con `task_id`, `manual` e `assisted`. Le ultime due proprietà contengono liste di misure con `seconds` e `quality_reviewed` impostato a `true`. Il comando restituisce mediana, intervallo e differenza. Nessuna misura reale è inclusa.

Per più attività, `timing-study observations.json` accetta un oggetto
`tasks` con una lista di osservazioni nel formato di `timing-compare`.
Ogni attività deve avere un `task_id` distinto. Il riepilogo conserva i
risultati per attività e riporta la somma delle mediane e la loro differenza.

## T10 — adattatore MCP facoltativo

`python -m camalanca.mcp --root <directory>` avvia esplicitamente un processo stdio per il solo strumento `editorial_preview`. La directory deve contenere soltanto sorgenti locali autorizzate. Il percorso richiesto è relativo alla directory e non può uscirne. L’adattatore usa il renderer locale, senza accesso WordPress o operazioni di scrittura. Il protocollo implementato negozia `2024-11-05`. Non è stata verificata l’interoperabilità con un client MCP esterno.

## T11 — modello digitale

`python -m camalanca twin-check model.glb --evidence evidence.json` controlla il contenitore GLB 2.0, l’hash, il limite di byte e i riferimenti forniti. Il file di evidenze contiene `sha256`, `measured_cm` (due misure in ordine 224 e 137 cm), `tolerance_cm`, `scale_reference`, `rights_reference`, `max_bytes` e `performance_reference`.

`evidence.json` è un manifesto separato dal modello GLB: non è incorporato nel file 3D e l’operatore non deve compilarlo manualmente. Il controllo può ricavare dal GLB hash e dimensione; misure, tolleranza e riferimenti di scala, diritti e prestazioni richiedono evidenze reali e revisione umana. Un riferimento ai diritti può essere una dichiarazione del creatore, purché resti attribuita e conservata come evidenza umana; il validatore non ne autentica il contenuto. Tenere modello e manifesto fuori dal repository pubblico; documentare qui soltanto criteri generali, mai percorsi o riferimenti privati.

Il controllo non ricava la scala dalla geometria, non autentica i diritti e non misura tempi di rendering o memoria. Restano necessari revisione geometrica, verifica dei diritti e prove prestazionali sui dispositivi previsti. Nessun modello è incluso nel repository.
