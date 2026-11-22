# Prima di cominciare

VolcaStudio XL prepara kit di campioni, banchi di pattern, template di groove e firmware per il
Korg Volca Sample di prima generazione, e li invia al Volca. Esiste in due edizioni con le stesse
funzioni: la **Desktop App**, in una finestra sul desktop, e la **Browser App**, che si apre in
Google Chrome. Sullo stesso computer le due app condividono librerie, kit, banchi di pattern e
firmware; ognuna tiene le proprie scelte dei dispositivi audio e MIDI. Il Volca Sample 2 non è
supportato.

## Dove si trova cosa

| Attività | Desktop App | Browser App |
| --- | --- | --- |
| Campioni, ascolto, kit | **01 / Samples** | **01 Gathering**, kit salvati in **02 Commons** |
| Backup, ripristino e conversione dei pattern | **02 / Patterns** | **03 Memory** |
| Groove | **03 / Grooves** | **04 Movement** |
| Firmware | **04 / Firmware** | **05 Firmware** |
| Questo manuale | **05 / Manual** | **Guide & manual** |
| Dispositivi audio e MIDI | Campo **Audio output** e menu dei dispositivi | **06 Connections** |

## Cavi

| Che cosa fai | Cavo | Browser App, in Connections |
| --- | --- | --- |
| Inviare campioni, pattern, groove o firmware | Uscita audio del computer → **SYNC IN** del Volca (3,5 mm) | **Transfer output** |
| Fare un backup dei pattern | Uscita **cuffie** del Volca → ingresso audio del computer | **Backup input** |
| Chiedere un backup o azzerare il pattern in uso | Interfaccia USB-MIDI → **MIDI IN** del Volca | **MIDI output** |

La Desktop App ha i suoi menu dei dispositivi: **Audio output** per i preascolti e i trasferimenti,
più un ingresso audio e un'uscita MIDI per i backup. Ogni app ricorda i propri dispositivi per nome.
Se un dispositivo manca, l'app si ferma e ti chiede di scegliere di nuovo, invece di ripiegare su un
altro dispositivo.

Kit, ripristini di pattern, groove e firmware arrivano a SYNC IN come audio. Sono segnali di dati:
non ascoltarli mai da casse o cuffie, e scollega casse e cuffie dall'uscita collegata a SYNC IN.
Prima di un trasferimento, metti in pausa sul computer ogni altra fonte audio e le notifiche, e su
quell'uscita spegni EQ, miglioramenti audio e audio spaziale.

## Controlla ogni trasferimento sul Volca

Il segnale va in una sola direzione, dal computer al Volca. SYNC IN non rimanda indietro niente,
quindi Studio non può sapere quale firmware gira sul Volca né se un trasferimento è arrivato.
**Signals sent** vuol dire che il computer ha finito di riprodurre il trasferimento. Controlla
l'esito sul Volca: i campioni e il loro ordine, le memorie ripristinate, oppure **End** sul display
dopo un aggiornamento del firmware.

Ogni trasferimento che modifica il Volca chiede prima una conferma, e la conferma si apre con Cancel
selezionato. Se annulli, fermi il lavoro che resta, ma non puoi disfare quello che il Volca ha già
ricevuto.

## Firmware e funzioni

I trasferimenti di campioni funzionano sia con il firmware Korg sia con DataBeat OS. Per un backup
dei pattern serve DataBeat OS sul Volca; per ripristinare pattern e inviare groove serve
DataBeat OS 1.1. Studio non contiene firmware: costruisce DataBeat OS 1.1 sul tuo computer, a
partire dall'updater Korg che scarichi tu. Vedi [Installare DataBeat OS 1.1](a07-firmware.md).

Le funzioni proprie del Volca sono descritte nel manuale d'uso Korg, nella
[pagina di download del volca sample sul sito Korg](https://www.korg.com/us/support/download/product/0/370/).
Per quello che DataBeat OS aggiunge o cambia, vedi
[Che cosa cambia DataBeat OS](b01-what-changes.md).
