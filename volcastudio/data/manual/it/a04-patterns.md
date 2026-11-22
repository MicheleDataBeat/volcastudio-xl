# Backup e ripristino dei pattern

Un **banco** è un file con le dieci memorie del Volca e, quando viene da un backup, un'istantanea a
parte del pattern che era in uso. Studio ripristina i pattern nel **formato dei pattern di DataBeat
OS 1.1**. I kit di campioni e le impostazioni globali sono separati dai banchi di pattern.

Sul Volca le tue modifiche cambiano il pattern in uso, e WRITE lo salva in una memoria. Un backup
completo conserva le memorie salvate e anche il pattern in uso, con le modifiche che non hai salvato
con WRITE.

## Fare un backup

Ti servono DataBeat OS sul Volca, un'interfaccia USB-MIDI dal computer al **MIDI IN** del Volca e un
cavo dall'uscita **cuffie** del Volca a un ingresso audio del computer. Scegli un ingresso senza
guadagno automatico, riduzione del rumore o effetti.

1. Desktop App, **02 / Patterns**: **Capture pattern backup…**. Browser App,
   **03 Memory**: scrivi un nome, **Capture backup**, poi **Start capture**.
2. Il Volca smette di suonare e invia i suoi pattern sotto forma di suono. Per circa due minuti non
   toccare i suoi comandi.
3. Studio salva il banco solo quando le dieci memorie e l'istantanea corrente arrivano tutte
   complete. Una registrazione interrotta o danneggiata non salva niente.

Su macOS, la prima volta autorizza l'app a usare il microfono. **Decode
recorded backup…** (Desktop App) o **Decode a recording…** (Browser App) trasforma in un banco la
registrazione completa di un backup fatto in precedenza; non chiede al Volca un backup nuovo.

Un backup contiene solo pattern: niente audio dei campioni, impostazioni globali, song, gesti LIVE o
audio catturato dagli effetti. Un backup può contenere memorie in formati diversi, e Studio
conserva ognuna byte per byte.

## Aprire un banco

Desktop App: **Open bank** (Ctrl+O). Browser App: apri un banco salvato in **Memory**, oppure
**Open a file…**. Studio mostra ogni memoria con il suo formato. Le memorie nel formato DataBeat
OS 1.1 si possono ripristinare. Le memorie di DataBeat OS 1.0 o del firmware XL precedente restano
nel banco così come sono e non vengono ripristinate: prima converti il banco, vedi
[come convertire i pattern](a05-converting-patterns.md).

Studio non sovrascrive mai un file di banco. Un backup nuovo prende un nome che comincia con il
formato del suo contenuto (per esempio `mixed-`), seguito dal nome della sorgente e dall'ora.
Browser App: **Download copy** salva il file di banco da portare su un altro computer.

## Ripristinare le memorie

**Il ripristino sostituisce sul Volca le memorie che selezioni.** Le modifiche fatte sul Volca dopo
quel backup vanno perse. L'audio dei campioni e le impostazioni globali restano come sono.

1. Apri il banco. Desktop App: **Select compatible memories**, oppure spunta le memorie. Browser
   App: spuntale, oppure **All compatible**.
2. Scegli l'uscita collegata a SYNC IN e poi **Restore selected memories…**.
3. Controlla le destinazioni nella finestra di conferma, poi conferma.
4. Dopo **Signals sent**, seleziona sul Volca una memoria ripristinata e ascoltala.

## Ripristinare l'istantanea corrente

L'istantanea del pattern che era in uso finisce in una memoria solo quando ne scegli una. Desktop
App: **Restore current snapshot…**, poi una memoria 1–10. Browser App: **Restore snapshot…** e la
sua destinazione. Dopo, seleziona quella memoria sul Volca: il ripristino cambia la memoria salvata
e lascia com'è il pattern in uso.

## Partire da pattern vuoti

Un azzeramento crea pattern vuoti nel formato DataBeat OS 1.1: niente note e niente motion, ogni step
suona in ogni battuta, Time a zero, niente echi, un colpo per nota, scala cromatica e loop su OFF. I
controlli ordinari tornano ai valori predefiniti Korg.

- Desktop App: inserisci le memorie da svuotare e poi **Reset memories + current
  buffer…**. Studio invia le memorie attraverso SYNC IN, poi azzera via MIDI il pattern in uso,
  quindi prima scegli **Select MIDI output**.
- Browser App: **Create neutral patterns** li prepara offline; ripristinali come qualsiasi banco.
  *Also reset the current edit buffer through MIDI* svuota sul Volca, dopo le memorie, anche il
  pattern in uso, e ne scarta le modifiche non salvate.

## Conservare i segnali di ripristino

Browser App: **Download selected SYRO files…**, oppure **Download snapshot SYRO…** dopo aver scelto
la destinazione dell'istantanea, salva uno ZIP senza riprodurre niente. Sono segnali di dati:
riprodotti in SYNC IN, sostituiscono le memorie a cui sono destinati.
