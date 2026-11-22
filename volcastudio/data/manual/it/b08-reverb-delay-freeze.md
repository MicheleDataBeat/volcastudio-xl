# rb.ty: riverbero, delay e freeze

Apri rb.ty e gira SAMPLE/SELECT:

| Programma | Effetto |
| --- | --- |
| 0–2 | Riverberi originali |
| 3 | Delay lo-fi mono |
| 4 | Freeze |

Funziona un solo programma alla volta. LIVE può funzionare insieme al programma. Delay e freeze ricevono la
mandata effetti mono, non tutto il mix stereo. Una parte con la mandata spenta si sente nel suono diretto, ma
non arriva a delay e freeze.

Il programma, la durata di delay e freeze, la velocità, la direzione e lo stato di stop sono controlli
dell'effetto dal vivo, separati da ciò che si salva nel pattern. WRITE non li salva, e non salva l'audio
catturato. Se riapri rb.ty, l'effetto in corso resta; se passi a un altro programma, l'audio accumulato si
cancella. Passando al delay si parte da due step; passando al freeze si parte da uno step, velocità normale e
niente reverse.

## Provare il delay, poi catturare un loop

1. Scegli una parte con un suono tenuto o un ritmo fitto. Fuori dalle pagine di estensione, spegni STEP. Se
   la sua mandata effetti è spenta, premi FUNC, tieni premuto **PART >**, premi il pad di quella parte (1–10),
   rilascia PART > e spegni FUNC. Questa combinazione inverte lo stato della mandata: usala solo se devi
   accenderla.
2. Porta REVERB MIX più o meno a metà. Apri rb.ty, scegli **3**, avvia il sequencer e premi il **pad 2** per
   un delay di due step.
3. Scegli **4** e premi il **pad 4**. Il freeze registra quattro step a partire dall'inizio dello step
   successivo, poi li ripete. Usa un suono che continui per tutta quella finestra: una cattura breve tra note
   rade può registrare silenzio.
4. Prova i pad **9–12** per cambiare quello stesso frammento. Premi Stop del trasporto per sentirlo senza il
   sequencer. Abbassa MIX a zero e rialzalo: il frammento c'è ancora.
5. Premi il **pad 5** per fermare il loop congelato.
6. Per registrare un altro frammento e ripartire, avvia il sequencer e premi uno dei **pad 1–4**. Velocità,
   reverse e MIX non fanno ripartire un loop fermato con il pad 5.

## Durata e controlli del freeze

I pad 1–4 scelgono uno, due, tre o quattro step dritti: un sedicesimo, un ottavo, un ottavo puntato o un
quarto. A 120 BPM durano 125, 250, 375 e 500 ms. Con le finestre più lunghe l'audio viene memorizzato a una
frequenza di campionamento più bassa; gli artefatti dei cambi di tempo fanno parte dell'effetto lo-fi.

In freeze, uno qualsiasi dei pad 1–4 chiede una nuova registrazione all'inizio dello step successivo, anche se
quella durata è già selezionata. Per una nuova cattura il sequencer deve essere avviato.

| Pad del freeze | Azione |
| --- | --- |
| 1–4 | Sceglie una durata, registra un nuovo frammento e riprende dopo uno stop con il pad 5 |
| 5 | Ferma il loop e annulla una registrazione in attesa; il programma 4 resta selezionato |
| 9 | Suona il frammento esistente a metà velocità |
| 10 | Lo suona a velocità normale |
| 11 | Lo suona a velocità doppia |
| 12 | Ne inverte la direzione di riproduzione |

I pad 9–12 cambiano il frammento esistente, anche a sequencer fermo. Non ne registrano un altro. Il pad 15 si
accende mentre una registrazione è in attesa; il pad 16 segnala che il clock o la finestra di cattura non sono
disponibili. Se una richiesta non si può eseguire, resta l'ultimo stato audio valido.

## Freeze, MIX e trasporto

Con il freeze, REVERB MIX aggiunge il loop congelato al suono diretto. A zero si sente solo il suono diretto.
Abbassare MIX non ferma né cancella la registrazione; rialzandolo torna lo stesso loop. Puoi catturare anche
con MIX a zero. Una nota con Time, Echo o Ratchet entra nella cattura con la mandata piena, come le altre note
di una parte con la mandata accesa. I programmi 0–3 mantengono il comportamento originale di MIX e della
mandata.

Lo Stop del trasporto lascia suonare un loop congelato attivo. Start chiede un'altra cattura con i controlli
impostati. Un loop fermato con il pad 5 resta fermo con Stop/Start, uscendo dalla pagina e cambiando velocità
o reverse; riparti con una nuova registrazione dai pad 1–4. Anche passare a un altro programma e tornare al 4
avvia una nuova cattura; riaprire rb.ty no.

Un backup audio cancella l'audio accumulato dall'effetto. Il delay riparte vuoto. Un freeze attivo ha bisogno
di una nuova cattura con i controlli impostati; un loop fermato con il pad 5 resta fermo.
