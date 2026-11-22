# Predictability, filtro delle battute e Time

## Predictability: scegliere in quali battute suona uno step

Metti una cassa sullo step 1 e dalle P.03: suona nelle battute 1 e 5. Dai ALL a un altro step della cassa e
suona in tutte le battute, nei limiti del
[filtro delle battute](#filtro-delle-battute-escludere-una-parte-intera-da-una-battuta) della parte.

La Predictability si ripete ogni otto battute. Ogni step di ogni parte ha la sua scelta: ALL più P.01–P.23,
24 scelte in tutto.

1. Apri PrEd sulla parte che vuoi modificare.
2. Tieni premuti uno o più pad degli step.
3. Gira SAMPLE/SELECT per cambiare la scelta di quegli step.

Il display mostra la scelta del pad con il numero più basso fra quelli che tieni premuti. Se giri senza
tenere premuto un pad non cambia nulla. Dare una scelta a uno step vuoto non crea una nota. Inizializzare un
pattern riporta tutte le scelte su ALL.

Leggi ogni riga da sinistra a destra: ogni simbolo è una battuta, dalla 1 alla 8. `X` fa suonare lo step in
quella battuta; `0` lo salta. Tutte le parti condividono lo stesso conteggio delle battute.

| Impostazione | Battute 1–8 |
| --- | --- |
| ALL | `XXXXXXXX` |
| P.01 | `X0000000` |
| P.02 | `0000000X` |
| P.03 | `X000X000` |
| P.04 | `000X000X` |
| P.05 | `X0X0X000` |
| P.06 | `000X0X0X` |
| P.07 | `X0X000X0` |
| P.08 | `X00X00X0` |
| P.09 | `X000X0X0` |
| P.10 | `X0X0X0X0` |
| P.11 | `0XXXXXXX` |
| P.12 | `XXXXXXX0` |
| P.13 | `0XXX0XXX` |
| P.14 | `XXX0XXX0` |
| P.15 | `0X0X0XXX` |
| P.16 | `XXX0X0X0` |
| P.17 | `0X0XXX0X` |
| P.18 | `0XX0XX0X` |
| P.19 | `0XXX0X0X` |
| P.20 | `0X0X0X0X` |
| P.21 | `XXXX0000` |
| P.22 | `0000XXXX` |
| P.23 | `00X00X00` |

## Filtro delle battute: escludere una parte intera da una battuta

Escludi la battuta 12 per la cassa: la cassa sparisce una volta in una frase di sedici battute, e nella
battuta 4 suona ancora.

Il filtro delle battute ha sedici scelte indipendenti per ogni parte: il pad 1 è la battuta 1 e il pad 16 la
battuta 16. Apri la sua pagina e premi un pad per far suonare o escludere la parte in quella battuta. Acceso
vuol dire che la parte suona; spento, che è esclusa. Dopo la battuta 16 il conteggio riparte dalla battuta 1.

La Predictability conta otto battute, quindi le sue sequenze si ripetono due volte nelle sedici battute del
filtro. La nota originale deve avere il via libera sia dalla Predictability sia dal filtro delle battute. Se
quella nota viene saltata, saltano anche i suoi echi e i suoi colpi del Ratchet. Un hi-hat aperto escluso non
zittisce un hi-hat chiuso che ha il via libera.

Stop/Start fa ripartire il conteggio dalla battuta 1. Un loop dentro la battuta completa le sue ripetizioni
prima che il conteggio vada avanti; ogni ritorno interno resta nella stessa battuta. Le note suonate a mano e
il beat repeat di LIVE ignorano entrambi i filtri.

## Time: anticipare o ritardare uno step

Apri tIME, tieni premuti i pad degli step che vuoi modificare e gira SAMPLE/SELECT. I valori negativi
anticipano i colpi, quelli positivi li ritardano. Zero li lascia al loro tempo normale. Il display mostra il
valore del pad con il numero più basso fra quelli che tieni premuti, anche se nella mappa delle note è acceso
uno step precedente.

Ogni step di ogni parte ha il suo valore, da −15 a +15. Un'unità vale 1/32 della durata di quello step, swing
compreso. Per esempio, +4 ritarda un colpo di un ottavo della durata del suo step.

I [template di groove](a06-grooves.md) di VolcaStudio XL scrivono proprio questi valori.
