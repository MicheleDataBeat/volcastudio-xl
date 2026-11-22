# SonG: suonare le memorie in catena

Una song suona le memorie dei pattern una dopo l'altra, una passata del pattern ciascuna, poi ricomincia dalla
prima. Per esempio, con le posizioni 1, 2 e 3 sulla memoria 1 e la posizione 4 sulla memoria 2, la song suona
tre volte la memoria 1, una volta la memoria 2, poi ricomincia.

## Costruire una song

1. Scegli la memoria da cui partire, come sempre con MEMORY e un pad.
2. Apri SonG. Se non c'è una song, il display mostra SonG e i pad sono spenti.
3. Premi il pad 1. La posizione 1 prende la memoria in uso e il display mostra, per esempio, `01.03`:
   posizione 1, memoria 3.
4. Premi il pad 2 per aggiungere la posizione 2 con la stessa memoria, poi gira SAMPLE/SELECT per sceglierne
   la memoria, 1–10. Aggiungi le altre posizioni allo stesso modo, fino a sedici.

I pad accesi sono le posizioni. Il pad di una posizione la seleziona; il pad subito dopo aggiunge una
posizione con una copia dell'ultima memoria; i pad più avanti non fanno nulla, così le posizioni restano
sempre in fila. Per togliere una posizione, selezionala e gira SAMPLE/SELECT sotto 1: le posizioni successive
scalano indietro. Se togli l'unica posizione, la song finisce.

## Suonare la song

A sequencer fermo, il pad 1 prepara subito la song e Play la avvia; mentre suona, la song subentra quando
finisce il pattern in uso. La posizione che suona lampeggia. Le modifiche che fai mentre suona valgono dalla
posizione successiva. Se esci dalla pagina la song resta: in SonG la componi, e la suoni da LIVE e dalle altre
pagine.

Play avvia la song dalla posizione 1. Stop mantiene la posizione, e il Play successivo riparte dalla
posizione 1. MIDI Continue riprende da dove si era fermata.

**Durante una song tutto funziona come con un pattern**: STEP e le note, MUTE, PART < e PART >, REC, le
manopole e i control change MIDI, i pad, SAMPLE/SELECT, LIVE con MUTE e MEMORY premuti, il loop e ogni pagina
di estensione. Le modifiche cambiano la memoria in uso.

## Che cosa succede a ogni nuova posizione

- **La stessa memoria continua a suonare** senza ricaricarsi, come quando un pattern si ripete: le tue
  modifiche, i mute, i movimenti delle manopole, un effetto LIVE e il loop proseguono.
- **Un'altra memoria si carica** come con MEMORY e un pad: l'effetto LIVE in corso si interrompe, e parti,
  mute e manopole sono quelli della nuova memoria. Le modifiche non salvate della memoria che lasci si perdono
  quando questa si ricarica dalla sua copia salvata: per tenerle, salvale prima con WRITE e il pad di quella
  memoria.
- Il conteggio delle battute prosegue per tutta la song, quindi Predictability e il filtro delle battute
  seguono le battute della song, non quelle di ogni memoria.

**Ogni memoria ha i suoi mute del pattern e il suo loop.** I mute delle parti e il loop di una memoria sono
quelli salvati con WRITE. Per esempio, le posizioni 1–3 hanno la memoria 2 e la posizione 4 la memoria 4.
Metti in mute una parte fuori da LIVE mentre suona la memoria 2: quel mute del pattern resta per le
posizioni 1–3. La memoria 4 arriva con i suoi mute del pattern. Quando la memoria 2 si ricarica, riporta i
suoi mute salvati; le modifiche non salvate sono perse. Per il loop vale la stessa regola.

**I mute globali restano invariati a ogni cambio di memoria.** Impostali tenendo premuto MUTE in LIVE oppure
su **GLob**. Silenziano la parte anche quando la nuova memoria la farebbe suonare. WRITE salva i mute del
pattern e il loop; non salva i mute globali.

## Salvare e richiamare

- **WRITE + pad 11–16** salva la song nello slot della song 1–6 e la seleziona, a sequencer fermo o mentre la
  song suona; la riproduzione continua.
- **MEMORY + pad 11–16** la richiama: subito a sequencer fermo, alla fine del pattern mentre suona. Sono i sei
  slot delle song propri del Volca Sample: le song già salvate lì si richiamano come song e si vedono così come
  sono, vuoti compresi.
- **WRITE + pad 1–10** salva il pattern in uso in quella memoria, anche durante una song: subito a sequencer
  fermo, allo step successivo mentre suona. La song continua.
- **MEMORY + pad 1–10** carica quella memoria e fa finire la song: subito a sequencer fermo, alla fine della
  battuta mentre suona.
- Richiamare una song spegne REC e lascia STEP com'è.

Un salvataggio dura qualche istante. Se la song arriva a una posizione con un'altra memoria mentre è in corso
un salvataggio, quella posizione continua a suonare la memoria in uso; le posizioni successive seguono la
regola normale.

Le sei song, la memoria 10 e le impostazioni globali condividono un'unica area di memoria, che viene riscritta
a ogni salvataggio di una song o della memoria 10. Come sul Volca Sample standard, non spegnere il Volca
durante un salvataggio.
