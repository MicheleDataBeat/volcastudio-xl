# Tornare allo stato di fabbrica

Ci sono due strade per tornare indietro, e puoi usarne una o tutte e due:

- tenere DataBeat OS 1.1 e caricare i **pattern di fabbrica Korg**, ricostruiti da Studio come banco
  DataBeat OS 1.1;
- rimettere il **firmware Korg** sul Volca.

In entrambi i casi, prima fai un [backup dei pattern](a04-patterns.md#fare-un-backup) e conserva l'audio
dei tuoi campioni. Un backup contiene solo i pattern.

## I pattern di fabbrica Korg su DataBeat OS 1.1

DataBeat OS 1.1 non contiene i pattern di fabbrica: se ne carichi uno, ottieni una memoria vuota. Studio
li ricostruisce dal tuo updater Korg 1.42, lo stesso file che usa per costruire DataBeat OS. Studio non
distribuisce dati Korg: i pattern vengono dalla tua copia dell'updater, sul tuo computer.

Il tuo updater Korg 1.42 contiene due set di dieci pattern di fabbrica: il set 1 e il set 2. Ogni set
diventa un banco a sé.

1. Tieni a portata di mano il tuo updater Korg 1.42. Per scaricarlo, vedi
   [installare DataBeat OS 1.1](a07-firmware.md#1-scaricare-lupdater-korg).
2. Desktop App: **02 / Patterns → Convert to DataBeat OS 1.1…**, scegli **Set 1** o **Set 2**, poi
   **Rebuild Korg factory patterns…**. Usa l'updater che hai aggiunto in **04 / Firmware**, e ti chiede
   lo zip così come l'hai scaricato, o il WAV che contiene, solo se non ne hai aggiunto uno. Browser App,
   **03 Memory**: scegli **Set 1** o **Set 2**, poi **Rebuild Korg factory patterns** usa l'updater che
   hai aggiunto in **05 Firmware**, e **From the updater file…** accetta lo zip o il WAV. Finché non scegli
   un set, Studio non ricostruisce niente. Le due app propongono per il nuovo banco un nome che comincia
   con `korg-factory-set-1` o `korg-factory-set-2` e che nessun banco esistente usa. Puoi cambiarlo.
3. Studio converte i dieci pattern di quel set nel formato DataBeat OS 1.1 e li salva in un nuovo banco,
   uno per ciascuna memoria 1–10. Gli altri tuoi banchi restano come sono, e il nuovo banco si apre.
4. Spunta le memorie che vuoi e [ripristinale](a04-patterns.md#ripristinare-le-memorie).
5. Sul Volca seleziona una memoria ripristinata e premi PLAY.

Per avere anche l'altro set, sceglilo e ricostruiscilo.

Ogni pattern di fabbrica conserva esattamente note, suoni, impostazioni delle manopole e motion
registrato, come ogni [pattern Korg](a05-converting-patterns.md#che-cosa-conserva-ogni-pattern). Le
impostazioni di DataBeat OS partono neutre: ogni step suona in ogni battuta, niente echi, un colpo per
nota.

Studio controlla il file con gli stessi checksum che usa per costruire DataBeat OS. Un file diverso viene
rifiutato. Se un pattern del set non si converte esattamente, Studio non salva nessun banco per quel set
ed elenca i motivi.

Un pattern richiama i campioni con il numero del loro slot. I pattern di fabbrica suonano i campioni che
si trovano in quegli slot, qualunque siano: se hai caricato un tuo kit, senti i tuoi campioni. Studio
invia kit a partire da file WAV e non contiene nessun campione Korg.

**Che cosa resta e che cosa si perde:**

- Restano: DataBeat OS 1.1 con tutte le sue funzioni, l'audio dei campioni, le impostazioni globali e
  ogni memoria che il ripristino non sovrascrive.
- Si perdono: i pattern salvati nelle memorie che il ripristino sovrascrive. Puoi riaverli solo da un
  backup.

## Tornare al firmware Korg

**Per tornare a Korg, accendi il Volca con MEMORY + PLAY.** Così si apre la modalità di aggiornamento
forzato del Volca. Usa l'updater Korg originale; non servono firmware intermedi né un reset di fabbrica.

Prima metti da parte un backup completo dei tuoi pattern DataBeat OS, compreso il pattern in uso se ha
modifiche non salvate.

1. In Studio, seleziona **Korg volca sample 1.42**. Se non è nell'elenco dei firmware, aggiungi prima il
   tuo updater ufficiale Korg, zip o WAV.
2. Collega l'uscita audio selezionata direttamente al **SYNC IN** del Volca. Scollega casse e cuffie da
   quell'uscita, ferma ogni altro suono del computer e disattiva le elaborazioni audio. Usa
   un'alimentazione affidabile.
3. Con il Volca spento, tieni premuti **MEMORY + PLAY** e accendilo. Il display mostra
   **UPdt con il punto finale acceso**. Rilascia i due tasti.
4. Conferma in Studio il trasferimento Korg. Non interrompere il segnale e non spegnere il Volca.
   Aspetta **End** sul Volca, poi riavvialo. Per controllare la versione installata, accendilo tenendo
   premuto **REC**.

**Per questo ritorno usa MEMORY + PLAY, anche se Studio mostra FUNC + PLAY.** FUNC + PLAY apre la
modalità di aggiornamento normale, che può rifiutare il vecchio updater Korg con un errore di versione.
Il WAV Korg in sé resta invariato.

Studio può dirti che il segnale è stato inviato; solo **End** sul Volca conferma che l'aggiornamento è
completo.

**Che cosa resta e che cosa si perde:**

- Si perdono: le funzioni che DataBeat OS aggiunge, come le pagine LIVE, Predictability, Echo e Ratchet.
- Sul Volca: cambiare firmware non converte le memorie dei pattern, e il firmware Korg non capisce le
  impostazioni in più di DataBeat OS.
- Restano sul computer: la tua libreria di Studio, i kit e i banchi. Nessuna conversione riporta dal
  formato DataBeat OS 1.1 ai pattern Korg, quindi conserva i backup originali.

Per usare di nuovo DataBeat OS più avanti, [installa DataBeat OS 1.1](a07-firmware.md#3-installare)
come la prima volta.
