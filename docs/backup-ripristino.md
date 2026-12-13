# Backup e ripristino WordPress

Ogni generazione deve comprendere file, database, configurazioni e media necessari al recupero, con inventario e verifica d'integrità. Conservare il manifest e le configurazioni riservate in uno spazio privato separato dal repository e dal webroot.

## Copertura e consistenza

Identificare le tabelle e le dipendenze dell'ambiente, incluse eventuali tabelle utenti o plugin condivise. Un prefisso da solo non dimostra l'isolamento. Acquisire file e database in un intervallo coerente, registrando eventuali scritture concorrenti e i limiti del metodo. Conservare anche gli originali dei media esterni, le versioni approvate e il mapping necessario al recupero.

Per database condivisi non ripristinare l'intero database per recuperare un solo ambiente. Definire e verificare il perimetro di tabelle e file prima di qualsiasi ripristino. Se le dipendenze non sono chiare, fermare l'operazione e chiarirle.

## Copie e custodia

Conservare copie cifrate indipendenti, inclusa una fuori sede, e custodire la chiave separatamente. Una copia dello stato guasto va conservata distinta dalle generazioni sane. Verificare regolarmente integrità, decifratura e disponibilità del responsabile e del sostituto. Frequenza, retention e obiettivi di recupero devono essere concordati e verificati con una prova.

## Prova di recupero

Su autorizzazione, ripristinare una copia in un ambiente isolato con database distinto e dati sanitizzati. Disabilitare email, cron e accessi esterni nella prova. Verificare contenuti, accessi, media, chiavi e tempi effettivi. Documentare esito e limiti privatamente; non promuovere copie incomplete o corrotte a punti di recupero sani.

Prima di modifiche o rilasci verificare un punto di recupero pertinente, un piano di rollback e le autorizzazioni per il target. La prova di recupero non autorizza la pubblicazione.
