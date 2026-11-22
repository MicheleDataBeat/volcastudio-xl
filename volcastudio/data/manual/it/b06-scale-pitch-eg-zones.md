# Scale, inviluppo di pitch e zone del campione

## SCAL: tenere SPEED su una scala

SCAL sceglie una scala per la parte selezionata. Usa SAMPLE/SELECT per 0–15, oppure i pad 1–16 per le stesse
scelte: il pad 1 seleziona la scala 0, il pad 16 la scala 15. In modalità semitoni la scala porta SPEED sulle
sue note, contate dall'intonazione originale del campione; non rileva né accorda la nota fondamentale del
campione. FUNC + SPEED resta continuo.

| Numero | Scala |
| --- | --- |
| 0 | Cromatica |
| 1 | Maggiore / Ionica |
| 2 | Minore naturale / Eolia |
| 3 | Dorica |
| 4 | Frigia |
| 5 | Lidia |
| 6 | Misolidia |
| 7 | Locria |
| 8 | Minore armonica |
| 9 | Minore melodica, ascendente |
| 10 | Pentatonica maggiore |
| 11 | Pentatonica minore |
| 12 | Blues minore |
| 13 | Esatonale |
| 14 | Diminuita, tono–semitono |
| 15 | Diminuita, semitono–tono |

La scala parte dall'intonazione di ciascun campione. Prima di inviare un kit, VolcaStudio XL può portare i
campioni sulla stessa nota, in qualsiasi ottava, di un campione di riferimento: vedi
[cambiare intonazione](a03-kits.md#cambiare-intonazione).

## Inviluppo di pitch in durate musicali

PITCH EG INT imposta una profondità dell'inviluppo di circa −24…+24 semitoni, con lo zero al centro. ATTACK e
DECAY scelgono durate musicali in questi settori della manopola:

| Codice sul display | Durata |
| --- | --- |
| 0 | Istantanea |
| 1 | 1/16 |
| 2 | 1/8 |
| 3 | 1/8 puntato |
| 4 | 1/4 |
| 5 | 1/4 puntato |
| 6 | 1/2 |
| 7 | Una battuta |

Queste durate seguono il clock dritto, prima dello swing. Con FUNC, ATTACK e DECAY regolano tempi liberi. I
valori liberi dell'inviluppo salvati in un pattern restano liberi finché non li modifichi; il motion delle
manopole e la modifica di uno step tenuto premuto mantengono la modalità scelta, musicale o libera.
L'inviluppo di pitch si muove in modo continuo fra i suoi estremi, indipendentemente dalla scala.

## Zone del campione

FUNC + START e FUNC + LENGTH scelgono l'inizio e la fine fra sedici zone uguali del campione. La fine non può
venire prima dell'inizio. Le manopole normali mantengono la loro regolazione continua del campione. Le scelte
di zona funzionano anche con il motion delle manopole.
