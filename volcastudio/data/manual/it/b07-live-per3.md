# LIVE: PEr3, filtri in movimento e LoFi

Apri **PEr3**, dopo PErF. Tieni premuto un pad per un filtro in movimento o per il LoFi; rilascialo per
tornare al suono secco. Un pad nuovo sostituisce quello in corso.

## Filtri in movimento, pad 1–13

Filtri e LoFi agiscono sull'uscita stereo già mixata, sul canale sinistro e su quello destro
separatamente. Ogni filtro muove la sua frequenza di taglio a tempo. Un passa-basso toglie gli acuti
mentre si chiude, un passa-alto toglie i bassi mentre sale, e un passa-banda tiene solo una banda di
frequenze, che sposta su e giù.

Quando premi il pad, il movimento parte dal punto più basso della sua escursione. Se cambi tempo, il
movimento cambia velocità senza ripartire. Qui una battuta vale quattro quarti.

| Pad | Filtro | Escursione | Ciclo completo del movimento |
| --- | --- | --- | --- |
| 1 | Passa-alto, salita lenta | 60–5000 Hz | Sale e ridiscende in due battute |
| 2 | Wah passa-banda | 400–2500 Hz | Si apre e si chiude a ogni quarto |
| 3 | Wah passa-banda | 400–2500 Hz | Si apre e si chiude a ogni minima |
| 4 | Passa-banda radio, stretto | 900–1600 Hz | Si sposta di poco su e giù in due battute |
| 5 | Passa-basso, sweep dub | 150–4000 Hz | Si apre e si chiude in due battute |
| 6 | Passa-basso, sweep dub | 150–4000 Hz | Si apre e si chiude in una battuta |
| 7 | Passa-basso | | Si apre e si chiude dolcemente in una battuta |
| 8 | Passa-basso | | Si apre e si chiude dolcemente a ogni quarto |
| 9 | Passa-basso | | Sale e scende in modo uniforme in mezza battuta |
| 10 | Passa-basso | | Si chiude in un quarto, poi si riapre di colpo |
| 11 | Passa-basso, sweep che respira | | Si chiude con una discesa curva in una battuta, poi si riapre |
| 12 | Passa-alto | | Sale e scende dolcemente in una battuta |
| 13 | Passa-banda | | Sale e scende dolcemente in due battute |

Nessun filtro di questa pagina supera 0 dBFS, qualunque cosa entri: ognuno abbassa il proprio ingresso del
minimo necessario. I pad passa-basso (5–11) suonano circa 3 dB sotto il segnale secco, i pad
passa-alto (1 e 12) circa 8 dB sotto, e i pad passa-banda (2–4 e 13) circa 3 dB sotto al centro della
loro banda e più piano lontano dal centro, perché tengono solo una parte del suono.

## LoFi, pad 14–16

Il LoFi rende il suono più grezzo, con meno gradini di livello, e tiene fermo ogni campione digitale per
più di un periodo di campionamento:

| Pad | Effetto finché tieni premuto |
| --- | --- |
| 14 | LoFi leggero: gradini a 12 bit, ogni campione digitale tenuto due volte |
| 15 | LoFi medio: gradini a 8 bit, ogni campione digitale tenuto 4 volte |
| 16 | LoFi forte: gradini a 5 bit, ogni campione digitale tenuto 4 volte |

Prima della tenuta, i pad 15 e 16 fanno passare il suono in un passa-basso a 2,7 kHz, così gli
hi-hat non diventano clic. Suonano un po' più scuri e circa 1,3 dB più bassi del segnale secco.

## Passare da un pad all'altro

Un filtro parte dal suono che sta già suonando ed entra gradualmente in circa 15 ms. Il LoFi entra in
circa mezzo millisecondo, e ogni effetto esce in circa mezzo millisecondo. Tra due pad passa-basso, o tra
i due pad passa-alto, il filtro prosegue con il nuovo movimento. Tra pad LoFi, la nuova impostazione
parte subito. Ogni altro cambio, tra due pad passa-banda, tra tipi di filtro diversi o tra un filtro e il
LoFi, passa per il segnale secco.

## Sette voci mentre suona PEr3

Mentre un effetto di PEr3 è attivo, la riproduzione usa al massimo sette voci. Se quando lo attivi stanno
suonando otto voci, si ferma la voce più vecchia. Quando l'effetto è finito, tornano disponibili otto
voci, e una nota nuova può prendere il posto liberato. PErF, PErF., PEr4 e PEr5 tengono tutte e otto le
voci.
