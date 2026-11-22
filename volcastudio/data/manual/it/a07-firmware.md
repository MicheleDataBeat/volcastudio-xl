# Installare DataBeat OS 1.1

Studio non contiene alcun firmware. Scarichi tu l'updater ufficiale Korg, e da quello Studio costruisce
DataBeat OS 1.1 sul tuo computer, controlla il risultato e tiene tutti e due nel suo elenco dei firmware:

- **DataBeat OS 1.1**, per installare DataBeat OS;
- **Korg volca sample 1.42**, per [tornare al firmware Korg](a08-back-to-factory-state.md#tornare-al-firmware-korg).

**Prima di installare, fai un backup dei pattern.** I pattern di DataBeat OS 1.0 e del firmware XL
precedente non suonano su DataBeat OS 1.1 finché non li converti: vedi
[in che ordine procedere](a05-converting-patterns.md#in-che-ordine-procedere).

## 1. Scaricare l'updater Korg

1. Apri sul sito Korg la
   [pagina di download del volca sample](https://www.korg.com/us/support/download/software/0/370/1475/).
2. Leggi su quella pagina il contratto di licenza software di Korg. Scaricare vuol dire accettarlo.
3. Sotto **System Updater**, scarica la versione **1.42**: `volcasample_updater_1_42.zip` (circa
   3,1 MB). La versione 1.3.0 non si può usare.
4. Lascia lo zip così com'è. Studio accetta lo zip oppure il `volcasample_sys_0142.wav` che contiene.
   Non convertire il WAV, non tagliarlo e non salvarlo di nuovo.

Se la pagina cambia indirizzo, cerca *volca sample System Updater 1.42* nel sito di assistenza Korg.
Studio controlla il file da solo; per controllarlo a mano:

| File | SHA-256 |
| --- | --- |
| `volcasample_updater_1_42.zip` | `f0df310b8bd43b6367dbd0c54ba75e3db53942087e1a4b1ae049f8f08e1731f3` |
| `volcasample_sys_0142.wav` (dentro lo zip) | `8fe4f43c333a753d589a4d7eff7859e8fce7155cf54b889f4848d595721a55a9` |

L'updater Korg resta di Korg, e lo usi sul tuo computer secondo la licenza Korg. Studio contiene solo le
modifiche proprie di DataBeat OS e le istruzioni per applicarle alla tua copia. DataBeat OS non è
ufficiale, non è affiliato a Korg e non è approvato da Korg.

## 2. Aggiungerlo a Studio

Desktop App: **04 / Firmware → Add Korg 1.42 updater…**. Browser App:
**05 Firmware → Choose the Korg 1.42 updater…**.

Studio legge l'updater, costruisce DataBeat OS 1.1 e lo controlla: l'updater e l'immagine costruita
devono corrispondere ai loro checksum noti, altrimenti Studio non salva nulla. Qualsiasi altro file viene
rifiutato. La costruzione dura pochi secondi, funziona offline e non emette alcun suono. Aggiungere di
nuovo lo stesso file non cambia niente. Se **DataBeat OS 1.1** non è nell'elenco, aggiungi l'updater.

## 3. Installare

Usa un'alimentazione affidabile e ferma ogni altro suono del computer, notifiche comprese.

1. Seleziona **DataBeat OS 1.1**.
2. Scegli l'uscita audio collegata direttamente al **SYNC IN** del Volca. Scollega casse e cuffie da
   quell'uscita e disattiva EQ, normalizzazione, crossfade e ogni altra elaborazione.
3. Accendi il Volca tenendo premuti **FUNC + PLAY**. Il display mostra **UPdt**. Rilascia i tasti.
4. Fai clic su **Begin update…** e conferma. Il trasferimento dura circa 40 secondi. Non interromperlo e
   non spegnere il Volca.
5. Aspetta **End** sul Volca, poi spegnilo e riaccendilo. All'accensione il display fa scorrere
   **dAtAbEAt OS**.

**Signals sent** vuol dire che il computer ha finito la riproduzione; solo **End** sul Volca vuol dire che
l'aggiornamento è completo. Studio non riprova da solo, e annullare non può disfare un aggiornamento che
il Volca ha ricevuto in parte.

Non serve installare Korg 1.42 prima di DataBeat OS: Studio usa il file Korg solo per costruire
DataBeat OS. I campioni salvati restano sul Volca.

## Restare su DataBeat OS 1.0

VolcaStudio XL 1.2 costruisce DataBeat OS 1.1 e ripristina i pattern nel suo formato.
**VolcaStudio XL 1.1.0** costruisce DataBeat OS 1.0 dallo stesso updater Korg e resta nella
[pagina di download](https://micheledatabeat.github.io/volcastudio-xl-releases/): tienilo per backup,
ripristini e groove su un Volca con DataBeat OS 1.0. Studio 1.2 apre i banchi di DataBeat OS 1.0 e li
converte, ma non li ripristina sul Volca.
