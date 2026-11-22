# LIVE: PEr4 e PEr5, gesti di scratch

Apri **PEr4** o **PEr5**. Questi gesti muovono insieme tutte le voci che suonano, come gli scratch di
PErF. Tieni premuto un pad per suonare; rilascialo per uscire dal gesto. Non restano mai attivi senza il
dito sul pad.

## Come si muove un gesto

Un gesto parte quando premi. La sua durata si ricava dal clock in quel momento, prima dello swing, tranne
lo scribble (PEr4, pad 16), che ha una velocità fissa. Si ripete finché tieni premuto, tranne il tape
start, che accelera una volta e poi resta alla normale velocità di riproduzione. Il suono aperto resta al
suo livello finché tieni premuto; non sfuma in otto cicli come gli scratch di PErF e PErF.

Su entrambe le pagine i pad 1–15 sono divisi in gruppi di tre pad vicini: la stessa tecnica con mano
calma, media o forte. La mano cambia la spinta, non la durata musicale. Il pad 16 ha una sola tecnica su
ogni pagina. Il ritorno è più veloce della corsa in avanti e copre lo stesso tratto in meno tempo; il
tempo che avanza diventa una pausa dentro il ciclo.

| Intensità | Quasi tutte le tecniche: avanti / indietro | Drag e transformer: avanti / indietro |
| --- | --- | --- |
| Calma | 1,5× / 2× | 0,45× / 0,6× |
| Media | 2,5× / 3× | 0,6× / 0,8× |
| Forte | 3× / 4× | 0,75× / 1× |

## PEr4

| Pad | Gesto | Ciclo completo |
| --- | --- | --- |
| 1 | Baby, mano calma | 1/8 |
| 2 | Baby, mano media | 1/8 |
| 3 | Baby, mano forte | 1/8 |
| 4 | Tear, mano calma | 1/8 |
| 5 | Tear, mano media | 1/8 |
| 6 | Tear, mano forte | 1/8 |
| 7 | Drag, mano calma | 1/2 battuta: avanti per un quarto, indietro in quello dopo |
| 8 | Drag, mano media | 1/2 battuta: avanti per un quarto, indietro in quello dopo |
| 9 | Drag, mano forte | 1/2 battuta: avanti per un quarto, indietro in quello dopo |
| 10 | Stab, mano calma | 1/8 |
| 11 | Stab, mano media | 1/8 |
| 12 | Stab, mano forte | 1/8 |
| 13 | Transformer, mano calma | Mezza battuta |
| 14 | Transformer, mano media | Mezza battuta |
| 15 | Transformer, mano forte | Mezza battuta |
| 16 | Scribble | Circa 45 ms, a qualsiasi tempo |

Il **Baby** va avanti per un sedicesimo e torna indietro entro il sedicesimo successivo: il ciclo completo
è un ottavo. Il **Tear** spezza il ritorno in tre pezzi. Il **Drag** usa una mano lenta. Lo **Stab** apre
il suono nella corsa in avanti e lo chiude nel ritorno. Il **Transformer** taglia un movimento lento in
brevi aperture. Lo **Scribble** fa movimenti piccoli e veloci avanti e indietro sopra un lento
scivolamento in avanti.

## PEr5

| Pad | Gesto | Ciclo completo |
| --- | --- | --- |
| 1 | Chirp, mano calma | 1/16 |
| 2 | Chirp, mano media | 1/16 |
| 3 | Chirp, mano forte | 1/16 |
| 4 | One-click flare, mano calma | 1/8 |
| 5 | One-click flare, mano media | 1/8 |
| 6 | One-click flare, mano forte | 1/8 |
| 7 | Two-click flare, mano calma | 1/8 |
| 8 | Two-click flare, mano media | 1/8 |
| 9 | Two-click flare, mano forte | 1/8 |
| 10 | Triplet flare, mano calma | Un terzo di battuta |
| 11 | Triplet flare, mano media | Un terzo di battuta |
| 12 | Triplet flare, mano forte | Un terzo di battuta |
| 13 | Crab, mano calma | 1/4 |
| 14 | Crab, mano media | 1/4 |
| 15 | Crab, mano forte | 1/4 |
| 16 | Tape start | Accelera in 1/8, poi prosegue a velocità normale |

Il **Chirp** taglia una breve corsa in avanti. Il **One-click flare** chiude e apre il suono una volta in
ogni corsa; il **Two-click flare** lo fa due volte. Il **Triplet flare** mette i clic in un ciclo di
tre contro quattro. Il **Crab** fa quattro clic veloci nella corsa in avanti. Il **Tape start** parte da
fermo; una nuova pressione fa ripartire l'accelerazione.

Il Two-click flare (pad 7–9) tiene separati tutti i clic fino a 300 BPM. Il One-click flare (pad 4–6) e
il Triplet flare (pad 10–12) non sono stati verificati a quel tempo.

## Rilasciare un gesto

Quando rilasci un gesto, l'uscita aspetta la prossima nota originale valida del sequencer, come su PErF.
Fino ad allora resta in silenzio. Le note che partono durante un gesto ne seguono il movimento. Una voce
che arriva alla fine del campione si chiude normalmente; il ritorno dal gesto non la fa ripartire.

Il sequencer deve essere avviato. Stop, il caricamento di un pattern, l'uscita da LIVE, il cambio di
pagina, STEP e REC chiudono il gesto. Per MUTE, MEMORY e il loop valgono le solite regole di LIVE.
