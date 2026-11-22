# Messaggi e problemi

## Che cosa vogliono dire i messaggi

| Messaggio | Significato |
| --- | --- |
| **Signals sent** | Il computer ha finito di riprodurre il trasferimento. SYNC IN non rimanda indietro nulla: controlla il risultato sul Volca. |
| Dopo **Check signals offline** | Studio ha preparato e controllato tutti i segnali di un kit senza aprire un dispositivo audio e senza inviare nulla. |
| **Stopped while sending** | Il trasferimento si è interrotto prima della fine. Quello che il Volca ha ricevuto prima dell'interruzione resta lì. |
| *Choose the audio output…* | Non hai scelto un'uscita per il trasferimento. Scegli l'uscita collegata a SYNC IN. |
| *… is not connected* | Il dispositivo scelto non c'è. Ricollegalo, aggiorna l'elenco dei dispositivi e sceglilo di nuovo. |
| *No audio outputs found* | Collega l'interfaccia o l'adattatore, poi aggiorna l'elenco dei dispositivi. |
| *MIDI is unavailable* | Collega l'interfaccia USB-MIDI e aggiorna l'elenco. Su Linux deve essere disponibile ALSA MIDI. |
| *The audio input could not be opened* | Autorizza l'app ad accedere al microfono (impostazioni della privacy di macOS e Windows), controlla il cavo, aggiorna l'elenco. |
| *Another operation is in progress* | Le due app insieme fanno un solo trasferimento alla volta. Aspetta, oppure annulla quello in corso. |

## Dopo Stopped while sending

- **Kit:** alcuni slot possono essere stati svuotati o caricati. Controlla il collegamento, poi invia di
  nuovo tutto il kit.
- **Pattern o banco di groove:** guarda sul Volca le memorie che il trasferimento stava sostituendo.
- **Firmware:** non riprovare come faresti con un kit. Segui dall'inizio i
  [passaggi dell'installazione](a07-firmware.md#3-installare), oppure quelli del
  [ritorno a Korg](a08-back-to-factory-state.md#tornare-al-firmware-korg) se era quello il
  trasferimento.

## Problemi frequenti

| Problema | Che cosa fare |
| --- | --- |
| I campioni sul Volca suonano male o mancano | Controlla che il cavo vada a SYNC IN, alza il volume dell'uscita senza arrivare a distorcere, disattiva gli effetti sonori e l'EQ, e invia di nuovo. |
| L'indicatore del kit è rosso | Togli dei campioni, oppure accorciane qualcuno alzandone l'intonazione con **K**. |
| Un backup non salva nulla | Studio salva un backup solo quando tutte e dieci le memorie e l'istantanea corrente arrivano complete. Controlla il cavo dell'uscita cuffie, scegli un ingresso senza guadagno automatico, riduzione del rumore o effetti, e non toccare il Volca per tutta la registrazione. |
| Una memoria non si può ripristinare | È in un formato più vecchio. Prima [converti il banco](a05-converting-patterns.md). |
| Una memoria resta invariata dopo la conversione | È in attesa della scelta di una spaziatura, oppure Studio l'ha rifiutata: il riepilogo della conversione indica motivo, parte e step. |
| L'ascolto esce dalle casse sbagliate | Browser App: scegli l'uscita di Chrome nelle impostazioni audio del computer; **Transfer output** vale solo per i trasferimenti. Desktop App: scegli un'altra uscita in **Audio output**. |
| Una cartella registrata non è disponibile | Ricollega il disco che la contiene e aggiorna, oppure toglila con **Unregister**. |

## Uscite audio

Studio elenca solo le uscite in grado di riprodurre il segnale di trasferimento, con la scelta normale
in cima. Su Linux, finché è disponibile un'uscita condivisa come PipeWire, Studio esclude le uscite che
si prenderebbero la scheda audio in esclusiva, zittendo Chrome o il tuo software musicale. Su Windows la
stessa interfaccia può comparire una volta per ogni sistema audio (MME, DirectSound, WASAPI); scegli di
preferenza la sua riga WASAPI o MME.
