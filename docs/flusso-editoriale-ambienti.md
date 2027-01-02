# Flusso editoriale tra gli ambienti

Questa guida riassume il processo concordato per lavorare in locale, verificare
su staging e promuovere selettivamente in produzione. La [roadmap](roadmap.md)
resta autorevole. Le evidenze identificative, gli snapshot e le approvazioni
effettive sono custoditi nel registro privato dell’operatore.

## Confini degli ambienti

| Ambiente | Uso | Limite |
|---|---|---|
| Checkout Git | Codice del child, strumenti, test e documentazione | Non è l’installazione WordPress e non contiene le bozze private. |
| WordPress locale | Modifica delle bozze e collaudo del rendering | Database locale verificato, distinto dal checkout. Nessun avvio di servizi o sincronizzazione implicita. |
| Staging protetto | Revisione editoriale e collaudo desktop/mobile | Accesso autenticato. Le scritture richiedono consenso circoscritto. |
| Produzione | Autorità dei contenuti pubblicati | Creazione di una nuova bozza e pubblicazione richiedono consensi distinti. |

Il database remoto condiviso richiede cautela. I prefissi non dimostrano
isolamento dei privilegi SQL. Evitare importazioni, sostituzioni di URL e
ripristini dell’intero database fra ambienti. La verifica SQL resta un’attività
infrastrutturale separata dalle normali operazioni editoriali REST.

## Contenuti e revisioni

1. Identificare la pagina tramite il mapping privato. Acquisire in sola lettura
   contenuto raw, revisione, stato, template, genitore e riferimenti media.
   Conservare uno snapshot cifrato e il suo hash.
2. Confrontare con le bozze locali. Se manca un mapping univoco, predisporre
   una nuova bozza locale autorizzata, preservando i record esistenti.
   Verificare hash e template dopo il salvataggio. Un template ereditato dal
   parent può essere valido anche in assenza del file nel child.
3. Modificare la bozza locale e verificare blocchi Gutenberg, collegamenti,
   accessibilità, resa responsive e media. Registrare la baseline e gli ID per
   ambiente in sede privata.
4. Prima di aggiornare staging, rileggere revisione e hash. In caso di deriva
   fermarsi e confrontare le modifiche concorrenti. Preparare backup e
   ripristino circoscritti. Scrivere solo dopo consenso specifico, poi rileggere
   stato, contenuto e mapping. Riconciliare gli esiti incerti prima di riprovare.
5. Revisionare sullo staging protetto la versione effettiva. Distinguere
   conferma dei testi, fonti storiche, diritti dei singoli media e verifica
   mobile. Un confronto testuale coerente con le copie d’archivio può spiegare
   un hash diverso, per esempio dopo la correzione di un contatto. Non prova
   automaticamente la validità dei diritti o dell’intero markup.

## Promozione T07

Congelare il manifest della revisione approvata con identità e target, hash del
contenuto, commit e versioni del renderer e del tema, media, diritti, metadati,
genitore e collegamenti. Raccogliere inventari aggiornati, risolvere gli ID
per ambiente e verificare collisioni e riferimenti residui. La variazione
della revisione invalida l’approvazione precedente.

I comandi offline documentati nella [guida editoriale](editorial-local.md)
verificano manifest, piano, riscrittura e riconciliazione. Dopo consenso
specifico, la promozione deve creare una nuova bozza in produzione. Verificare
contenuto e rendering della bozza, poi ottenere un consenso separato alla
pubblicazione di quella revisione. Nel perimetro MVP le pagine già pubblicate
restano in sola lettura.

## Temi e DriveHub

Il rilascio del codice segue un percorso distinto dai contenuti. Confrontare
child e parent con la baseline di staging verificata, conservare le
personalizzazioni locali e fare un backup prima di allineare i file. Il child
può essere confrontato con un candidato completo verificato. L’uguaglianza del
solo `style.css` del parent non dimostra l’uguaglianza dell’intero parent.
Conservare il parent ereditato e le personalizzazioni del Site Editor.

DriveHub Free è stato provato per la foto e una singola copia PDF condivisa.
Il video si apre nel lightbox, mentre la miniatura grigia resta aperta.
Riferimenti a moduli e shortcode richiedono mapping per ambiente. Un ID modulo
DriveHub non equivale a un ID allegato WordPress. Non è disponibile
un’integrazione automatica verificata fra questi moduli e la promozione
editoriale. L’adattatore REST è limitato al perimetro staging configurato.
Audio, ricerca temporale, revoca, cache, banda e diritti richiedono verifiche
specifiche.

Per i nuovi contenuti preferire Google Drive tramite DriveHub per immagini e
PDF quando accesso, diritti, resa e prestazioni sono verificati sul target.
Registrare nel mapping privato ambiente, versione, provenienza e diritti.
Verificare il risparmio netto includendo cache, anteprime e banda. Se il
percorso non soddisfa i requisiti, motivare l’uso della Libreria media.
Per PDF riservati non ampliare automaticamente la condivisione. Ogni migrazione
di media esistenti richiede perimetro specifico, backup, verifica dei riferimenti
e audit. Conservare gli originali. La rimozione richiede consenso separato.

## Configurazioni e processi ancora da completare

| Area | Stato e lavoro residuo |
|---|---|
| Sincronizzazione locale | Procedura selettiva definita. Manca un comando completo che importi una revisione verificata, gestisca mapping e conflitti e ripristini la bozza in caso di errore. |
| Staging | Accesso REST verificabile con credenziale privata. Servono consenso per ogni scrittura, backup della pagina e controllo della revisione. Nessun trasferimento automatico autorizzato. |
| Temi | Confrontare anche il filesystem completo del parent e le personalizzazioni DB prima di attestare parità. La prova storica del child non garantisce assenza di deriva futura. |
| DriveHub | Configurazione e asset dell’adattatore vanno verificati sul target. Mancano mapping portabile dei moduli, versionamento dei file e verifica dei diritti. |
| Promozione | Planner e verifiche offline disponibili. Restano esecutore operativo, immagine in evidenza, audit e mapping durevoli, serializzazione per target e collaudo end-to-end. |
| CI/CD | Assessment circoscritto, CI, protezione `main`, configurazione environment e probe staging sono verificati: non ripeterli. Il piano Register.it attuale non prevede SSH/SFTP: dato confermato, non ricontrollare. FTP non cifrato è il canale per file/codice tema su staging e produzione; D93–D94 fissano test locale → PR/CI → dispatch staging → review → approvazione production → stesso ZIP, con lock, preflight, backup, sole differenze, hash e rinomina. I contenuti editoriali usano REST/T07. Per l’esito production consultare il record privato, senza probe duplicati. Implementazione e collaudo del workflow restano aperti; credenziale FTP comune D91, nessuna propagazione manuale D92. |
| Recupero | Definire custodia, frequenza, retention e obiettivi di recupero. Verificare copie cifrate e ripristino isolato per il perimetro interessato. |
| Pilota e misure | Completare revisione dei diritti e del rendering mobile, approvazione del manifest e pubblicazione separata. Raccogliere tempi editoriali reali per T09. |

Per backup e recupero seguire [la procedura](backup-ripristino.md). Conservare
manifest, mapping, dati personali e audit esclusivamente nell’area privata.
Le verifiche locali non attestano configurazione o autorizzazione dei target.
