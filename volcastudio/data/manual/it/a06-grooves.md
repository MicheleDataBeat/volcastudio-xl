# Groove

Un template di groove sposta gli step di una parte un po' in anticipo o in ritardo, con gli stessi
valori −15…+15 che imposti nella
[pagina tIME](b03-predictability-bars-time.md#time-anticipare-o-ritardare-uno-step), e ogni unità
vale 1/32 di step. Studio ha 270 template con un nome, distribuiti su 217 profili di timing: MPC3000,
griglie per strumento ispirate a Dilla, swing analitici dritti, a quintina, a sestina e a settimina,
e due selezioni D'Angelo. Un template contiene valori di timing e nient'altro, e il Volca lo suona
con il suo normale Time, senza nessun effetto in più.

Confronta i template con lo SWING del Volca a 0. Lo swing impostato sul Volca si somma al template,
e se poi modifichi Time sul Volca modifichi il groove.

## Conservare o ripartire da vuoto

- **Preserve** cambia solo i sedici valori di Time delle parti che assegni. Note, campioni,
  Predictability, motion, filtro delle battute, Echo, Ratchet, loop, scale e tutto il resto restano
  come sono. Serve un banco con una copia di ogni memoria che selezioni.
- **Reset + groove** parte da pattern vuoti nel formato DataBeat OS 1.1 e applica i template. Non
  servono né un banco né un backup.

Un pattern Korg passa al formato DataBeat OS 1.1 proprio quando lo salvi con un groove: a parte
questo, cambia solo il suo timing. Una memoria di DataBeat OS 1.0 o del firmware XL
precedente viene rifiutata: i groove non convertono mai i formati, quindi prima
[converti il banco](a05-converting-patterns.md).

## Applicare un groove

Le stesse scelte di template valgono per tutte le memorie che selezioni. Per avere groove diversi in
memorie diverse, ripeti il lavoro con un'altra selezione.

Desktop App, **03 / Grooves**:

1. Apri un banco di pattern per Preserve, oppure spunta Reset + groove.
2. Scegli le memorie: **Clear selection** e poi una o più, oppure **All 10 patterns**.
3. Scegli un template per ogni parte. Per cercare in un elenco di template, scrivici dentro.
4. **3 / Apply templates & save bank…** scrive un banco nuovo. Non viene ancora inviato niente.
5. Scegli l'uscita collegata a SYNC IN, poi **4 / Send saved groove bank to
   Volca…** e conferma le memorie mostrate.

Browser App, **04 Movement**:

1. **Pattern source**: **Stored memories** (spuntale, oppure **All 10
   patterns**), oppure **Current snapshot from the loaded bank** con una
   **Destination memory** 1–10.
2. Scegli **Preserve** o **Reset + groove**, poi un template per ogni parte.
3. **Review change plan** mostra destinazioni e template senza salvare.
4. Inserisci il nome di un banco nuovo e poi **Apply templates & save bank**.
5. **Send saved groove bank to Volca…** e conferma.

**L'invio sostituisce sul Volca le memorie selezionate.** Un banco salvato in precedenza può
sostituire modifiche che hai fatto dopo: prima fanne un backup. Se cambi il piano dopo aver salvato,
l'invio resta disattivato finché non salvi di nuovo.

Quando parti da un banco caricato, la Browser App salva anche una copia completa
`.rollback.vspatterns` del banco che hai aperto, istantanea corrente compresa. Le modifiche fatte sul
Volca dopo il salvataggio di quel banco non ci sono.

## Sfogliare il catalogo

Browser App, **Groove catalogue**: scegli una **Category** o cerca per nome. **Timing profile**
raggruppa i template che danno gli stessi sedici valori. La tabella mostra il valore di ogni step e
lo segna come **measured**, **reconstructed** o **analytic**, con sotto la fonte e il suo timing non
arrotondato. **Use for part** e **Use this template** assegnano il template a una parte; se ti limiti
a sfogliare, non cambia niente.

Fonti dei template: Samples From Mars, Kit Maker e pATCHES. Il catalogo contiene solo i loro valori
di timing, senza nessuno dei loro file audio o MIDI.
