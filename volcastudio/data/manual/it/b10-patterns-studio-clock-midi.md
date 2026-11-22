# Pattern, clock e MIDI

## Il formato dei pattern di DataBeat OS 1.1

DataBeat OS 1.1 memorizza i pattern in un formato suo. Un pattern in un altro formato non suona, non si salva
e non accetta modifiche dalle manopole: convertilo prima con VolcaStudio XL. Le memorie dei pattern del Volca
restano dieci. Se carichi un pattern di fabbrica, ottieni un pattern vuoto.

I pattern convertiti da DataBeat OS 1.0 suonano come prima. Ogni step parte con l'Echo sulla spaziatura A
e il Ratchet come la parte, le battute 9–16 ripetono le battute 1–8, e in ogni parte la spaziatura B è
all'inizio uguale alla spaziatura A. Le spaziature Echo mantengono la loro durata: 1/2, 1, 2, 3, 4 e 8 step
diventano i pad 1, 3, 5, 6, 7 e 8. Gli step spenti in un pattern 1.0 restano spenti, e li cambi con AStP.

Le spaziature 1/4 puntato e una battuta di DataBeat OS 1.0 non hanno un equivalente in DataBeat OS 1.1.
VolcaStudio XL elenca ogni parte che ne usa una, e per ciascuna scegli una nuova spaziatura; finché non lo
fai, quella memoria non viene convertita. Studio conserva il banco originale e ne salva uno nuovo. Tutta la
procedura è in [convertire i pattern](a05-converting-patterns.md).

## Che cosa contiene un backup

Un backup audio completo contiene le dieci memorie dei pattern salvate e, a parte, un'istantanea del pattern
in uso, comprese le modifiche che non hai salvato con WRITE. Un backup può contenere memorie in formati
diversi; seleziona quelle compatibili. Per ripristinare l'istantanea corrente in una memoria devi indicare
esplicitamente la destinazione. Il ripristino di un banco non ne converte il formato.

I backup dei pattern non contengono l'audio dei campioni, le impostazioni globali, le song, i gesti LIVE né
l'audio catturato dagli effetti. Conserva la tua libreria di campioni e i backup originali. I passaggi in
VolcaStudio XL sono in [backup e ripristino dei pattern](a04-patterns.md).

## Clock e MIDI

Quando questo Volca va sul suo clock interno e un vinyl stop o un backcue lungo lo sovraccarica, il Volca
recupera subito il ritardo. Gli step che cadono durante il recupero restano in silenzio e, dopo la frenata, il
pattern è di nuovo sulla sua battuta originale, senza note suonate in fretta né note aggiunte. Il clock MIDI e
**SYNC OUT** restano a tempo con il pattern, quindi resta a tempo anche una macchina che segue questo Volca.

**I data byte senza status byte vengono ignorati.** Un messaggio MIDI comincia con uno status byte (note on,
control change e così via) seguito dai suoi data byte; chi trasmette può continuare a mandare dati dopo un
solo status (running status). Se il Volca riceve data byte prima di qualsiasi status, per esempio quando lo
accendi mentre un sequencer sta già mandando note, li ignora fino allo status byte successivo, come chiede
MIDI 1.0, e suona da lì in poi. Il firmware Korg li scriveva oltre la fine del suo buffer dei messaggi e
poteva sovrascrivere memoria usata dal pannello.

VolcaStudio XL usa il MIDI per chiedere un backup audio dei pattern e, se lo scegli, per azzerare il pattern
in uso.
