# Procedura di sessione

1. Leggere AGENTS.md e current-next-increment; usare l'indice playbook per scegliere i soli documenti pertinenti. Roadmap unica: docs/roadmap.md. History/reference solo per una domanda di provenienza o confronto.
2. Verificare git status; identificare incremento, criteri d'uscita e vincoli. Non scartare modifiche preesistenti. Se manca un prerequisito, raccogliere evidenze sicure e registrare il blocco senza inventare esiti.
3. Applicare il minimo cambiamento coerente; preferire CLI/API disponibili al browser. Cercare con rg, leggere sezioni mirate, evitare dump di repository/log/media e ripetizioni. Riutilizzare codice e contratti. Usare strumenti e livello di ragionamento proporzionati; non fissare nomi di modelli o presupporre abilitazioni. Nessuna delega automatica richiesta da questa procedura.
4. Per codice: test pertinenti, HTTP simulato e fixture pubbliche. Per documentazione: link, coerenza, diff, esclusioni e revisione dei candidati. Non eseguire test live senza autorizzazione. Per staging/CI-CD leggere environments e deployment; usare riferimenti fidati e gate separati per promozione/pubblicazione.
5. Aggiornare stato solo con progressi verificati, distinguere storico/proposto/operativo. Riportare file, controlli, blocchi e prossimo passo. Merge, commit, push, DB, deploy e pubblicazione solo se autorizzati specificamente.
