# Prova locale di riempimento del plastico con DTM

## Scopo e perimetro

Questa prova serve a valutare l'effetto visivo di una superficie 3D nelle fasce bianche attorno al rilievo fotografico del plastico. L'obiettivo concordato è ottenere una copertura continua e credibile per la visualizzazione, non ricostruire con precisione topografica l'intera area. La mesh esistente e la sua texture restano la superficie originale; il riempimento viene disegnato nelle aree esterne selezionate.

Le curve di livello mostrate in una prova precedente non soddisfacevano l'obiettivo: il risultato richiesto è una superficie 3D che riempia le zone bianche. Cartigli, QR e altri elementi stampati devono restare leggibili e scoperti.

## Stato della prova

La prova è disponibile nel viewer locale con il controllo **Superficie 3D DTM — prova locale**. Si apre la vista zenitale con **Vista zenitale**; si può poi ruotare il modello per verificare altezza e raccordi. L'attivazione è soltanto locale e reversibile dal controllo.

La superficie comprende dieci regioni di anteprima, A–J, descritte in `plastico-viewer/public/content/dtm-terrain-test.json`. Le regioni A–C costituiscono il riempimento iniziale; D–J estendono la copertura alle restanti fasce selezionate dell'apron bianco. Le regioni D ed E condividono il bordo con A. Il conteggio della griglia usata per generare la mesh è 5.517 celle da 10 × 10 mm, circa 0,552 m² complessivi; D–J aggiungono circa 0,127 m². Sono stime dell'impronta di anteprima, non una misura geodetica dell'area reale.

La superficie generata ha 9.323 vertici e 16.507 triangoli. Nel viewer attivato il conteggio osservato era 2.016.658 triangoli complessivi. L'estensione ha aggiunto sette aree sicure e allungato i bordi interni di A, B e C di circa 15, 15 e 8 mm per ridurre alcune fessure bianche.

## Origine dei dati e limiti geometrici

Il JSON attribuisce il campione alla **Regione Emilia-Romagna, DTM 5×5, ultima edizione, CC BY 4.0**. Il campione ha celle di 5 m ed è allineato alla scena solo in modo affine e provvisorio, usando tre località riferite manualmente. Non è stato completato un georeferenziamento rigoroso del plastico.

Il campione DTM non copre tutte le zone aggiunte. Per questo la maggior parte delle quote fuori campione è interpolata per continuità visiva. Il bordo della regione A è stato adattato al profilo del margine ricavato dal modello GLB, con una sfumatura scenografica; è un raccordo con il modello, non una conferma delle quote reali. D–J sono riempimenti scenografici e non vanno interpretati come quote misurate dal DTM.

Nelle viste laterali precedenti era evidente uno scarto d'altezza fra alcune parti ricostruite e il plastico. Il raccordo della regione A al profilo del GLB e l'estensione dei bordi interni sono correzioni visive locali. Non dimostrano che le curve o le quote siano geograficamente corrette.

Il colore verde/oliva delle aree nuove è ancora visibilmente diverso dalla texture marrone-verde del plastico originale. L'estensione corrente serve a valutare copertura e continuità complessive; la corrispondenza cromatica resta da migliorare. La prova non copre ogni pixel bianco: lascia liberi marker, QR, cartigli e zone stampate.

## Come sono state preparate le curve e la superficie

Nel repository sono rimasti due artefatti distinti:

- `plastico-viewer/public/content/dtm-contours-preview.svg` contiene tracciati SVG derivati dal DTM per la prima prova delle curve di livello. È una grafica di anteprima; non è il riempimento 3D e non viene usata per generare la mesh attiva.
- `plastico-viewer/public/content/dtm-terrain-test.json` contiene una mesh triangolata per il campione DTM e le successive aree scenografiche. Ogni vertice conserva coordinate locali, quota e coordinate UV; gli indici definiscono i triangoli. `dtm-terrain-test.svg` fornisce la texture usata dalla superficie.

La sequenza ricostruibile dagli artefatti è: partire dal campione DTM a celle di 5 m; trasformare il campione in coordinate locali con un allineamento affine provvisorio basato su tre località riferite a mano; applicare scala e offset verticali registrati nel JSON; preparare tracciati di curve per la prova grafica e una mesh triangolata separata per la prova 3D. Dopo il primo confronto visuale, l'area della mesh è stata estesa in regioni A–J: il profilo GLB è stato usato per raccordare il bordo di A, D/E sono state unite al bordo di A, e le quote fuori campione sono state interpolate. Le regioni sono state tenute fuori dalle aree con marker e testi stampati.

La fase di estensione non è stata prodotta da un generatore parametrico conservato nel repository: le forme A–J, i raccordi e le quote scenografiche sono codificati direttamente nei dati della mesh. Anche se gli SVG e il JSON sono versionati come artefatti locali, non sono inclusi il raster/archivio DTM originale né uno script che rigeneri le curve e la mesh a partire dal download ufficiale. Il JSON non registra l'intervallo altimetrico delle curve né tutti i parametri della loro estrazione. Di conseguenza non si deve presentare questa prova come una pipeline riproducibile di elaborazione GIS. Per rendere il procedimento ripetibile occorrerà conservare separatamente provenienza e identificativo del tile, riferimento di coordinate, punti di controllo con residui, intervallo delle curve e script/parametri di estrazione e triangolazione.

I test presenti verificano struttura, finitezza e indici della mesh, numero di regioni e alcuni vincoli geometrici delle estensioni. Non verificano l'estrazione delle curve dal DTM, la correttezza GIS dell'allineamento o l'accuratezza altimetrica.

## Implementazione e verifiche registrate

- `plastico-viewer/public/content/dtm-terrain-test.json`: vertici, indici, regioni A–J e note sugli adattamenti scenografici.
- `plastico-viewer/public/content/dtm-terrain-test.svg`: texture di anteprima della superficie.
- `plastico-viewer/src/dtmTerrainPreview.ts` e `plastico-viewer/src/main.ts`: caricamento e attivazione del controllo nel viewer locale.
- `plastico-viewer/tests/dtm-terrain-preview.test.mjs`: test mirati della mesh e del comportamento dell'anteprima.

Nel controllo registrato il 30 dicembre 2026, `node --experimental-strip-types --test tests/*.test.mjs` ha superato 51/51 test e `npm run build` è riuscito. Il bundle ha mostrato il consueto avviso Vite sulle dimensioni; non è stato trattato come errore. È stata poi ricaricata la pagina locale, attivata l'anteprima e controllata la vista zenitale con la scena reale: le fasce selezionate risultavano riempite e i cartigli/QR visibili. Questa verifica è visiva e locale, non un collaudo di georeferenziazione o un'approvazione per il rilascio pubblico.

## Passi successivi

1. Rivedere il verde e le variazioni di colore confrontandoli con la texture originale, mantenendo la geometria di copertura ormai estesa.
2. Controllare i raccordi da più angoli, in particolare lungo il bordo alto del plastico e le giunzioni A–D/E.
3. Tenere esplicita la distinzione tra campione DTM misurato e riempimenti interpolati; non descrivere la prova come una ricostruzione topografica precisa.
