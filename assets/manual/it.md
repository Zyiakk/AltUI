## Informazioni su AltUI {#about}

AltUI è un'alternativa al guardaroba e alle schermate dell'aspetto di The Killing Antidote: un solo pannello per tutto.

### In breve
- Le schermate del gioco continuano a funzionare.
- Si apre ovunque in un livello con B, senza andare al guardaroba o allo specchio.
- Il pannello si apre sulla scheda in cui era stato lasciato. Le schede che non usi si possono disattivare in Opzioni › Schede. Una scheda disattivata non costa nulla; ciò che hai impostato lì continua a funzionare.

### Cosa contiene
- Ogni oggetto del gioco e di tutte le mod installate, ordinato in una lista per slot, con ricerca, filtri, preferiti e opzione per nascondere.
- Capelli, trucco, corpo, viso, pose, armi e outfit e look salvati.
- I ragdoll: copie di Jodi, zombie e persone da piazzare e mettere in posa.
- La velocità di camminata e di corsa di Jodi.
- Una scheda Inventario sposta gli oggetti tra lo zaino di Jodi e la Scatola dei Super Oggetti.
- I look diventano compagni e PNG che camminano e combattono con lei.

## Installazione e aggiornamenti {#install}

AltUI.pak contiene l'intera mod e va in TheKillingAntidote/Mods/.

### Installazione
Un altro file la avvia:
- il Blueprint Loader (una piccola mod separata): TKA_BlueprintLoader.pak in TheKillingAntidote/Content/Paks/~mods/, oppure
- l'hook di AltUI: AltUI_Hook_P.pak nella stessa cartella ~mods/.
- Ne basta uno; funzionano anche entrambi insieme.
- Con il solo AltUI.pak, B non fa nulla.

### Aggiornamenti
- Di solito un aggiornamento sostituisce solo AltUI.pak.
- Il changelog dice quando cambia anche l'hook; un hook vecchio non deve restare in ~mods/.

### Avviso sulla versione del gioco
- Dopo un aggiornamento del gioco, o con una mod che sostituisce tabelle del gioco, AltUI può trovarsi davanti un gioco per cui non è stata fatta. Allora mostra un avviso prima di fare qualsiasi cosa.
- "Continua comunque (a mio rischio)" viene ricordato per questa versione del gioco.
- "AltUI spenta per ora" chiede di nuovo nel livello successivo.

### Rimuovere AltUI
Elimina i file che hai copiato:
- TheKillingAntidote/Mods/AltUI.pak
- TheKillingAntidote/Content/Paks/~mods/AltUI_Hook_P.pak – se usi l'hook
- TheKillingAntidote/Content/Paks/~mods/TKA_BlueprintLoader.pak – solo se nessun'altra mod ne ha bisogno

AltUI tiene i suoi dati nella cartella dei salvataggi del gioco, su Windows %LOCALAPPDATA%\TheKillingAntidote\Saved\SaveGames. Per rimuovere tutto, elimina lì anche questi:
- AltUI.sav – impostazioni e scelte
- AltUI_Looks.sav – look salvati
- AltUI_Faces.sav – visi salvati
- AltUI_Names.sav – i tuoi nomi
- AltUI_Ragdolls.sav – scene e pose dei ragdoll
- AltUI_Followers.sav – compagni e PNG
- AltUI_Drawers.sav – cassetti dei vestiti
- AltUI_SlotOverrides.sav – capi spostati in un altro slot
- AltUI_BodyPresets.sav – preset del corpo
- AltUI_ModPresets_<mod>.sav – preset delle impostazioni di una mod (scheda Mod), un file per mod
- AltUI_Props.sav – oggetti piazzati e scene di oggetti
- AltUI_ObjCache.sav – gli oggetti trovati dalla ricerca nelle mod
- AltUI_ModScan.sav – da quale mod viene ogni capo; si riscrive da solo
- AltUI_Log.sav, BPLoader_Log.sav – solo dalle build di test
- la cartella AltUI – foto di look, visi, aspetto, preset del corpo e delle mod, le tue immagini di sfondo e dei pulsanti
- la cartella WeaponIcons – immagini delle armi
- la cartella ObjectIcons – immagini degli oggetti

Vestiti, outfit, trucco e capelli sono salvati nei file di salvataggio del gioco e restano.

## Controlli {#controls}

Tasti e mouse nel pannello, intorno a Jodi e mentre giochi.

### Pannello
- B apre e chiude il pannello (un altro tasto in Opzioni › Controlli); Esc lo chiude.
- Il clic sinistro seleziona, indossa o applica; il clic destro apre il menu contestuale di un riquadro, di una riga o di una scheda.
- La rotellina del mouse scorre; la velocità di scorrimento si imposta in Opzioni › Controlli.
- Annulla e Ripeti (cinque passi) sono nella barra di stato in basso.
- Tieni premuto 4 per il menu rapido (vedi "Menu rapido").

### Telecamera e Jodi
- Mentre il pannello è aperto Jodi non può camminare.
- Trascina sullo sfondo per ruotare la telecamera.
- Clicca su Jodi e trascina per girarla; si rigira quando il pannello si chiude.
- + e − cambiano la distanza della telecamera a passi del 5 %, la rotellina sopra Jodi a passi del 4 %.

### Mentre giochi
- Col pannello chiuso, la rotellina avvicina o allontana la telecamera da Jodi.
- Con la voce del menu rapido "Altezza telecamera (rotellina)" invece sposta la telecamera in su o in giù (clic sinistro o Esc lo termina).
- Mirando resta la vista del gioco. Distanza e altezza vengono mantenute.

### Pulsanti rotondi
I pulsanti rotondi sopra + e −:
- Una telecamera libera: il mouse ruota, W A S D e Q E muovono, Shift è più veloce, la rotellina imposta la velocità, Esc torna indietro.
- La modalità fotografica del gioco (Esc torna indietro).
- La modalità ragdoll (vedi "Modalità ragdoll").
- Quello più in alto (la lampadina) è la luce della telecamera: illumina ciò che la telecamera vede, accanto al pannello, con la telecamera libera e in modalità fotografica.
- Un clic sulla lampadina apre un piccolo menu: sì / no, il colore della luce (tavolozza) e un cursore per la luminosità.
- La luce schiarisce soltanto (niente riflessi, nessun fascio nella nebbia). È spenta mentre giochi e torna come l'hai lasciata quando il pannello si riapre.
- L'anello in cima al menu (con una spunta quando è attivo) tiene la luce accesa mentre giochi a pannello chiuso: la stessa luce, che segue la telecamera del gioco.

### Menù principale
- Nel menù principale, B apre un piccolo menu: le tre scene del menu e la scena di caricamento, la telecamera successiva e l'opzione per nascondere il menu e i testi del gioco (Esc li riporta).

## Vestiti {#clothes}

Gli slot sono a sinistra, gli oggetti dello slot scelto a destra.

### Indossare e trovare
- Clicca un oggetto per indossarlo, clicca un oggetto indossato per toglierlo.
- I gruppi sopra la lista filtrano per mod o gruppo; "..." chiude le righe dei gruppi.
- Un campo di ricerca restringe i gruppi; la ricerca sopra la lista trova gli oggetti per nome, mod o gruppo.
- La ricerca trova anche una mod dal nome del suo pak, qui e in ogni altra scheda.
- Filtri: solo posseduti, solo preferiti, solo vanilla, solo indossati.
- I tooltip mostrano da quale mod viene un oggetto.

### Menu contestuale
- Clic destro su un oggetto: preferito, tieni addosso, nascondi, colore tramite la tavolozza del gioco, ripristina colore, metti nello zaino, segna come posseduto, rinomina, solo questo gruppo, mostra contenuto della mod, mostra nella scheda.
- «Segna come posseduto» (solo su capi e acconciature che Jodi non ha ancora) li mette per sempre nel guardaroba o tra le acconciature del gioco, anche allo specchio; il gioco non può annullarlo.
- Danni: da 0 a 100 %, dal vivo su un capo indossato; su qualsiasi altro capo vengono conservati finché non lo si indossa. I capi indossati senza texture di danno non hanno il cursore.

### Tieni addosso
- Un capo segnato che hai indossato tu resta addosso quando indossi un look o un outfit.
- Il look allora esclude i capi dello stesso slot (o di uno slot che non ci va d'accordo) e li nomina nell'avviso.
- Un capo indossato da un look o da un outfit non resta al cambio successivo, anche se è segnato: provare outfit non accumula mai capi.
- Il riquadro mostra "tenuto addosso". Annulla ripristina esattamente lo stato precedente.

### Codici colore
- Sotto la tavolozza dei colori del gioco un campo mostra il colore come #RRGGBB; scrivi un codice e premi Invio per impostarlo.
- "Memorizza" conserva il colore in AltUI, "Usa" lo mette su un altro capo o slot.

### Cassetti
Le tue raccolte di vestiti, in una barra sopra la lista.
- "Predefinito" mostra tutto; "+" crea un nuovo cassetto ("Cassetto 1", "Cassetto 2" …).
- Un cassetto mostra la stessa pagina (slot, gruppi, ricerca, filtri, preferiti) solo con i suoi capi, e gli slot contano solo quelli.
- Clic destro su un oggetto › "Cassetto ›" apre la lista dei cassetti accanto al menu: un segno di spunta indica che il capo è dentro, un clic lo mette dentro o lo toglie, "+ Nuovo cassetto" ne crea uno con il capo dentro.
- Un capo può stare in un numero qualsiasi di cassetti; dentro un cassetto il menu ha anche "Togli da questo cassetto".
- Clic destro su un cassetto: rinomina (Invio conferma il nome, Esc annulla), sposta a sinistra / destra, elimina (chiede prima; i capi restano).
- Il cassetto mostrato viene mantenuto dopo un riavvio.

### Un altro slot per un capo
- Clic destro su un capo › "Slot ›" lo sposta in un altro slot, per esempio quando una mod ha classificato una giacca come camicia. Il capo compare allora nella lista di quello slot.
- "Indossalo anche in questo slot" (per capo, inizialmente disattivato): il capo viene indossato anche lì e prende il posto di ciò che sta in quello slot, non di ciò che sta nel suo slot originale. Senza la spunta compare solo nella lista e si indossa come prima.
- "Slot originale" lo riporta indietro; il tooltip indica lo slot originale.
- Vale per Jodi, i look e i compagni. Il guardaroba dello specchio del gioco continua a ordinare secondo lo slot originale.

## Outfit {#outfits}

Gli outfit salvati del gioco, gli stessi che usano il guardaroba e lo specchio.

### Salvare e indossare
- Il riquadro "+" salva ciò che Jodi indossa ora come nuovo outfit.
- Clicca un outfit per indossarlo.
- Un outfit senza un nome proprio è mostrato come "Outfit" con la sua posizione nella lista.
- La dimensione dei riquadri e quanti capi mostra un riquadro si impostano in Opzioni › Riquadri.

### Menu contestuale
- Clic destro: indossa, mostra contenuto, aggiungi al menu rapido o togli, rinomina, sposta a sinistra / destra / all'inizio / alla fine, elimina.
- "Aggiorna con ciò che indossa": l'outfit prende ciò che Jodi indossa ora, nei colori attuali; nome, posizione, voce nel menu rapido e tasto proprio restano.

### Colori
- Un outfit salvato qui conserva ogni slot colore dei suoi capi, come li ha colorati AltUI.
- Il gioco stesso conserva un solo colore per capo; un outfit salvato allo specchio ha solo quello.

### Condividere
- Clic destro → "Esporta (condividi)…" lo mostra come testo: Ctrl+A, Ctrl+C e invialo.
- "Importa…" in basso a destra: incolla con Ctrl+V; "Verifica" elenca cosa contiene e quali mod mancano (ciò che è già salvato qui identico viene escluso).
- Poi importa tutto o senza i capi mancanti.
- Le foto non vengono condivise: fanne una nuova con "Aggiorna".

## Look {#looks}

Un look è tutto insieme: vestiti con i loro colori, acconciatura e colore dei capelli, trucco, occhi, pelle, mutazione, cursori del corpo, mod del corpo e viso.

### Salvare e applicare
- Il riquadro "+" salva il look attuale con una foto a figura intera: frontale, o con la telecamera libera (portala dove vuoi e clicca per scattare la foto; Esc: invece la foto frontale).
- Clicca un look per applicarlo.
- Opzioni › Generale, "I look conservano i danni dei loro capi" (disattivato di default): un look salvato o aggiornato con questa opzione attiva conserva anche quanto è danneggiato ogni capo indossato. Indossare un look del genere reimposta quei danni - il gioco conserva i danni per capo, quindi il capo li ha anche fuori dal look; Annulla riporta i danni precedenti. Il suo tooltip dice "con danni". Un look salvato senza (o prima che esistesse questa opzione) mette i suoi capi intatti.
- Opzioni › Generale, "I danni ai vestiti restano tra i livelli" (disattivato di default): il gioco inizia un nuovo livello con i vestiti intatti; con questa opzione attiva, lì tornano i danni che avevano per ultimi i capi di Jodi, e la figura nel menù principale e nella scena di caricamento mostra i danni di ciò che indossa. Un salvataggio caricato conserva i propri danni.

### Ordinamento
- "Ordina: …" in basso a destra nella scheda Look (clic sinistro o destro) apre un menu con sette ordini: Personalizzato, Nome A–Z, Nome Z–A, Più recenti prima, Meno recenti prima, Modificati di recente, Modificati meno di recente. Quello attivo è segnato con ">".
- Personalizzato mantiene il tuo ordine, quello che ottieni con "Sposta". Sposta è offerto solo in Personalizzato; negli altri ordini la posizione segue l'ordinamento.
- Le date vengono salvate da questa versione in poi. I look salvati prima non ne hanno: negli ordini per data contano come i più vecchi e non mostrano alcuna data nel tooltip.
- Passa il mouse su un look per vedere quando è stato creato e modificato l'ultima volta ("Creato … · Modificato …"). Rinominare non cambia la data; "Aggiorna" sì. Un look importato conta come nuovo.
- Il menu rapido elenca i look nello stesso ordine.

### Menu contestuale
- Clic destro: mostra contenuto, rinomina, aggiorna (foto frontale, con la telecamera libera o tenendo la foto), sposta, elimina, aggiungi al menu rapido o togli.
- "Mostra contenuto" elenca i valori del corpo nell'ordine della pagina Corpo, con i suoi titoli "Petto" e "Glutei e fianchi" sopra angolo e oscillazione.
- Inoltre: "Genera come ragdoll", "Genera come compagno", "Genera come PNG", "Genera come nemico" (vedi "Ragdoll" e "Compagni").

### Copia pulita
- "Copia pulita (senza parti mancanti)" compare solo quando il look contiene capi di una mod non più installata, o righe di trucco / occhi che nessuna tabella ha.
- Crea subito dopo un nuovo look senza quelle voci, con la stessa foto.
- L'originale resta com'è; salvare di nuovo un look non le rimuove mai da solo.

### Condividere
- Clic destro → "Esporta (condividi)…" lo mostra come testo: Ctrl+A, Ctrl+C e invialo.
- "Importa…" in basso a destra: incolla con Ctrl+V; "Verifica" elenca cosa contiene e quali mod mancano (ciò che è già salvato qui identico viene escluso).
- Poi importa tutto o senza i capi mancanti.
- Le foto non vengono condivise: fanne una nuova con "Aggiorna".

## Zaino {#bag}

Ciò che Jodi indossa e ciò che porta con sé.

### Singoli oggetti
- Clicca un oggetto indossato per toglierlo, uno portato con sé per indossarlo.
- Clic destro: indossa o togli, ripara (serve un kit di cucito), togli dallo zaino, di nuovo nel guardaroba.
- Il menu contestuale ha anche il cursore dei danni (vedi "Vestiti").

### Tutto lo zaino
- "Riordina lo zaino" rimuove gli oggetti che non sono indossati e sono anche nel guardaroba.
- "Tutto nello zaino" toglie ogni oggetto indossato e lo mette nello zaino.

## Inventario {#inventory}

Gli oggetti di Jodi e la Scatola dei Super Oggetti, una lista sotto l'altra.

### Liste
- I gruppi filtrano secondo le categorie del gioco (armi, munizioni, accessori per armi, strumenti …).
- Il peso mostra quanto porta Jodi, quanto può portare e di quanto è in sovraccarico.
- "..." sopra una lista la chiude, ↑↓ le dà l'altezza piena (clicca di nuovo: indietro).
- La dimensione dei riquadri di questa scheda si imposta in Opzioni › Riquadri.
- Nelle mappe in cui il gioco non salva mai lo zaino (il poligono di tiro, per esempio) la scheda lo dice: tieni ciò che vuoi nella scatola.

### Spostare oggetti
- Un clic mette un oggetto nella scatola o ne prende uno.
- Clic destro: metà o tutto, usa, dettaglio, scarta, Quick slot 1 o 2, scarica i proiettili, "Accessori…" (apre l'arma nella scheda Armi).
- Il menu contestuale di una pila finisce con "Quantità": un cursore e un campo numerico, e sotto una voce per destinazione con quel numero ("Metti 5 nella scatola", "Prendi 5"). Invio nel campo esegue la prima voce.
- Nel catalogo il numero conta i pezzi e il campo accetta più di quanto arriva il cursore. Le armi e gli oggetti singoli non hanno quantità.
- "Equipaggia armi in automatico" (Opzioni › Generale, attivo di default): un'arma dalla scatola o dal catalogo va in mano a Jodi come nel gioco; se disattivato, tiene ciò che ha in mano.
- Tutto passa per le funzioni del gioco stesso, quindi le regole del gioco restano, sovraccarico compreso.

### Scarta tutto
- "Scarta tutto" mette a terra un oggetto per confezione.
- Da 100 oggetti in su una finestra chiede prima: "Annulla", "Distruggi invece" (gli oggetti spariscono, non cade nulla) o "Scarta comunque": così tanti oggetti con fisica insieme possono far crashare il gioco. Esc annulla.

### Equipaggia sempre in automatico
- "Equipaggia sempre in automatico" (clic destro, anche sugli oggetti del catalogo): dopo ogni caricamento di livello AltUI mette l'oggetto nello zaino di Jodi, creato da zero, fino alla quantità che aveva il riquadro quando l'hai segnato (almeno una confezione). Non toglie mai niente.
- Questi riquadri mostrano una freccia circolare dorata e una cornice dorata. "Smetti di equipaggiare in automatico" lo termina.
- "Ricarica gli oggetti segnati anche in modalità storia" (Opzioni › Generale, attivo di default): se disattivato, AltUI non ricarica nulla nei livelli della storia; i segni restano e l'ufficio e le sfide vanno avanti come prima.
- Un'arma segnata torna com'era quando l'hai segnata (quella portata o quella nella scatola, dal catalogo senza accessori), con il caricatore pieno; un ricambio nello zaino resta.
- Se a un caricamento di livello Jodi la porta con altri accessori, questi vengono ripristinati e i pezzi tolti vanno nello zaino.
- Per una nuova configurazione, smetti di equipaggiare in automatico e segnala di nuovo.

### Tutti gli oggetti
- "Tutti gli oggetti" è disattivato di default (Opzioni › Generale): ogni oggetto del gioco come terza lista con una propria ricerca.
- Un clic mette una confezione nello zaino; clic destro: cinque, o nella scatola.
- "Collezionabili" contiene anche la Mano invisibile del gioco: finché è nello zaino porta a Jodi gli oggetti vicini, uno dopo l'altro, più velocemente con più mani (uno ogni 2,5 s, da sei in su uno ogni 0,1 s).
- "Collezionabili" nello zaino mostra quante ne ha Jodi.

## Acconciatura {#hair}

Tutte le acconciature del gioco e delle mod.

### Scegliere
- Clicca un'acconciatura per indossarla.
- I preferiti stanno in cima, sopra tutte le acconciature.
- Il campo di ricerca sopra i riquadri trova le acconciature per nome mostrato, identificatore, nome della mod e file pak; × lo svuota.

### Colore dei capelli
- "Colore capelli..." apre la tavolozza del gioco.
- "Colori naturali" mostra 14 colori già pronti.

### Menu contestuale
- Clic destro: aggiungi ai / togli dai preferiti, ripristina colore capelli, segna come posseduto, rinomina, mostra contenuto della mod.
- Su un'acconciatura da una mod anche: "Rinomina mod…".

## Pose {#poses}

Ogni animazione d'azione che conoscono il gioco e le tue mod di pose: la lista dietro l'app "ritmo" del telefono.

### Riprodurre
- Clicca una posa per riprodurla; clicca di nuovo o premi "Ferma posa" per fermarla.
- "Ripeti pose: sì" nella barra di stato fa ripartire una posa che finisce da sola, finché Jodi non si muove, il tasto di interazione o "Ferma posa" non la termina, o non viene scelta un'altra posa. Molte mod di pose ripetono comunque le loro pose.
- Un altoparlante nell'angolo di un riquadro indica una posa con un suono.

### Ordinare e trovare
- Le pose sono ordinate per postura (in piedi, seduta, sdraiata) e per capitolo.
- I gruppi filtrano per mod, la ricerca trova i titoli.
- "Misura tutte" riproduce una volta ogni posa che non ha ancora una postura e la classifica; mostra il nome della posa in misurazione. Si trova nel pulsante menu (tre righe) in basso a destra nella barra di stato.

### Menu contestuale
- Clic destro: preferito, nascondi, segna come in piedi / seduta / sdraiata / in movimento, rinomina, aggiungi al menu rapido.
- "Usa da ferma": la posa parte dopo 1,5 s di immobilità e finisce quando Jodi cammina, estrae un'arma o si accovaccia. "Non più da ferma" la disattiva.
- "Disattiva audio" (solo per una posa con un suono): la posa viene riprodotta senza il suo suono, comunque venga avviata; l'altoparlante sul riquadro è barrato. Il gioco sfuma la musica del livello quando parte una posa del genere: una posa senza audio lascia silenzio, non la musica del livello.

### Playlist
- La barra laterale elenca le tue playlist sotto "Playlist"; "+ Nuova" ne crea una. Un clic mostra le sue pose nel suo ordine.
- Clic destro su una posa › "Playlist ›" la mette in una playlist o la toglie (una spunta indica quelle in cui si trova); "+ Nuova playlist" ne crea una con la posa. Una posa può stare in più playlist.
- In una playlist il menu della posa ha anche "Togli da questa playlist", "Prima" e "Dopo".
- Clic destro su una playlist: rinomina, sposta su / giù, elimina (chiede prima; le pose restano).
- "Avvia playlist" riproduce le pose una dopo l'altra, in ciclo, anche col pannello chiuso. "Cambia dopo" imposta quanto dura ogni posa (10–600 s). Una posa che finisce da sola prima lascia subito spazio alla successiva; con "Ripeti pose: sì" si ripete finché non scade il suo tempo.
- Un clic su un riquadro di una playlist la riproduce a partire da quella posa; durante la riproduzione, un clic su un altro dei suoi riquadri salta lì. La playlist finisce con "Ferma playlist", "Ferma posa" o quando Jodi cammina.
- Le pose di una mod non installata restano nella playlist e vengono saltate.

### Pose personalizzate
- Una posa che hai dato a una copia di Jodi nella scheda Ragdoll si può riprodurre su Jodi stessa: nella riga aperta della copia scrivi un nome (senza nome si chiama "Posa", "Posa 2" …) e clicca "usa per Jodi", oppure clic destro su una posa salvata › "Usa per Jodi". La posa viene copiata; da quel momento vive per conto suo nella barra laterale della scheda Pose sotto Postura › Personalizzate (e sotto Tutto).
- Clicca il suo riquadro: Jodi passa gradualmente nella posa e ci resta, con dita, palpebre e sguardo. Un'arma viene riposta, la torcia si spegne. Capelli, vestiti e cursori del corpo continuano a funzionare.
- La posa finisce col tasto di interazione, il tasto di salto, il tasto dell'arma, il tasto della torcia, "Ferma posa", un secondo clic sul riquadro o un'altra posa.
- Clic destro: preferito, nascondi, rinomina, elimina, "Esporta (condividi)…". "Importa…" nella barra di stato legge una posa condivisa.
- Le pose personalizzate animate (da mod di pose o importate come testo) girano in ciclo, nel tempo di gioco: rallentatore e stop del tempo le rallentano. Le loro tessere hanno un piccolo segno di immagine in movimento e il suggerimento dice «animata». Alcune portano oggetti che compaiono nella mano di Jodi e spariscono con la posa.
- Alcune pose animate portano un partner: uno zombie che recita la sua parte della registrazione accanto a Jodi, a tempo con lei, e sparisce alla fine della posa. Non è un nemico: non attacca, non può essere colpito e non conta nella scheda Nemici. Clic destro sulla tessera: «Partner: attivo» / «Partner: disattivo». Se il partner non può essere posizionato, la posa prosegue senza di lui.
- Registra le tue: pulsante menu (tre righe) in basso a destra nella barra di stato › "Avvia registrazione" registra ciò che fa Jodi per la durata impostata lì ("Durata registrazione", 1–60 s; anche a pannello chiuso) e la salva come posa personalizzata animata "Rec 1", "Rec 2"… "Avvia registrazione con zombie" prende come partner lo zombie vivo più vicino entro 3 m. "Ferma registrazione" la termina prima e tiene ciò che è stato registrato. Tutte e tre sono anche nel menu rapido.
- Le pose personalizzate richiedono un corpo convertito per AltUI; su un altro corpo i loro riquadri sono attenuati.

## Armi {#weapons}

Una voce per arma a sinistra, armi da mischia comprese. Per ogni arma si scelgono separatamente il modello, la skin e il suono dello sparo. La scelta viene conservata e rimessa quando l'arma viene raccolta o presa dal contenitore.

### Modelli e skin
- Sopra: i modelli, quelli del gioco e ogni mod di modelli d'arma installata.
- Sotto: le skin, le verniciature del gioco (senza bisogno della bomboletta) e ogni mod di skin installata.
- Se una mod di modello porta le sue versioni delle verniciature del gioco (fatte per il suo modello), compaiono come skin extra accanto a quelle del gioco mentre quel modello è scelto.
- I riquadri dei modelli mostrano ogni modello con la skin scelta.
- La verniciatura propria di un modello funziona solo sul suo modello: su qualsiasi altro l'arma resta com'è, e così il suo riquadro.
- Il riquadro di una mod di skin è attenuato quando la skin non fa nulla sul modello scelto; lo si sa una volta che l'arma è stata in mano a Jodi con quel modello.
- Una verniciatura applicata con la bomboletta nel gioco viene conservata: diventa la skin scelta.

### Suono
- Il suono dello sparo dell'arma stessa ("Originale") e ogni suono di sparo installato fatto per essa.
- Un clic sceglie il suono e lo riproduce; ogni altra arma mantiene il proprio.
- Un silenziatore montato con un suono proprio ha comunque la precedenza.

### Filtri e menu contestuale
- I gruppi in alto filtrano tutte e tre le sezioni insieme.
- Clic destro su un riquadro: preferito, nascondi, solo questa mod.
- Clic destro su un modello da mod: forza le skin su di esso, escludi caricatore, ottica, silenziatore o impugnatura, mostra l'immagine della mod.
- Clic destro su un modello, una skin o un suono da una mod: "Rinomina mod…".

### Immagini
- "Rifai le immagini" nella barra di stato renderizza di nuovo ogni riquadro dell'arma.
- "Mostra immagini oggetti" nella barra di stato mette su ogni riquadro l'immagine dell'oggetto o della mod invece di quella renderizzata.

### Accessori
- Una riga per ogni slot che l'arma accetta (mirino, canna, impugnatura, caricatore), "Nessuno" per primo.
- I pezzi vengono dallo zaino, oppure dal contenitore e in quel caso passano nello zaino.
- Gli accessori vanno solo sulle armi che Jodi porta con sé; l'arma mantiene modello, skin e suono scelti qui.

### Mod di armi
- Le mod di armi e le mod di suoni di sparo vanno prima convertite con weaponpak.pyz; vedi la guida WEAPON_MODS sulla pagina della mod.

## Aspetto {#look}

Pelle, ogni tipo di trucco, occhi e i preset di aspetto del gioco.

### Trucco e occhi
- Clicca una voce per applicarla.
- Clic destro sul trucco: tinta con la tavolozza del gioco, ripristina la tinta.
- Occhi: colore dell'iride e delle ciglia nel menu contestuale.

### Pelle oliata
- "Pelle oliata" sopra le pelli rende la sua pelle lucida, come la pelle bagnata nel gioco (la pelle bagnata del gioco è al 50 %).
- Spuntato = il tuo valore, anche contro la storia; non spuntato = decide di nuovo il gioco.
- Solo su Jodi. Look e preset di aspetto conservano l'impostazione; quelli più vecchi portano "decide il gioco".

### Mutazione
L'aspetto mutato di Jodi dalla storia, a pezzi.
- Colore pelle e bagliore come cursori (spuntato = attivo), vene e occhi come interruttori; "Reset" spegne tutto.
- Il trucco resta visibile sulla pelle scolorita; il tuo colore dell'iride tinge l'occhio mutato.
- "Look della storia" imposta l'aspetto del filmato: il materiale della pelle della storia, ogni riga al massimo; dopo puoi riprendere indietro singole righe. Trucco e cicatrici non sono visibili con esso.
- Mentre la storia muta Jodi stessa, vale l'aspetto della storia.

### Preset
- Il riquadro "+" salva l'aspetto attuale con una foto.
- Clic destro: applica, mostra contenuto, rinomina, aggiorna, sposta, elimina, menu rapido.

### Condividere
- Clic destro su un preset → "Esporta (condividi)…", "Importa…" in basso a destra, come per i look.
- Senza capi mancanti, un'acconciatura, una pelle o una riga di trucco mancante viene esclusa.
- Un testo può mescolare look, outfit, visi e ogni tipo di preset; ogni pagina con "Importa…" li accetta tutti.

## Corpo {#body}

I cursori del petto e della vita del gioco, e altri sulle mod di corpo convertite.

### Corpi
- I gruppi passano dal corpo del gioco a ogni mod di corpo convertita.
- Le mod che sostituiscono il corpo vanno prima convertite con bodypak.pyz; vedi la guida BODY_MODS sulla pagina della mod.

### Cursori
- I cursori del petto e della vita del gioco.
- I corpi convertiti hanno anche cursori di scala delle ossa: scala, dimensione testa, lunghezza collo, spessore collo, seno, vita, glutei e fianchi, cosce, polpacci, braccia, mani, piedi.
- Vengono conservati per corpo; "Reset forma" li riporta indietro.
- Il cursore dei capezzoli funziona solo quando il petto è scoperto.

### Oscillazione
- Petto e glutei e fianchi: l'oscillazione (0 % = solo animazione) regola la fisica del gioco e funziona su ogni corpo.
- Un reggiseno smorza comunque come nel gioco.
- Angolo (solo sui corpi convertiti): l'angolo si vede tanto più quanto meno c'è oscillazione (per niente al 100 %).

### Fianchi e gambe
- Larghezza fianchi e distanza gambe esistono solo sui corpi convertiti.
- La distanza gambe sposta tutta la gamba di lato, in cm per lato.
- Anche la larghezza fianchi allarga le gambe (a 1,3× circa -2 cm le riporta indietro), ma costa un po' di larghezza dei fianchi.

### Testa e collo
- Dimensione testa, lunghezza collo e spessore collo hanno un titolo proprio «Testa e collo», subito sotto Scala.
- Esistono solo sui corpi convertiti.
- La testa mantiene la sua dimensione quando il collo si allunga o si ispessisce.
- 1,0 è neutro.

### Preset
- Sopra i cursori, "+" salva ogni cursore della pagina (quelli del corpo e quelli del petto e della vita del gioco) con una foto come preset del corpo selezionato.
- Metà superiore del "+": foto frontale; metà inferiore: telecamera libera.
- Ogni corpo mostra solo i propri preset. "..." chiude i preset.
- Un clic ne carica uno; clic destro: applica, rinomina, aggiorna, sposta, elimina, menu rapido.
- Dal menu rapido un preset passa prima al suo corpo.

### Condividere
- Clic destro su un preset → "Esporta (condividi)…", "Importa…" in basso a destra, come per i look.
- Un preset va al suo corpo, anche se quel corpo non è qui; compare quando il corpo viene convertito.

## Viso {#face}

L'espressione del viso di Jodi.

### Espressioni
- Cursori per le espressioni del gioco (rilassata, concentrata, sorriso, dolore, spavento, stanca, sofferenza), sguardo e forme della bocca.
- Le espressioni sono miscelate (insieme al massimo 100 %) o sommate.
- Una voce spuntata mantiene il suo valore, anche nelle pose; una non spuntata è lasciata all'animazione del gioco.
- "Fissa tutto" e "Tutto al gioco" cambiano tutte le voci insieme.

### Occhi chiusi
- "Occhi chiusi" (sotto Sguardo) chiude gli occhi, da aperti a del tutto chiusi; il battito di ciglia del gioco continua come prima.
- Solo sui corpi convertiti, come i cursori del corpo. Su qualsiasi altro corpo queste righe sono in grigio; il tooltip spiega perché.
- "Occhio sinistro chiuso" e "Occhio destro chiuso" chiudono un occhio (sinistro / destro di Jodi), per esempio per un occhiolino.
- Ogni occhio si chiude quanto il valore maggiore tra la sua riga e "Occhi chiusi".

### Forma del viso
- 40 cursori in 9 zone: occhi, sopracciglia, fronte, naso, guance, labbra, mento, mascella, orecchie. Ognuno va da −125 a +125; 0 lascia il viso com'è.
- "Reset di questa zona" e "Reset forma del viso" li riportano a 0; "Tutto al gioco" lascia la forma del viso com'è.
- Solo sui corpi convertiti per AltUI con questa versione. Sul corpo standard le righe sono in grigio; su un corpo convertito prima, il tooltip chiede di convertirlo di nuovo.
- La forma del viso resta nei look, nei visi salvati e nel testo condiviso e funziona anche sui compagni.

### Visi salvati
- Il riquadro "+" salva il viso attuale con una foto.
- Clic destro: applica, mostra contenuto, rinomina, aggiorna, sposta, elimina.
- Condividere: clic destro su un viso → "Esporta (condividi)…", "Importa…" in basso a destra, come per i look.

## Reazioni {#reactions}

Come Jodi reagisce a ciò che succede intorno a lei: le voci a sinistra, le impostazioni di quella scelta a destra. La prima voce è "Sguardo", di BenenG47.

### Sguardo
- "Jodi guarda la telecamera" la attiva; di base è spenta.
- Quando la telecamera è davanti a lei, se ne accorge e la guarda con gli occhi, la testa, il collo e un po' la parte alta della schiena; le palpebre seguono gli occhi. Ogni tanto distoglie lo sguardo, sbatte le palpebre e sorride quando si accorge di te e dopo un po' inclina la testa.
- Solo sui corpi convertiti per AltUI; converti di nuovo un corpo per avere i suoi angoli esatti degli occhi. Su qualsiasi altro corpo le righe sono in grigio; il tooltip spiega perché.
- Altre mod possono farle guardare un loro punto (MOD_UI.md).

### Quando guarda
- Un interruttore per situazione: "In gioco (telecamera girata verso di lei)", "Mentre cammina o corre", "Mentre va sullo Scoot", "Mentre vola" (disattivato di default), "Telecamere di AltUI (pannello, telecamera libera, modalità ragdoll)", "Modalità fotografica", "Durante le pose", "Telecamera ravvicinata (prese)".
- Sotto, le impostazioni principali: "Angolo di rilevamento (°)", "Distanza massima (cm)", "Intensità con cui segue lo sguardo (%)", "Ogni tanto distoglie lo sguardo", "Intensità del sorriso (%)", "Inclinazione della testa (°)", "Timida (0) o audace (100)".

### Avanzate
- Le impostazioni fini stanno in sei sezioni, chiuse all'inizio: "Avanzate: situazioni", "Avanzate: occhi", "Avanzate: testa", "Avanzate: palpebre", "Avanzate: vivacità", "Avanzate: reazioni".
- Se su un corpo con le palpebre già socchiuse gli occhi sembrano quasi chiusi quando guarda in basso, abbassa "Le palpebre seguono gli occhi in basso (quota della chiusura)" in "Avanzate: palpebre".
- "Torna ai valori predefiniti", in fondo, riporta tutti i valori della pagina; l'interruttore principale resta com'è.

### Preset e ricerca
- Come nella scheda Mod: preset sopra i campi e in alto una casella di ricerca che trova le impostazioni in tutte le sezioni.
- La scheda si può spostare e nascondere come qualsiasi altra.

## Mod {#mods}

Impostazioni di altre mod che si registrano con AltUI: le loro voci a sinistra, a destra gli interruttori, i cursori, i numeri, le scelte, i colori, i campi di testo, i tasti e i pulsanti di quella scelta. Questa scheda compare solo quando è installata una mod del genere.

### Schede e sezioni
- Una mod può dividere la sua pagina in schede: hanno l'aspetto delle schede in alto e stanno sopra i suoi campi.
- Ciò che sta prima della prima scheda resta visibile in ogni scheda.
- I campi di una scheda e di ogni sezione stanno su una superficie chiara tutta loro, così si vede cosa va insieme.
- Un titolo con una freccia chiude con un clic i campi sotto di esso.
- AltUI ricorda la scheda scelta di ogni pagina e quali sezioni sono chiuse.
- Una mod può tenere ferma la parte alta della sua pagina: quei campi, e con loro le schede, restano dove sono mentre il resto scorre.
- Una mod può dare alla sua pagina un campo di ricerca in alto: scrivi parte del nome di un'impostazione e la pagina mostra le impostazioni corrispondenti di tutte le schede. × o un clic su una scheda termina la ricerca.


### Preset
- Sopra i campi: i preset della pagina. Il riquadro "+" salva le impostazioni attuali con una foto (frontale o con la telecamera libera); un clic applica un preset.
- I preset contengono sempre l'intera pagina, qualunque scheda sia mostrata.
- Clic destro: applica, mostra contenuto, rinomina, aggiorna, sposta, elimina, menu rapido.
- "Mostra contenuto" elenca i valori ciascuno con una casella: vengono applicati solo i valori spuntati, quelli non spuntati restano salvati.
- Anche lì le schede e i titoli della pagina stanno sopra i loro valori, così i campi con lo stesso nome restano distinti.
- Conservati per mod in AltUI_ModPresets_<mod>.sav.
- "..." nella barra sopra i riquadri chiude l'area dei preset di ogni pagina di mod e la riapre.

### Preset forniti da una mod
- Vengono per primi.
- Si possono applicare, rinominare, dotare di una foto tua ("Nuova foto") e spuntarne o togliere la spunta ai valori, ma non modificare né eliminare.
- Si possono nascondere (clic destro "Nascondi"); "Mostra preset nascosti" nella barra sopra i riquadri riporta quelli di questa pagina.

### Condividere
- Clic destro su un preset tuo → "Esporta (condividi)…", "Importa…" in basso a destra, come per i look.
- I preset forniti arrivano con la mod stessa.
- Un preset importato va alla pagina della sua mod, anche se la mod non è installata; compare quando lo è.

## Opzioni {#options}

Le categorie sono a sinistra. Cosa contiene ciascuna:

### Generale
- La lingua e quanta parte dello schermo resta libera per Jodi.
- La biancheria si può togliere; come vengono mostrati gli oggetti che non possiedi.
- L'interruttore del Codex per l'enciclopedia.
- Il catalogo "Tutti gli oggetti" e "Equipaggia armi in automatico" per la scheda Inventario.
- "Nessun avviso" nasconde ogni avviso in basso, sia di AltUI sia del gioco.
- "I vestiti seguono la forma del corpo" (disattivato di default, solo corpi convertiti): il tessuto che oscilla, come gonne e cappotti, resta più vicino a cursori più grandi di petto, fianchi, glutei, cosce e vita invece di entrare nel corpo; oscilla tanto meno quanto più grande è la forma.

### Riquadri
- Dimensione dei riquadri, dimensioni proprie per i riquadri di outfit, look e ragdoll.
- Capi per riquadro outfit, nessun limite sulle liste lunghe.
- Dettagli dei tooltip.
- La dimensione dei riquadri della scheda Inventario.

### Gruppi
- Unire gruppi o mod con lo stesso nome.
- Lunghezza dei nomi dei gruppi, altezza dell'area dei gruppi, ricerca gruppi.
- "Mostra cassetti" (attivo di default): disattivato nasconde la barra dei cassetti della scheda Vestiti, e la lista mostra allora tutto. I cassetti restano e si possono comunque riempire con clic destro › "Cassetto ›".
- "Mostra i gruppi" (attivo di default): disattivato nasconde i gruppi, la ricerca gruppi e "..." in Vestiti, Look e Gestione e toglie un filtro di gruppo impostato. La ricerca sopra la lista trova comunque i capi per gruppo e mod.

### Telecamera
- Campo visivo, distanza, altezza, la telecamera segue lo slot scelto.
- Due interruttori per la telecamera libera (anche nella modalità ragdoll): nessuna collisione (attraversa muri e Jodi) e qualsiasi distanza da Jodi.

### Controlli
- Tasto del pannello, velocità di scorrimento, altezza della telecamera col tasto destro del mouse.
- Quanto la rotellina solleva un ragdoll per scatto.

### Movimento
Velocità propria di camminata e corsa di Jodi (dal 50 al 200 %); accovacciarsi e saltare restano come sono. "Ripristina predefiniti" riporta indietro le velocità di camminata, corsa e rallentatore.

- "Salto in ufficio" (disattivato di default) permette a Jodi di saltare e arrampicarsi nel suo ufficio, dove il gioco blocca entrambe le cose; il menu di Esc allora mette in pausa anche lì, come nei livelli.
- "Rallentatore attivo" attiva il rallentatore, "Velocità rallentatore" (dal 5 al 90 %, predefinita 25 %) imposta quanto è lento. La voce del menu rapido "Rallentatore sì / no" fa lo stesso dell'interruttore.

Piedi sul terreno (disattivato di default, solo sui corpi convertiti):
- "I piedi seguono il terreno": i piedi poggiano su gradini e pendii mentre Jodi sta ferma.
- "Ginocchia e mani seguono il terreno": ginocchia e mani poggiano sul pavimento nelle pose a terra.
- Consiglio: lascia attivo il primo, attiva il secondo per le pose. Foot IK di BenenG47.

Stare in piedi e stili di camminata:
- "In piedi" sceglie come sta ferma Jodi: le animazioni del gioco (si guarda intorno, si guarda le unghie, si guarda la gamba, cauta, ferita, in posa) e quelle delle mod idle installate (IdleAltUI_…).
- Le mod di camminata / corsa (WalkAltUI_…) aggiungono voci a "Stile camminata" e "Stile corsa"; quelle righe compaiono solo quando c'è una scelta.
- Una mod di camminata prevale su una mod di corsa o idle scelta contemporaneamente: quel lato funziona normalmente e lo dice sotto la sua riga.

### Volo
- Aspetto di volo: vola tutto il suo corpo (attivo di default). Disattivo: si vola come prima.
- Doppio tocco di Spazio avvia e ferma il volo (disattivo di default: Spazio fa anche saltare, un doppio salto veloce la farebbe decollare).
- Il mouse la guida (attivo di default): il mouse gira e inclina il suo volo. Disattivo: guardare liberamente intorno a lei.
- Morbidezza, da serio a spaghetto (da 0 a 100, 75 di default): quanto liberamente ondeggiano braccia e gambe.
- Inclinazione (da 0 a 150 %, 150 di default): 0 la tiene dritta, 100 è l'inclinazione normale.
- I capelli fluttuano, I vestiti fluttuano (attivi di default).
- Ogni modifica agisce subito, anche mentre vola. Ringraziamenti: BenenG47.

### Mappa
- La minimappa: tre caselle la nascondono con la telecamera libera, in modalità fotografica e in modalità ragdoll (tutte attive di default). Anche "Nascondi / mostra la UI del gioco" nasconde la minimappa.

### Tema
- Ogni colore del pannello e la sua opacità.
- Un'immagine di sfondo (adattamento, allineamento, tonalità, seppia, inversione, opacità propria) e un'immagine per riquadri e schede.
- Schemi di colori salvati con un nome; un tema salvato conserva anche le immagini e le loro impostazioni. Il reset è nella barra di stato.
- Le tue immagini: da Background_1 a Background_30 e da Button_1 a Button_30 (.png, .jpg o .jpeg) nella cartella indicata dalla pagina.
- "Mostra anteprime" mostra le immagini stesse sulle loro voci. Clic destro sull'anteprima di un'immagine tua: "Rifai anteprima".

### Conflitti di slot
- Libera le coppie di slot del gioco (per esempio reggiseno e camicia) per poterli indossare entrambi.
- "Più capi in uno slot": uno slot attivato tiene i suoi capi quando se ne indossa un altro (per esempio calzettoni sopra i collant), per Jodi, i compagni e i look.

### Schede
- Testo, icone o entrambi nella barra delle schede; disattivare schede.
- Clic destro su una scheda nella barra per spostarla; "Ordine schede" ripristina l'ordine predefinito.
- "Prova a stare su una riga": le etichette diventano più piccole e poi più corte, così la barra sta su una riga dove possibile.

## Gestione {#manage}

Nomi visualizzati, le mod in uso e la condivisione di molte cose in una volta.

### Nomi
I tuoi nomi visualizzati per mod, gruppi, vestiti, acconciature, pelli, trucco, pose e preset di aspetto.
- I nomi vengono usati ovunque nel pannello e trovati dalla ricerca; l'identificatore originale resta ricercabile e compare nel tooltip.
- I gruppi e una ricerca filtrano la lista; "solo mod" nasconde le voci del gioco; ↺ torna al nome predefinito.
- Le mod di armi sono elencate con le altre mod.
- Con altui_names.pyz i nomi si possono esportare in un file di testo e reimportare.
- "Rileggi le mod" (accanto alla ricerca) rilegge da capo quale capo viene da quale mod. AltUI conserva questa informazione tra un avvio e l'altro e nota da sola le mod cambiate; il link serve per quando non lo fa.

### Utilizzo
"Utilizzo" mostra quali mod sono in uso in questo momento.
- Per mod: i capi in uso e dove si trovano (Jodi ora, outfit, look, preset, preferiti, compagni, scene ragdoll, stare in piedi, armi, scene e posizioni di oggetti, cassetti dei vestiti).
- Anche le scene di oggetti e le posizioni di oggetti salvate contano come utilizzo (modelli dalle mod).
- I capi che sono solo nel guardaroba non contano come in uso.
- Le mod non usate sono elencate sotto in grigio, come le mod il cui utilizzo AltUI non può rilevare (mappe, mod di script). "Mostra contenuto" apre ognuna di esse.
- Ogni mod è un riquadro col suo nome mostrato e il suo file pak; le posizioni di un capo sono riassunte per tipo (es. "Outfit 4–6, 8").
- La lista viene raccolta quando apri "Utilizzo"; altrove il numero a sinistra è quello dell'ultima volta (nessuno prima della prima volta).

### Condividi
"Condividi" mette su una pagina ogni look, outfit, viso, preset di aspetto, preset del corpo e preset di mod tuo.
- Raggruppati per tipo ("tutti" / "nessuno" per tipo), con accanto il corpo o la mod.
- Spuntali, poi "Esporta (n)…" in basso a destra dà tutti quelli spuntati come un unico testo; "Importa…" accanto legge un testo del genere.
- Le spunte restano solo finché la pagina è aperta.
- I preset delle mod non installate in questo momento non sono elencati.
- Anche le pose personalizzate (Pose › Personalizzate) sono elencate.
- Script: un testo che inizia con "altui script 1" è un piccolo script (un comando per riga) che AltUI esegue una volta. Incollalo in "Importa…" come un export: "Verifica" mostra cosa cambierebbe, quali mod mancano e quali righe sono errate; poi "Esegui tutto" o "Senza capi mancanti".
- clothSlotMove <piece> <slot> [worn] sposta un capo in un altro slot (con "worn" viene anche indossato lì), clothSlotReset <piece> lo riporta indietro: ciò che fa "Slot ›" nel menu di un capo, per molti capi insieme.
- "Assegnazioni degli slot" in fondo a questa pagina elenca i capi che hai spostato, per mod. "Esporta come script…" li dà come script del genere da condividere (il tuo riordino di un pacchetto di vestiti, per esempio), "Script inverso…" lo script che lo annulla. Nessuna spunta significa tutti.
- Tutti i comandi: SCRIPTS.md sulla pagina GitHub di AltUI.

## Ragdoll {#ragdolls}

Figure con fisica da piazzare nel livello e mettere in posa: copie di Jodi, zombie e persone.

### Generare
- "+ Genera una copia di Jodi" mette una copia davanti a lei, in piedi e congelata nella sua posa attuale, con tutto ciò che indossa.
- Un look diventa una figura con "Genera come ragdoll" nel suo menu contestuale.
- "Zombie e persone": un riquadro con immagine per ogni tipo di zombie, più l'infermiera e un sopravvissuto. Un clic lo genera; i link sotto un riquadro generano le sue varianti.
- Anche il mercenario è un tipo di figura; tiene il fucile in mano.

### Righe delle figure
- Ogni figura ha una riga: attiva (fisica, cade e si può lanciare) o congelata (mantiene la posa), "articolazioni ›", blocca tutto, libera tutto, rimuovi.
- In basso a destra nella barra di stato: "Rimuovi tutti" (rimuove ogni figura) e "Sfere articolazioni: sì/no".

### Articolazioni
- "articolazioni ›" apre le 17 articolazioni della figura, ognuna con due interruttori: bloccato/libero e mobile/fisso.
- Un'articolazione bloccata resta rigida mentre la figura è attiva; una mobile si può mettere in posa sulla figura congelata.
- Le sfere delle articolazioni mostrano dove puoi afferrare: grigia, rossa = bloccata, verde = mobile, blu = ancorata.
- Quelle nascoste traspaiono pallide attraverso il corpo; un clic su una sfera afferra esattamente quell'articolazione.
- Si vedono solo in questa scheda e nella modalità ragdoll.

### Pose e scene
- Pose (nella riga aperta): un nome e "salva posa" conservano la posizione delle parti del corpo e quali articolazioni sono bloccate o mobili.
- "usa per Jodi" accanto (solo copie di Jodi) mette la posa della figura in Pose › Personalizzate, per riprodurla su Jodi stessa; una posa salvata ha "Usa per Jodi" nel suo menu del clic destro.
- Una posa si carica su ogni figura dello stesso tipo, in ogni livello: clic carica, clic destro: carica / elimina. La figura si congela e sta in piedi sul pavimento.
- Scene: "Salva scena come" conserva ogni figura del livello con look, posizione, posa e articolazioni; lo stesso nome nello stesso livello sovrascrive.
- Vengono mostrate solo le scene del livello attuale. Un clic carica una scena e sostituisce le figure presenti; clic destro: carica / elimina.

### Attaccabile
- "Rendi attaccabile" (copie di Jodi, copie di PNG e mercenari): gli zombie attaccano il ragdoll come una figura; la sua intestazione mostra allora "· attaccabile".
- Ogni colpo spinge la parte del corpo più vicina allo zombie; un ragdoll congelato torna nella sua posa circa un secondo dopo l'ultimo colpo.
- I ragdoll non muoiono. Lo stato viene salvato con la scena.

### Mouse su una figura
Accanto al pannello e nella modalità ragdoll:
- Trascinare col sinistro una figura congelata la sposta sul pavimento; la rotellina la solleva o la abbassa mentre trascini.
- Trascinare col sinistro una figura attiva afferra la parte del corpo sotto il mouse; lasciala e cade. Nel frattempo la rotellina solleva o abbassa il punto tenuto.
- Un clic destro mentre trascini ancora la parte dove si trova; il resto della figura vi resta appeso. Afferrala di nuovo ed è libera. "sgancia tutto" nella riga della figura le libera tutte.
- Trascinare col destro ruota la figura intorno ai fianchi.

### Mettere in posa col mouse
- Shift + clic sinistro blocca o libera l'articolazione cliccata.
- Shift + clic destro su una figura congelata rende mobile l'articolazione.
- Trascinare col sinistro una parte del corpo sotto un'articolazione mobile sposta allora solo quella parte; resta dove la lasci: è così che si mette in posa una figura.
- Trascinare col destro una parte del corpo sotto un'articolazione mobile di una figura congelata ruota quell'arto intorno all'articolazione: il punto afferrato segue il mouse, mano e dita ruotano con esso.
- Nel frattempo la rotellina torce l'arto intorno al proprio asse.
- Anelli di rotazione: l'arto di una figura congelata toccato per ultimo ha tre anelli colorati sulla sua articolazione. Trascinare col sinistro un anello ruota l'arto solo intorno all'asse di quell'anello; non serve rendere mobile alcuna articolazione; gli anelli ai fianchi ruotano l'intera figura. "Anelli di rotazione: sì/no" sta in basso a destra nella barra di stato.
- La rotazione resta nella posa e viene salvata con pose e scene; i limiti delle articolazioni non valgono finché la figura non diventa attiva.

### Dita e occhi
Figure congelate col corpo di Jodi:
- Da vicino (entro circa 1 m) compaiono piccole sfere sulle articolazioni delle dita e sulle palpebre.
- Trascina col destro una sfera di un dito per ruotare quell'articolazione, la rotellina la torce; trascinare col sinistro piega tutto il dito (tira la punta verso la nocca).
- Trascina col sinistro una sfera di una palpebra per orientare entrambi gli occhi; nel frattempo la rotellina apre e chiude le palpebre (con Shift quando afferri: solo quella palpebra).
- In una figura aperta, "Mano sinistra" e "Mano destra" impostano pose della mano già pronte (aperta, rilassata, pugno, pollice su, pace, indica, tiene, posa base).
- "Occhi: reset" apre le palpebre e guarda dritto davanti.
- Pose e scene salvano dita, palpebre e sguardo.

### Menu rapido
Senza il pannello, il menu rapido attiva o congela le figure:
- "Ragdoll: attiva / congela quello in vista" prende la figura al centro dello schermo.
- "Ragdoll: attivi / congelati" li cambia tutti.

## Modalità ragdoll {#ragmode}

Muove e mette in posa le figure senza il pannello, con la telecamera libera nella stanza.

### Avvio e fine
- Avviala col terzo pulsante rotondo sopra + e − o dal menu rapido.
- Esc o B termina la modalità.

### Telecamera
- W A S D e Q E muovono la telecamera, Shift è più veloce; Shift + rotellina imposta la velocità.
- Trascina sul vuoto per ruotare la telecamera.
- Tieni premuto il tasto centrale del mouse per ruotare la telecamera senza che i bordi dello schermo la fermino; il puntatore torna dov'era.

### Figure
- Il puntatore del mouse resta visibile; su una figura tutto funziona come accanto al pannello (vedi "Ragdoll").

## Nemici {#enemies}

Zombie vivi e ostili di ogni tipo.

### Generare
- Un riquadro genera il suo tipo, i link sotto di esso le sue varianti.
- Compaiono nella direzione della telecamera alla distanza che imposti, tanti quanti dice "Numero", sparsi intorno a quel punto.

### Comportamento
- *Caccia*: vengono subito a cercare Jodi.
- *Agguato*: aspettano finché non vedono o sentono qualcuno (anche i compagni).
- *Passivi*: stanno fermi e niente li sveglia.
- Una modifica vale per ogni nemico generato da AltUI.

### Rimuovere
- *Rimuovi tutti* / *Rimuovi il più vicino* li tolgono di mezzo (niente bottino, niente EXP).
- *Uccidi tutti* li fa morire come nel gioco: i corpi restano fino a *Rimuovi tutti*.

### Viste Genera e Vivi
- Due viste: "Genera" (sopra) e "Vivi (n)".
- "Vivi: n" conta i nemici vivi generati da AltUI; gli zombie del gioco non vengono mai toccati.
- "Vivi (n)": una riga per nemico, le figure generate da un look (con tutto ciò che offre la scheda Compagni) e, sotto di loro, ogni zombie generato da AltUI col suo tipo, la distanza e il comportamento.
- Link per zombie: caccia, agguato, passivo, rimuovi, uccidi.

### Buono a sapersi
- Il gioco salva i nemici vivi nel salvataggio: dopo il caricamento sono zombie del gioco. Rimuovili o uccidili prima di salvare.
- In una sfida, i nemici vivi ti impediscono di vincere (il gioco conta ogni zombie vivo). I filmati li rimuovono.
- Dove non ci sono percorsi (l'ufficio di Jodi, il livello 3, il poligono di tiro) camminano solo dritti verso un bersaglio che vedono.

### Menu rapido
- "Genera: <tipo>" per tipo e variante (con numero, distanza e comportamento attuali).
- "Nemici: rimuovi tutti / uccidi tutti / passivi / attivi".
- Entrambi nella scheda Azioni, anche su tasti propri.

## Navigazione {#navigation}

Il volo, e i letti del livello attuale verso cui teletrasportarsi.

### Vola / Atterra
- Vola: Jodi vola. Muoviti come al solito, Spazio sale, Ctrl scende, Shift è tre volte più veloce; il cursore imposta la velocità. I muri la fermano.
- Atterra la lascia cadere a terra: una caduta dall'alto fa male come nel gioco.
- Anche nel menu rapido, così può avere un tasto proprio (Azioni › Tasti propri).
- Aspetto di volo (Opzioni › Volo, attivo di default): vola tutto il suo corpo: si inclina nel volo, vira nelle curve, si tuffa a testa in giù, braccia e gambe ondeggiano dietro, capelli e vestiti fluttuano, e atterra con peso. Il comportamento è «Jodi's Flight» di BenenG47. Braccia e gambe si muovono sui corpi convertiti per AltUI; sugli altri corpi si inclina comunque, resta sospesa nella sua posa di volo e capelli e vestiti fluttuano.
- Clic destro su «Vola / Atterra»: attivare o disattivare l'aspetto di volo, «Il mouse la guida», il doppio tocco di Spazio e «Capelli e vestiti fluttuano» (il menu mostra lo stato), aggiungere o togliere la voce dal menu rapido, oppure «Altre opzioni...» (apre Opzioni › Volo).
- Voce del menu rapido «Il mouse la guida (in volo)», così può avere un tasto proprio.

### Letti e teletrasporto
- Elenca i letti del livello attuale dove Jodi può salvare, prima i più vicini, col nome della stanza e la distanza.
- Teletrasporto mette Jodi accanto a quel letto, rivolta verso di esso; salva come al solito usando il letto.
- I compagni che la seguono vengono con lei, quelli che aspettano restano.
- Un teletrasporto salta tutto ciò che sta lungo la strada: i passi della storia che il gioco avvia quando Jodi attraversa una zona non avvengono lungo il tragitto, ma solo quando ci entra più tardi.
- L'ufficio di Jodi, il livello 3 e il poligono di tiro non hanno letti del genere.

## Oggetti {#objects}

Metti nel mondo modelli del gioco, armi e modelli dalle mod (es. oggetti di scena delle mod di pose), spostali e salvali come scena.

### Catalogo
- A sinistra, CATALOGO: Tutto, ★ Preferiti, le cartelle del gioco, "Dal livello: …", Armi e Mod (+ apre le singole mod).
- A destra una ricerca e i modelli come riquadri, ordinati per nome; "Mostra altri" ne carica altri. Immagini solo con "Carica" spuntato (inizialmente disattivato): allora AltUI le scatta da sé e le conserva; senza spunta, nessuna immagine viene caricata o scattata.
- Cliccare un riquadro mette il modello sul pavimento davanti a Jodi, fisso. Clic destro: preferito, "Genera con fisica".

### Modelli dalle mod
- AltUI trova i modelli delle mod cercando nelle mod una volta, cartella per cartella (il contatore è mostrato in alto), e conserva il risultato; dopo vengono cercate solo le mod nuove.
- "Cerca di nuovo nelle mod" ricomincia da capo.
- Alcune mod mettono i modelli in cartelle con un nome diverso dal loro pak; "Cerca in tutte le cartelle delle mod" trova anche quelle (il gioco si ferma per circa mezzo minuto).

### Oggetto selezionato
- In basso il blocco "Selezionati": immagine, nome, fisso o con fisica, deseleziona, fisica sì/no, a terra, copia, rimuovi.
- Campi per posizione, rotazione (imbardata, beccheggio, rollio) e dimensione: Invio applica.
- L'oggetto selezionato ha una cornice gialla.
- Luce: «Luce» nel blocco «Selezionato» apre le righe di luce dell'oggetto: «Luce accesa», «Puntiforme» o «Spot» (lo spot illumina verso il basso e ruota con l'oggetto), «Colore», «Luminosità», «Portata» e «Cono» (cursore o numero digitato), «Spostamento» (la luce parte in alto nel modello, dove si trova la lampadina di una lampada; «Azzera spostamento» la riporta) e «Ombre» (l'oggetto stesso allora non ne proietta, così il paralume non nasconde la sua luce). Copie, scene e posizioni mantengono la luce.

### Nel mondo
- MONDO › Nel mondo: una riga per oggetto con seleziona (su quello selezionato: deseleziona), fisica sì/no, copia, rimuovi.
- "Posizioni" apre un blocco: un nome e "Salva posizione" conservano posto, rotazione, dimensione e fisica.
- La posizione compare per ogni oggetto dello stesso modello nello stesso livello: un clic lo mette lì, clic destro: applica / elimina.

### Scene
- MONDO › Scene: un nome e "Salva scena" conservano ogni oggetto del livello; lo stesso nome nello stesso livello sovrascrive.
- Vengono mostrate solo le scene del livello attuale. Un clic carica una scena e sostituisce gli oggetti presenti; clic destro: carica / elimina.
- Un modello mancante (mod non installata) viene saltato e segnalato.
- Gli oggetti appartengono al livello; una scena li riporta.

### Mouse su un oggetto
Accanto al pannello e nella modalità ragdoll:
- Un clic lo seleziona.
- Trascinare col sinistro fa scorrere un oggetto fisso alla sua altezza; un oggetto con fisica viene afferrato, e lasciarlo lo lancia.
- Trascinare col destro lo ruota intorno al suo asse verticale, Shift + trascinamento col destro lo ruota liberamente. Un oggetto con fisica resta fermo nel frattempo e poi ricade.
- Anelli di rotazione: l'oggetto toccato per ultimo ha tre anelli colorati; trascinare col sinistro un anello lo ruota solo intorno a quell'asse. "Anelli di rotazione: sì/no" sta in basso a destra nella barra di stato.
- La rotellina mentre trascini lo solleva o lo abbassa (anche quando è tenuto con fisica); Ctrl + rotellina ne cambia la dimensione.

## Compagni {#followers}

I look come persone nel gioco: un compagno cammina con Jodi, combatte e prende ordini; un PNG resta dov'è e si difende.

### Generare
- Nella scheda Look, clic destro su un look: "Genera come compagno", "Genera come PNG" o "Genera come nemico". La figura compare davanti a Jodi con indosso quel look.
- Ogni figura porta il trucco del suo look e ha una delle voci dei PNG del gioco.
- Una figura creata con AltUI prima della 2.2.0 mostra il trucco di Jodi finché "Cambia look…" non le dà il suo.

### Nemici dai look
- Un nemico dà la caccia a Jodi con una pistola (munizioni infinite) e la ferisce. I tuoi compagni lo combattono.
- La sua riga è nella pagina Nemici sotto "Vivi", con tutto ciò che offre la scheda Compagni (solo nel suo livello): eliminalo lì, o fanne un compagno.

### Jason
- "+ Jason" (in basso a destra nella scheda) aggiunge Jason della storia come compagno, con la sua Glock. Prende ordini, viene con te e viene salvato.
- Combatte solo con la sua Glock: una Glock che gli dai diventa sua, altre armi non le prende.
- Non ha look, vestiti né trucco; quando è a terra non può essere curato: "Rianima" lo riporta in piedi.

### La lista
- La scheda "Compagni" elenca ogni figura col suo stato (segue, aspetta, PNG, inattivo, caduto) e i pulsanti.
- I compagni sono elencati sopra i PNG, con una linea tra i due gruppi. I pulsanti sopra le righe mostrano tutti, solo i compagni o solo i PNG (mantenuto dopo un riavvio).
- "..." chiude e riapre i riquadri della figura (vestiti e zaino); resta chiuso per figura, anche dopo un riavvio.
- Clicca una riga per selezionare la figura.

### Pulsanti
- "Seguimi", "Aspetta qui", "Porta qui", → PNG / → Compagno.
- "Attivo" disattivato toglie una figura dal mondo, con tutto ciò che porta; riattivato, torna davanti a Jodi.
- ∞ con un cuore, "Invulnerabile": la figura non può morire, la sua salute si riempie di nuovo dopo ogni colpo. Mostra comunque le reazioni ai colpi e i suoi vestiti subiscono comunque danni.
- ∞ con cartucce, "Munizioni infinite": la figura continua a ricaricare le sue armi senza bisogno di munizioni nella borsa. Le armi con caricatore lasciano intatte le sue munizioni; il fucile a pompa e il lanciagranate consumano prima ciò che porta.

### Menu dell'ingranaggio
- L'ingranaggio: attaccabile / non attaccabile, rinomina, cambia look, rianima, rimuovi.
- "Attaccabile": gli zombie prendono di mira solo le figure attaccabili, invulnerabili o no. Dopo "Rendi non attaccabile" zombie e mercenari non scelgono la figura come bersaglio; subisce comunque danni (illesa è "Invulnerabile"). L'impostazione viene salvata; le nuove figure sono attaccabili.
- "Cambia look" passa alla scheda Look: clicca il look che la figura deve indossare.
- Una figura non invulnerabile può cadere. Resta nella lista e "Rianima" la riporta con ciò che portava. Le figure non diventano mai zombie.
- "Rimuovi" chiede prima; oggetti e armi della figura vanno nel contenitore, i suoi vestiti nello zaino di Jodi.

### Oggetti
- Lo zaino (a sinistra) e il contenitore (a destra) sono in alto: un clic dà un oggetto alla figura selezionata, un'arma con la sua verniciatura e i suoi accessori.
- Un clic su uno dei riquadri della figura lo rimette nello zaino; clic destro: tutto, o nella scatola.
- "..." sopra una lista la chiude.
- Il menu contestuale di una pila, di Jodi o della figura, ha la riga della quantità come nella scheda Inventario: "Dai 5", "5 di nuovo nello zaino", nella scatola.

### Vestiti
- I vestiti sono veri capi della figura, come per i PNG del gioco: subiscono danni, possono strapparsi e compaiono nell'inventario PNG del gioco, dove puoi anche scambiarli.
- Sotto una figura, i suoi capi sono riquadri (un'icona segna quelli danneggiati): un clic ne toglie uno mettendolo nello zaino di Jodi.
- Clic destro: ripara con un kit di cucito dallo zaino di Jodi, o ripara tutto.
- Nella colonna dello zaino, "Vestiti" elenca i capi di Jodi: un clic ne dà uno alla figura selezionata, che lo indossa (danni e colori vanno con lui).
- Menu dell'ingranaggio "Ripristina outfit (senza kit di cucito)": la figura indossa di nuovo esattamente l'outfit del suo look, ogni capo come nuovo, gratis; i capi persi (strappati, tolti) tornano, gli altri capi finiscono nella sua borsa (compagni, PNG e nemici).
- "Ripristina tutti gli outfit" in basso a destra nella scheda Compagni lo fa per ogni figura di quella scheda.

### Salvataggio e livelli
- AltUI conserva le figure in un suo salvataggio (AltUI_Followers.sav); il salvataggio del gioco non le contiene mai.
- I compagni che seguono vengono in ogni livello e dopo il caricamento.
- I compagni che aspettano e i PNG restano nel loro livello al loro posto.

### Menu rapido
- "Compagno: seguimi / aspetta qui" dà l'ordine al compagno in vista, "Tutti i compagni: seguite / aspettate" a tutti.
- "Tutti i compagni: venite da me" porta ogni compagno attivo nei posti davanti a Jodi, anche uno che aspetta in un altro livello.

### Figura in posa
- Il gruppo del menu rapido "Figura: pose preferite" contiene ognuna delle tue pose preferite come "Figura: <posa>".
- La voce mette nella posa la figura di compagno o PNG in vista (non Jason).
- Allora non cammina né combatte, mantiene la posa anche dopo i colpi e non si gira.
- Se è attaccabile, gli zombie la attaccano, e una figura non invulnerabile può morire: un modo per allestire scene.
- "Figura: ferma posa" la fa alzare; poi segue o aspetta come prima. Un cambio di livello termina la posa.

## Codex {#kodex}

Tre pagine:

- Enciclopedia: le voci dell'archivio sul computer dell'ufficio di Jodi, con immagine e testo. Sono mostrate solo quelle sbloccate dal gioco, oppure tutte con l'interruttore in Opzioni › Generale.
- Password: le serrature a codice del livello attuale, prima le più vicine, con la loro distanza e se sono bloccate. Ogni codice resta nascosto finché non lo clicchi.
- Manuale di AltUI: questo testo.

## TV {#tv}

La TV del livello attuale, dal pannello.

### Quando compare
- Compare solo quando il livello attuale ha una TV (l'ufficio di Jodi), oppure sempre con l'interruttore in Opzioni › Generale.
- Con più TV controlla quella più vicina a Jodi.

### Riproduzione
- Accendi / Spegni funzionano come il tasto E sulla TV.
- La TV legge la sua lista di video la prima volta che viene accesa: fino ad allora la scheda ti chiede di accenderla una volta.
- "Riproduci" accanto a un video lo riproduce; quello in riproduzione è evidenziato.
- Un video avviato prima riprende da dove era stato lasciato, come sulla TV stessa.

### Playlist
- A sinistra: "Tutti i video" e le tue playlist di video; "+ Nuova" ne crea una. Un clic mostra i suoi video nel suo ordine.
- Clic destro su un video › "Playlist ›" lo mette in una playlist o lo toglie; in una playlist il menu ha anche "Togli da questa playlist", "Prima" e "Dopo". Clic destro su una playlist: rinomina, sposta su / giù, elimina.
- "Riproduci" su un video di una playlist fa scorrere alla TV quella playlist da sola: alla fine di un video, e col tasto E, passa al video successivo della playlist. "Riproduci" sotto "Tutti i video" le ridà tutti i video. "Riproduci" avvia sempre il video dall'inizio; spegnere e riaccendere la TV riprende da dove era.
- La riga di stato nomina la playlist. Dopo aver ricaricato il livello la TV scorre tutti i video.

### Salto, ripetizione, volume
- "-60 s", "-20 s", "+20 s" e "+60 s" saltano indietro e avanti nel video in riproduzione.
- "Ripeti titolo: sì" riproduce il video attuale più e più volte invece di passare al successivo.
- Il cursore del volume regola il suono della TV. 100 % è il volume del gioco stesso, arriva fino a 200 %. Viene conservato, e vale anche quando usi la TV col tasto E.

### Video tuoi
- Metti i file .mp4 nella cartella del gioco TheKillingAntidote/Videos/TV/.
- Compaiono dopo aver ricaricato il livello.

## Menu rapido {#quick}

Tieni premuto 4 (un altro tasto in Azioni) e si apre una ruota intorno al mouse. Rilascia su una voce per eseguirla; rilascia al centro per non fare nulla.

### Voci
- Outfit, look, visi, preset di aspetto, pose, schede e impostazioni di altre mod.
- Azioni: telecamera libera, modalità fotografica, modalità ragdoll, una copia di Jodi come ragdoll, passare tutti i ragdoll tra attivi e congelati, attivare / congelare quello in vista, rimuovere tutti i ragdoll, velocità propria sì / no.
- "Rallentatore sì / no".
- "Ferma il tempo / riprendi": tutto si ferma; il pannello e le telecamere continuano a funzionare, anche la telecamera della modalità fotografica del gioco.
- "Nascondi / mostra Jodi" (con vestiti, capelli e arma; torna nel livello successivo).
- "Nascondi / mostra la UI del gioco" spegne e riaccende l'HUD del gioco, come fa la sua modalità fotografica.
- "Pulisci Jodi" toglie il sangue da Jodi, "Asciuga Jodi" le asciuga pelle e capelli. Gli stessi due sono link in basso a sinistra nella scheda Aspetto.
- "+1 Mano invisibile" mette una Mano invisibile nello zaino (vedi Inventario › Tutti gli oggetti).
- Gli ordini per i compagni (vedi "Compagni").

### Altezza della telecamera
- "Altezza telecamera (rotellina)": al centro dello schermo compaiono due frecce, e la rotellina ora sposta la telecamera in su o in giù invece di avvicinarla o allontanarla.
- Un clic sinistro o Esc lo termina. L'altezza viene mantenuta.

### La scheda Azioni
- Aggiungi voci in Azioni, o con un clic destro su un riquadro, una scheda o la voce di una mod ("Aggiungi al menu rapido").
- A sinistra: "Nella ruota" (tasto, opacità, ordine con ↑ ↓ ✕), "Tasti propri", poi "Tutto" e ogni gruppo che ha voci (outfit, look, visi, preset, pose, schede, voci di mod) e una riga per ogni mod con azioni.
- A destra: le voci di quel gruppo con una casella (nella ruota o no) e una ricerca sopra di esse. Ogni gruppo mantiene la sua posizione di scorrimento.
- L'ordine nella ruota è l'ordine nella lista sotto Azioni › Nella ruota.

### Tasti propri
- In Azioni, clic destro su una voce sotto "Disponibili" e premi un tasto: la voce viene allora eseguita con quel tasto, col pannello chiuso, anche con la telecamera libera e nella modalità fotografica del gioco.
- Clicca il tasto di una riga per sceglierne un altro, ✕ lo rimuove.
- Il tasto del pannello, il tasto del menu rapido e un tasto già assegnato vengono rifiutati; un tasto usato anche dal gioco attiva entrambe le cose.

## Per gli autori di mod {#modding}

Come altre mod lavorano con AltUI.

### Mod di vestiti, corpo e armi
- Le mod di vestiti non hanno bisogno di nulla di speciale: AltUI legge le tabelle del gioco e ordina ogni oggetto per slot.
- Le mod che sostituiscono il corpo e le armi si possono convertire con bodypak.pyz e weaponpak.pyz, così se ne possono installare più d'una fianco a fianco.
- Si possono anche costruire per AltUI direttamente nell'Unreal Editor.

### Mod idle
- Un pak che sostituisce l'animazione di Jodi da ferma si può convertire con idlepak.pyz: python3 idlepak.pyz <mod>.pak.
- Il nuovo IdleAltUI_….pak va in Mods/ e compare in Opzioni › Movimento › "In piedi"; l'animazione del gioco resta.
- AltUI deve essere installata: il convertitore costruisce il nuovo pak in parte da AltUI.pak e lo cerca nelle solite cartelle di Steam. Se è altrove, indica il percorso con --altui <percorso di AltUI.pak>.

### Mod di camminata e corsa
- Un pak che sostituisce l'animazione di camminata o di corsa di Jodi si può convertire con walkpak.pyz: python3 walkpak.pyz <mod>.pak.
- Il nuovo WalkAltUI_….pak va in Mods/ e compare in Opzioni › Movimento › "Stile camminata" (e "Stile corsa" se porta una corsa); la camminata del gioco resta.
- walkpak rifiuta un'animazione senza le curve di movimento del gioco (MoveData_Speed, Rotation Speed) e dice quale manca.
- Come idlepak ha bisogno di AltUI.pak (--altui <percorso> se non è nelle solite cartelle di Steam).

### Impostazioni nella scheda Mod
- Le mod possono mostrare le loro impostazioni nella scheda Mod tramite due tabelle di dati e un'interfaccia; MOD_UI.md nel repository dei sorgenti spiega come.
