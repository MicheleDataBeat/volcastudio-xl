# LIVE: effetti da tenere premuti

Scegli una parte, apri LIVE e tieni premuto un pad. L'effetto suona finché non lo rilasci.
I gesti LIVE non vengono salvati nel pattern. LIVE si apre su **PErF**, la prima di cinque pagine.

## PErF: la prima pagina

I pad 4–7 agiscono solo sulla parte selezionata. Gli altri agiscono su tutte le parti o sul master stereo,
come indica la tabella.

| Pad | Effetto |
| --- | --- |
| 1 | Tutte le voci che suonano un'ottava sotto, a metà della velocità di riproduzione |
| 2 | Tutte le voci che suonano un'ottava sopra, al doppio della velocità di riproduzione |
| 3 | Gate sul master: silenzia l'uscita stereo nella seconda metà di ogni step, swing compreso |
| 4–7 | Beat repeat della parte selezionata a 1/8, 1/16, 1/32 o 1/64 |
| 8 | Vinyl stop di 1/2; ritorno sulla prossima nota valida del sequencer |
| 9 | Vinyl stop di 1/4; ritorno sulla prossima nota valida del sequencer |
| 10 | Vinyl stop di 1/8; ritorno sulla prossima nota valida del sequencer |
| 11 | Vinyl stop di 1/16; ritorno sulla prossima nota valida del sequencer |
| 12 | Backcue di 1/2; ritorno sulla prossima nota valida del sequencer |
| 13 | Backcue di 1/4; ritorno sulla prossima nota valida del sequencer |
| 14 | Backcue di 1/8; ritorno sulla prossima nota valida del sequencer |
| 15 | Backcue di 1/16; ritorno sulla prossima nota valida del sequencer |
| 16 | Scratch: frenate di 1/16 ripetute, con il volume che cala |

Suona un solo effetto LIVE alla volta. Un pad nuovo sostituisce l'effetto in corso. Quando rilasci quel
pad, non torna l'effetto di un pad più vecchio che stai ancora tenendo premuto. Se premi più pad nuovi
nello stesso istante, vince quello con il numero più basso.

## Scorrere le pagine LIVE

In LIVE, con STEP spento, gira SAMPLE/SELECT in senso orario per passare da una pagina all'altra:

**PErF → PErF. → PEr3 → PEr4 → PEr5**

Gira in senso antiorario per tornare indietro. Ogni scatto sposta di una pagina. Oltre PErF o PEr5 gli
scatti in più non fanno nulla. Con STEP acceso, SAMPLE/SELECT continua a impostare le passate del loop.
Se tieni premuto MUTE o MEMORY, SAMPLE/SELECT non cambia pagina.

Cambiare pagina interrompe l'effetto che stai tenendo. Un pad ancora premuto non avvia l'effetto della
nuova pagina: rilascialo e premilo di nuovo. LIVE si apre sempre su PErF. Da qualsiasi pagina, FUNC esce
allo stesso modo.

MUTE, MEMORY e STEP ti riportano alla pagina LIVE in cui eri. REC apre AStP; lì, REC ti riporta alla
stessa pagina LIVE. PART < e PART > continuano a scegliere la parte, senza cambiare pagina LIVE. Su ogni
pagina LIVE la spia di FUNC lampeggia e il pad dell'effetto in corso è acceso.

Le altre pagine: [PErF.](b07-live-perf-dot.md), [PEr3](b07-live-per3.md),
[PEr4 e PEr5](b07-live-per4-per5.md). MUTE, MEMORY, STEP e REC dentro LIVE:
[comandi di LIVE](b07-live-controls.md).

## Ottave e beat repeat

I pad 1–2 cambiano subito le voci che stanno suonando, comprese le code che sfumano. Ogni nota conserva il
suo inviluppo di pitch e le impostazioni di SPEED. Rilascia per tornare alla velocità normale: i campioni
proseguono da dove sono, senza ripartire. Il suono già catturato da riverbero, delay e freeze mantiene la
sua velocità. I campioni si fermano comunque quando arrivano alla fine.

Il beat repeat parte all'inizio dello step successivo e segue lo swing. Finché lo tieni premuto, prende il
posto dei colpi del sequencer, degli echi e dei colpi del Ratchet della parte selezionata, con le
impostazioni di suono attuali di quella parte. Le altre parti continuano a suonare. Il mute, il limite di voci
e l'esclusione degli hi-hat valgono comunque. Le suddivisioni perse vengono saltate.

## Vinyl stop e backcue

Il **vinyl stop, pad 8–11**, rallenta ogni voce fino a fermarla, nella direzione in cui sta andando: un
campione che suona in avanti continua in avanti, un campione già al contrario continua all'indietro. Il
**backcue, pad 12–15**, inverte la direzione di ogni voce mentre la rallenta fino a fermarla. Entrambi
usano le stesse quattro durate di frenata:

| Durata musicale | A 120 BPM |
| --- | --- |
| 1/2 | 1000 ms |
| 1/4 | 500 ms |
| 1/8 | 250 ms |
| 1/16 | 125 ms |

La durata si calcola sul clock nel momento in cui premi il pad, prima dello swing. Il sequencer deve
essere avviato e deve esserci un clock utilizzabile.

Rilascia prima della fine della frenata per riavere subito la riproduzione normale. Dopo una frenata
completa, l'uscita aspetta la prossima nota originale valida del sequencer. Quella nota deve:

- superare Predictability e il filtro delle battute della parte;
- appartenere a una parte attiva e non in mute;
- avere un campione disponibile e un volume diverso da zero;
- non essere tagliata dalla regola degli hi-hat esclusivi.

Il ritorno avviene nel momento previsto per quella nota, compreso il suo spostamento di Time. Echi, colpi
del Ratchet, note suonate a mano e beat repeat non fanno scattare il ritorno. Il ritorno automatico può
arrivare mentre tieni ancora premuto il pad: rilascialo e premilo di nuovo per un'altra frenata.

Quando questo Volca va con il suo clock interno, una frenata lunga su un pattern molto pieno può
sovraccaricarlo. In quel caso il Volca recupera subito il ritardo: il clock MIDI e **SYNC OUT** restano a
tempo, gli step che cadono durante il recupero restano in silenzio e, dopo la frenata, il pattern è di
nuovo sulla sua battuta originale.

## Scratch

Finché lo tieni premuto, il pad 16 fa ripartire una rampa di frenata a ogni 1/16 dritto. Il volume del
master scende a 100%, 87,5%, 75%, 62,5%, 50%, 37,5%, 25% e 12,5% nei primi otto cicli, poi arriva a zero.
L'effetto resta attivo, in silenzio, finché tieni premuto.

Al rilascio, l'uscita aspetta la prossima nota originale valida del sequencer, alle stesse condizioni del
vinyl stop. Anche una pressione breve dello scratch, dopo il rilascio, aspetta quella nota. Quando la nota
arriva, tornano direzione, velocità e volume normali.
Lo scratch agisce sulle voci che suonano in quel momento: non registra un loop, non riporta i campioni
alla posizione di partenza e non fa ripartire le voci già finite.

## Fine del campione, loop e uscita da LIVE

Una voce che arriva alla fine del campione si chiude normalmente; il ritorno da un effetto LIVE non la fa
ripartire. Il backcue può portare una porzione senza loop prima del suo inizio impostato, dentro il
campione originale. Le porzioni in loop restano entro i loro limiti. La variazione di volume dello scratch
agisce sul master stereo, code degli effetti comprese.

Uscire da LIVE, cambiare pagina in LIVE, accendere STEP, premere Stop, caricare un pattern, inizializzare o
avviare un backup audio annulla LIVE e ripristina la riproduzione normale senza aspettare un punto della griglia
musicale. In una song, una posizione con un'altra memoria conta come caricamento di un pattern; una
posizione con la stessa memoria no.
Gli effetti LIVE non cambiano le note salvate né il motion delle manopole. Lasciano invariati il loop
dentro la battuta e le passate che gli restano, come spiegato in
[quando ha effetto una modifica del loop](b05-active-steps-and-loop.md#quando-ha-effetto-una-modifica-del-loop).
I mute globali restano separati dall'effetto che stai tenendo.
