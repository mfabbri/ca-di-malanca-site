---
name: cdm-link-verification
description: Verifica i collegamenti effettivi delle pagine pubblicate Ca’ di Malanca, inclusi permalink, redirect e ancore. Usare dopo pubblicazioni o quando un link risulta inesistente.
---

# Verifica collegamenti

Per identità REST e custodia seguire [letture REST](../../../.codex/playbooks/wordpress-rest-sola-lettura.md). Per login, redirect canonici, query e attributi dei blocchi seguire [homepage REST](../../../.codex/playbooks/wordpress-homepage-rest.md#link-privati-login-e-redirect-canonico). Il codice verifica solo l’HTML osservato. Confrontare anche gli attributi JSON dei blocchi quando si propone una correzione.

1. Identificare ambiente e pagine pubblicate dal registro privato. Verificare identità e stato tramite REST in sola lettura. Non dedurre URL dai titoli o dagli ID.
2. Con consenso specifico alla rete, acquisire l’HTML frontend effettivo delle pagine nel contesto autorizzato. L’HTML REST può omettere header, footer e menu del tema. Se il frontend protetto non è accessibile, indicare il limite e non dichiarare il sito verificato.
3. Eseguire `scripts/agent-tools/check-page-links.py` sugli HTML acquisiti in sede privata con gli URL originali. Controllare ogni href, inclusi URL con slug, query e frammenti. Verificare la destinazione finale e l’eventuale pagina 404 restituita con stato 200. Un redirect verso login o fuori ambiente richiede verifica manuale.
4. Confrontare le destinazioni con i permalink REST delle pagine pubblicate. Un 200 su una pagina diversa da quella attesa non basta. Verificare manualmente i casi ambigui e i link esterni esclusi.
5. Riportare link controllati, errori, esclusioni e limiti. Nessuna modifica o pubblicazione implicita. Conservare output e HTML potenzialmente riservati fuori da Git.

Il controllo offline usa fixture HTTP simulate. Il controllo live richiede consenso specifico e non modifica il sito.

## Esecuzione

Impostare `PYTHONPATH=src` dalla radice del checkout. Fornire `--base`, `--pages`, `--navigation` e `--live` a `py -3 scripts/agent-tools/check-page-links.py`. Il JSON privato di `--pages` associa ogni URL frontend pubblicato al suo ID WordPress verificato. Includere tutte le destinazioni attese. Il JSON di `--navigation` associa ogni sorgente agli URL assoluti attesi nel menu. Una navigazione mancante blocca l’esito positivo.

Per frontend autenticato, `--snapshots` accetta un JSON privato che associa ogni URL richiesto a `status`, `final` e `html` (file UTF-8 relativo al manifest). Acquisire gli snapshot tramite la sessione autorizzata, senza esportare cookie. Includere sorgenti e destinazioni. Gli URL mancanti risultano non verificati.

Redirect, destinazioni non registrate, pagine senza identità riconoscibile, file e URL esterni richiedono verifica separata. Il comando termina con codice diverso da zero per qualsiasi esito non verificato, esclusi i protocolli mail e telefono. Un esito positivo riguarda i collegamenti HTML osservati, non quelli generati successivamente da JavaScript.

Per distinguere un 404 diretto da un 404 dopo redirect usare `py -3 scripts/agent-tools/diagnose-page-routing.py --base BASE --pages MAPPING --live` con consenso alla rete. Il comando esegue GET anonime e confronta permalink, query, anteprima e index.php. Oscura i parametri non necessari. Una form di login resta un esito inconcludente. Per la verifica dopo login occorrono evidenze frontend autorizzate.
