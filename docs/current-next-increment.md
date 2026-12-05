# Incremento corrente e prossimo passo

T01 — assessment tecnico in sola lettura eseguito per la parte accessibile il 05/12/2026; **parziale, controlli operatore pendenti**. T00 integrato nella PR #1 a `d620a6c`; governance T02 e merge ancora pendenti. Aggiornamento T01 documentale integrato nel branch della PR #1 con autorizzazione separata a commit/push; nessun gate operativo sbloccato.

Leggere prima [assessment](assessment.md), poi solo sezioni necessarie della [roadmap](roadmap.md) e [playbook pertinente](../.codex/playbooks/README.md). Non ripetere i precedenti tentativi del web reader: GET diretti anonimi home/REST/pages/media HTTP 200, identità anonima HTTP 401. Application Passwords annunciate, capability autenticate non verificate.

Prossime verifiche operatore, in ordine:

1. Confermare in wp-admin tema/parent attivi, versioni WP/PHP, plugin ed editor/template DB. La home serve CSS ComingSoon/Twenty Twenty-Four, Git contiene ca-di-malanca-child/Twenty Twenty-Three. Chiarire la baseline attuale senza correggere o sincronizzare il tema.
2. Confermare prodotto Register.it, staging esistente/disponibile, isolamento e preview mobile protetta, trasporto deployment e backup. Non creare o sostituire ambienti.
3. Verificare ruolo/capability e disponibilità Application Passwords; prova GET autenticata solo con identità/gestione segreti autorizzate, mai credenziali in chat/Git. Nessuna scrittura di prova in T01.
4. Leggere impostazioni GitHub Environments/Branches non accessibili al connettore; confermare reviewer, bypass e restrizioni. Definire backend audit protetto nel successivo T02a.

Dettagli e limiti nella tabella operatore dell'assessment. Python 3.13.17, PHP 8.2.12, WP-CLI 2.12.0 e file core locale 6.8.2 osservati; sito/DB locali non validati e is_readable resta false nel contesto PHP corrente. Non avviare servizi, importare DB o modificare ACL.

T01 non completo. T01a richiede chiusura prerequisiti e autorizzazione al provisioning; poi T01b e T02a dopo governance T02. T03 resta vincolato ai gate della roadmap. Nessuna modifica tema/DB/ambienti, creazione media/pagine o pubblicazione autorizzata.
