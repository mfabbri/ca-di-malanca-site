# WordPress: diagnosi e recupero selettivo

Delimitare ambiente, file e dati interessati prima di intervenire. Distinguere il checkout Git dalle installazioni WordPress e verificare il percorso dell'installazione effettiva. Riutilizzare le evidenze private già disponibili e riconciliare eventuali operazioni interrotte prima di ripeterle.

Per diagnosticare il core confrontare versione, provenienza e checksum dei file pertinenti con la distribuzione ufficiale corrispondente. Non assumere che file della stessa dimensione siano identici. Escludere configurazioni, media e contenuti privati dagli inventari pubblici. Un errore di accesso non dimostra l'assenza di un file.

Prima di un recupero predisporre un manifest dei soli file interessati, una copia ripristinabile, controlli anti-drift e un piano di rollback. Preservare separatamente le copie sane e quelle dello stato guasto. Provare il candidato in isolamento e ottenere il consenso specifico prima di scrivere sul target. Evitare ripristini globali di database condivisi o sostituzioni di componenti non comprese nel perimetro autorizzato.

Dopo un intervento verificare integrità, funzionalità essenziali e protezione degli accessi. Registrare risultati e limiti privatamente; una verifica sintattica o una risposta HTTP isolata non certifica l'intero sito. Per la copertura dei backup consultare la [strategia](../../docs/backup-ripristino.md).
