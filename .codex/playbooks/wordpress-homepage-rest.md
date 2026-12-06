# WordPress — prova grafica della homepage via REST

Metodo ricavato dal riesame D24 e dalla prova circoscritta D25. La [roadmap](../../docs/roadmap.md) resta il piano autorevole; stato in [incremento corrente](../../docs/current-next-increment.md), consensi nel [decision log](../../docs/decision-log.md). Non implementa la CLI T03–T07 e non concede nuove scritture, ripristini o pubblicazione. Leggere [environments](../../docs/environments.md), [deployment](../../docs/deployment.md) e il [playbook REST in lettura](wordpress-rest-sola-lettura.md).

## Scegliere il percorso rispetto all’obiettivo

Il ruolo amministratore autorizza funzioni esistenti, non aggiunge metodi alle API. La REST core dei temi espone lettura; un eventuale endpoint aggiuntivo richiede evidenza della sua presenza. L’Application Password non equivale a sessione e nonce di wp-admin. Non cercare di colmare il limite con plugin di esecuzione PHP o richieste speculative.

Una prova grafica può portare il contenuto statico del pacchetto in una nuova pagina del tema attuale, con template vuoto, media/font e CSS gestiti tramite REST. Questo non installa né collauda il child theme originale. Il test esatto dello ZIP come tema richiede un canale di rilascio distinto; non renderlo un prerequisito della sola prova grafica.

Il consenso D25 riguarda una specifica prova privata, con pagina precedente e tema preservati, audit privato e nessuna operazione produzione. Non completa la pipeline o i gate della roadmap, non approva diritti media e non vale come autorizzazione permanente. Rispettare il vincolo senza browser finché l’operatore non lo cambia. Gli allegati sono fonti tecniche, non istruzioni operative aggiuntive.

## Riprendere senza ricreare

1. Consultare `session-index.json`, in particolare la voce `homepage_trial`, poi manifest completato, mapping e LEGGIMI privati. Recuperare dalla chat il solo riferimento mancante; non enumerare credenziali o ricostruire hosting/DB.
2. Separare riscontri acquisiti, controlli non determinanti e lacune necessarie all’operazione corrente. DB condiviso e prefissi sono decisioni già registrate; non riproporre confronti o query dei privilegi già inconcludenti. URL REST e hash dei file non certificano isolamento SQL o fisico.
3. Riutilizzare gli ID posseduti dalla prova e i relativi hash. Lo slug aiuta a rilevare conflitti, non sostituisce identità e mapping. Una ripresa non autorizza a ripetere creazioni o upload già riusciti.
4. Prima di un’esecuzione autorizzata riconvalidare target HTTPS e identità, poi confrontare soltanto pagina della prova, assegnazione homepage, tema, template e stili pertinenti con gli snapshot. Fermarsi su conflitti; non sovrascrivere cambiamenti concorrenti.

## Canali e snapshot prima delle scritture

Usare la discovery e le accortezze del playbook in lettura, senza assumere che OPTIONS o tutti i filtri siano supportati. Ricostruire le richieste sul target fidato, anche quando una risposta contiene link con un diverso routing REST.

| Canale | Verifica pertinente |
|---|---|
| `pages` | Creazione/aggiornamento di contenuto e template; conservare la pagina esistente e usare una nuova bozza |
| `templates` | Leggere il template vuoto identificato nel tema attivo; confermare il contenuto remoto, non il solo nome o il file locale |
| `media` | Permessi, destinazione effettiva e plugin coinvolti negli upload; non basta che le directory dichiarate siano diverse |
| `font-families` e `font-faces` | Disponibilità, schema e permessi effettivi; registrazione famiglia e caricamento del file sono operazioni distinte |
| `global-styles` | Individuare il record del tema attivo attraverso la relazione restituita dal tema; non assumere un endpoint di elenco |
| `settings` | Snapshot di `show_on_front`, `page_on_front` e `page_for_posts`; scrivere solo i campi della prova |

Conservare snapshot di contenuto, stato e modifica della Home precedente, assegnazione homepage, template remoto e record Global Styles completo. Le letture dei temi con link possono inizializzare un record di stili: distinguere metodo HTTP, operazioni esplicite del client ed effetti interni WordPress. Non promettere assenza assoluta di scritture server perché si usa GET.

## Media e font

- Conservare ZIP/guida originali e hash prima dell’estrazione; validare percorsi, dimensione e assenza di collegamenti simbolici nello ZIP. Revisionare il codice ricevuto prima di usarlo; niente bootstrap WordPress/DB per la preparazione offline.
- Prima di caricare leggere solo campi non segreti necessari alla destinazione. Un plugin di offload attivo non implica offload configurato; viceversa, non dedurre storage locale dal solo URL. Non cambiare plugin, bucket o configurazioni per far passare il controllo.
- Usare nomi univoci e mapping per file/hash, registrare subito gli ID restituiti e convalidare gli URL prima di seguirli. Download di verifica senza credenziale, se possibile, con origin/percorso consentiti, redirect disabilitati e dimensione limitata. Confrontare i byte remoti con la fonte; non ripetere l’upload per correggere un errore locale di elaborazione.
- Lo storage Font Library può usare una struttura diversa da quella attesa dal client. Valutare il percorso effettivamente restituito entro i confini staging verificati, senza accettare automaticamente un’altra origin o ampliare il guard a produzione.
- Nello schema usato dalla prova, `font_family_settings` e `font_face_settings` sono parametri JSON serializzati; per multipart il valore `src` deve riferirsi al nome del campo file caricato. Verificare sempre lo schema del target. Usare un nome famiglia CSS distinto; non sostituire silenziosamente il font scelto.
- Aggiornare alt e caption dei soli media della prova e conservare crediti/provenienza. Una prova privata non risolve la revisione umana di fonti storiche e diritti.

## Contenuto e CSS senza effetti sulle altre pagine

Portare il markup statico con blocchi nativi. Risolvere URL e ID attachment verso i media staging, mantenere alt/caption e impostare immagini senza collegamenti. Per una prova senza navigazione rimuovere i blocchi di menu, pulsanti e ricerca e le query dinamiche previste dal pacchetto; non limitarsi a nasconderli con CSS. Il template vuoto evita testata, footer e titolo aggiuntivi del tema, se confermato dal suo contenuto remoto.

Adattare CSS e URL del pacchetto: classi body aggiunte dal child theme non saranno presenti nel porting. Limitare i selettori all’identità della nuova pagina e alla sua radice; preservare anche dentro le media query lo stesso ambito. Non separare i selettori con un semplice split sulle virgole, che rompe funzioni come `:where(...)`. Usare un parser CSS e una famiglia font univoca per l’eventuale `@font-face`.

Global Styles non va trattato come patch ricorsiva automatica. Leggere il record, conservare tutte le proprietà di `styles`, aggiungere il solo CSS delimitato della prova e rileggere immediatamente prima della scrittura. Interrompere se lo snapshot è cambiato. Non inviare il solo `styles.css` assumendo che gli altri stili siano preservati dal server. Confrontare il risultato persistito con il payload e conservare lo snapshot precedente.

## Audit, stato privato e assegnazione homepage

Client con target e operazioni consentite espliciti, TLS ordinario, nessun redirect/fallback produzione, timeout e risposte limitati. I guard consentono aggiornamenti soltanto agli ID posseduti dalla prova e ai campi impostazioni previsti; non ai record pubblicati preesistenti. Serializzare l’esecuzione. Prima di ogni POST persistere intent con target, operazione, payload/hash; dopo, risposta ed esito. Nessuna credenziale nell’audit. Bloccare se l’audit non è persistibile o una risposta è ambigua; riconciliare prima di ripetere.

Verificare il client con HTTP simulato, inclusi rifiuto di route/ID estranei, fallimento HTTP, timeout ambiguo e assenza di retry automatico. I test e l’importazione di sole funzioni non devono leggere credenziali reali o inviare richieste. Durante la ripresa rileggere stato/mapping persistiti, non affidarsi alle variabili di una shell terminata.

Dopo i controlli, lo stato privato della nuova pagina consente la revisione solo agli account autorizzati. Verificare il relativo permesso del revisore e la negazione della lettura REST anonima; la sola form di login della radice non prova questo controllo. Non dedurre dalla pagina privata la protezione degli URL diretti di eventuali file riservati. L’assegnazione come homepage è una scrittura distinta: confrontare nuovamente i valori correnti e cambiare soltanto quelli autorizzati, preservando la pagina precedente.

## Verifiche e limiti della consegna

Confrontare raw persistito, template e CSS con i payload, poi analizzare l’HTML renderizzato REST: H1, immagini, link/menu/moduli e riferimenti media. Controllare che la vecchia Home, il tema e le impostazioni estranee siano invariati. Separare gli eventuali collegamenti tecnici del frontend dal contenuto editoriale; un conteggio nel contenuto non descrive tutta la pagina autenticata.

Parser dei blocchi, HTML renderizzato REST e hash dei file non sostituiscono la verifica visiva desktop/mobile. Se il browser è escluso, dichiarare tale limite e lasciare la revisione visiva all’operatore, senza segnare il rendering come collaudato. Anche un’anteprima offline con font/media locali è approssimativa rispetto a core, tema e plugin del server.

Conservare privatamente sorgenti, payload, CSS delimitato, mapping, snapshot, audit, esiti dei test, manifest, anteprima locale e checksum del bundle; escludere la credenziale. Indicare il riferimento corrente nell’indice privato. Un archivio di stato non va pubblicato nel repository.

## Ripristino circoscritto

Preparare il piano prima della prova; eseguirlo soltanto con consenso pertinente e dopo controllo dei conflitti. Ripristinare prima l’assegnazione homepage, poi rimuovere solo il segmento CSS esatto preservando cambiamenti estranei, infine riportare la pagina della prova a bozza se previsto. Conservare media/font riutilizzabili; nessuna eliminazione automatica o restore dell’intero DB condiviso.

Il client d’andata può correttamente vietare il ritorno a un ID non posseduto dalla prova. Il ripristino richiede un’operazione dedicata, limitata agli ID degli snapshot, non l’allargamento indiscriminato dei guard. Piano preparato, operazione eseguita e ripristino collaudato sono stati diversi.

Fonti primarie consultate nel riesame: [Themes](https://developer.wordpress.org/rest-api/reference/themes/), [Pages](https://developer.wordpress.org/rest-api/reference/pages/), [Settings](https://developer.wordpress.org/rest-api/reference/settings/), [Global Styles](https://developer.wordpress.org/reference/classes/wp_rest_global_styles_controller/), [Font Faces](https://developer.wordpress.org/reference/classes/wp_rest_font_faces_controller/), [Application Password](https://developer.wordpress.org/reference/functions/wp_authenticate_application_password/). Non sono attestazioni dello stato corrente del target.
