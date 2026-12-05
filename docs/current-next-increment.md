# Incremento corrente e prossimo passo

T00 — documentazione consolidata nel branch `feature/editorial-publishing` della PR #1 su autorizzazione del 05/12/2026; revisione e merge restano pendenti. Non autorizza T02, provisioning o rilascio. Vedi `docs/t00-consolidation.md` per confronto, verifiche e proposta di integrazione.

Prossimo lavoro: T01 — assessment tecnico in sola lettura, stato parziale e bloccato su verifiche operatore. Leggere prima `docs/assessment.md`; non ripetere tentativi remoti senza nuove evidenze. Consultare solo la sezione T01 della roadmap e il playbook pertinente.

1. Confermare prodotto Register.it, staging disponibile, trasporto di deployment e URL attuali. Le osservazioni hosting di ottobre sono storiche.
2. Verificare versione WP/PHP, tema e plugin attivi, editor/template nel DB; il codice presente in Git non prova quale tema sia attivo.
3. Verificare REST e autenticazione/capacità con account minimo predisposto dall'operatore; non chiedere credenziali in chat. Gli errori del web reader non sono status HTTP del sito.
4. Confermare staging con DB/media/account isolati, HTTPS, preview mobile protetta e accesso REST; nessun provisioning in T01.
5. Confermare protezioni GitHub e backend audit/stato protetto. T01a richiede autorizzazione; poi T01b e T02a, dopo approvazione governance. T03 resta vincolato ai gate della roadmap.

Nessuna disponibilità operativa del sito locale attestata da T00. Nessuna scrittura live, creazione media/pagine, importazione DB o modifica tema autorizzata.
