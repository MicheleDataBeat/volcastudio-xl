# Kit

Un kit contiene fino a **100 campioni**, entro il budget del Volca di circa **65 secondi**. Studio
salva ogni kit come copie indipendenti dei suoi campioni, nell'ordine degli slot che scegli tu, e lo
invia al Volca.

## Comporre un kit

- **Ordine.** Metti i campioni nell'ordine degli slot. Browser App: **↑ ↓**, **Alt+↑/↓**
  oppure trascinali; **Delete** toglie il campione. Desktop App: i comandi del pannello del kit
  per ordinare e togliere.
- **Budget.** L'indicatore conta gli slot e i secondi dell'audio finale, dopo eventuali cambi di
  intonazione. Oltre 100 campioni o 65 secondi diventa rosso e Studio rifiuta di salvare. Un singolo
  campione più lungo di 65 secondi viene rifiutato.
- **Nome e salvataggio.** Browser App: scrivi un nome per il kit (in minuscolo, per esempio
  `dusty-breaks`) e poi **Save as new kit**. Desktop App: inserisci un nome e poi
  **Save independent kit**; **Ctrl+S** salva.

Studio conserva il kit che stai componendo da una sessione all'altra: la Desktop App riapre la sua
bozza al prossimo avvio e la Browser App tiene il suo workbench. Una bozza rimanda ai file delle tue
librerie; solo un kit salvato contiene copie proprie dell'audio.

## Cambiare intonazione

Il varispeed cambia insieme intonazione e durata, come la velocità di un nastro: un campione alzato
di 12 semitoni suona a velocità doppia e dura la metà.

- Seleziona una o più righe del kit, premi **J** per abbassare o **K** per alzare, scrivi i semitoni
  (0–99) e premi Enter. Zero non cambia niente. Un secondo cambio si somma al totale, che vedi
  accanto al campione (per esempio **−7** o **+12**). Studio non sovrascrive mai i tuoi file
  sorgente.
- **Make ×2 variant** aggiunge una versione un'ottava sopra e lunga la metà, e tiene l'originale.
  Nella Browser App la scorciatoia è **Ctrl+D** (**⌘+D** su Mac).

L'allineamento delle tonalità porta i campioni che scegli sulla nota di un campione di riferimento, a
prescindere dall'ottava, con lo spostamento più vicino tra −6 e +5 semitoni.

- Desktop App: **Align kit keys…**, scegli il riferimento in **Master key**, spunta i campioni da
  spostare e premi **Align selected**.
- Browser App: **Align keys…**, scegli il riferimento in **Master key** e seleziona i campioni da
  spostare; Studio propone gli spostamenti.

Quando la nota scritta nel nome del file e la nota che Studio sente non coincidono, scegli tu
**Filename** o **Measured** per quel campione. I campioni senza una nota chiara restano come sono, a
meno che tu non imposti a mano uno spostamento. Non cambia niente finché non premi
**Accept aligned kit** (Desktop App) o **Accept proposal** (Browser App).

L'allineamento fa coincidere solo la nota: non trasforma un maggiore in minore e non riarmonizza
accordi e melodie. Ascolta il risultato prima di salvare. Sul Volca,
[SCAL](b06-scale-pitch-eg-zones.md#scal-tenere-speed-su-una-scala) fa poi corrispondere SPEED a una
scala costruita sull'intonazione di ciascun campione.

## Inviare un kit

**L'invio cancella tutti i 100 slot dei campioni del Volca prima di caricare il kit.** Un backup dei
pattern non contiene l'audio dei campioni, quindi conserva l'audio di tutto quello che vorrai
ricaricare.

1. Collega a SYNC IN l'uscita per i trasferimenti (vedi
   [Prima di cominciare](a01-before-you-start.md#cavi)).
2. Desktop App: **Send saved kit…**. Browser App: **Send saved kit to Volca…**.
   Studio prepara i segnali e mostra un riepilogo.
3. Conferma: **Clear & send** nella Browser App, la finestra di conferma nella
   Desktop App.
4. Dopo **Signals sent**, controlla sul Volca i campioni e il loro ordine.

**Check signals offline** prepara e controlla tutti i segnali senza aprire un dispositivo audio e
senza inviare niente. Un kit con modifiche non salvate non si può controllare né inviare: prima
salvalo.

## Aprire, archiviare e spostare i kit

- **Apri un kit salvato.** Desktop App: **Open saved kit…** (Ctrl+Shift+O).
  Browser App: **02 Commons**. **Save changes** (Desktop App) o la sostituzione del kit aperto
  (Browser App) mette prima in archivio la versione precedente.
- **Archivia.** **Move to archive…** toglie un kit dall'elenco e lo conserva nell'archivio di
  Studio. Ripristinare una versione archiviata non sovrascrive mai un kit con lo stesso nome.
- **Sposta su un altro computer.** Browser App, **02 Commons**: **Export ZIP** salva un kit byte per
  byte; **Import kit ZIP** crea un kit nuovo a partire dallo ZIP.
- **Conserva i segnali di trasferimento.** Browser App: **Download SYRO files…** e
  **Prepare download** salvano uno ZIP con i WAV di cancellazione e di caricamento. Sono segnali di
  dati: i segnali di cancellazione, riprodotti in SYNC IN, cancellano tutti i 100 slot.
