# Echo e Ratchet

## Echo: colpi più deboli dopo ogni nota

Scegli 2 su ECho e premi il pad 5: ogni nota originale della parte è seguita da due colpi più deboli, a due
step di distanza l'uno dall'altro.

Echo si imposta per ogni parte, con due spaziature, A e B. Su ECho gira SAMPLE/SELECT per scegliere 0–4 colpi
in più (per quattro il display mostra `E.04`). Zero non ne aggiunge nessuno. Ogni eco è più debole del colpo
che la precede. I pad 1–8 scelgono la spaziatura A e i pad 9–16 la spaziatura B, con gli stessi otto valori;
i due pad scelti sono accesi.

| Pad A | Pad B | Valore della nota senza swing | Spaziatura in step |
| --- | --- | --- | --- |
| 1 | 9 | 1/32 | 1/2 |
| 2 | 10 | Terzina di 1/16 | 2/3 |
| 3 | 11 | 1/16 | 1 |
| 4 | 12 | Terzina di 1/8 | 4/3 |
| 5 | 13 | 1/8 | 2 |
| 6 | 14 | 1/8 puntato | 3 |
| 7 | 15 | 1/4 | 4 |
| 8 | 16 | 1/2 | 8 |

La spaziatura segue la durata dello step della nota originale, swing compreso. Gli echi usano le impostazioni
di suono di quella nota. Le terzine sono arrotondate al tick più vicino del clock interno (mezzo
millisecondo): la quarta eco arriva al massimo circa 0,7 ms in anticipo o in ritardo.

Con STEP acceso, ogni step sceglie fra le due spaziature, spegne i suoi echi oppure ha un suo numero di echi.

### Echo step per step: premi STEP

Dentro ECho premi **STEP**. I pad mostrano le note della parte selezionata, come in PrEd e tIME. Non mostrano
mai i valori di Echo, e cambiare un valore non cambia nessuna spia. Premere un pad seleziona soltanto il suo
step, anche uno step senza nota, che si accende solo finché lo tieni premuto. Tieni premuti uno o più step e
gira SAMPLE/SELECT: ogni step tenuto premuto parte dal proprio valore, si sposta in quest'ordine e si ferma a
tutti e due gli estremi:

`OFF` ← `A.--` → `b.--` → `b.01` → `b.02` → `b.03` → `b.04`

| Display | Le note dello step |
| --- | --- |
| `A.--` | Il numero di echi della parte, sulla spaziatura A (valore predefinito) |
| `OFF` | Nessuna eco |
| `b.--` | Il numero di echi della parte, sulla spaziatura B |
| `b.01`–`b.04` | 1–4 echi sulla spaziatura B, qualunque sia il numero della parte, anche 0 |

Mentre tieni premuti degli step, il display mostra quello più basso. Senza step premuti mostra `E.0n`, e
SAMPLE/SELECT cambia il numero di echi della parte, come con STEP spento. Premi di nuovo STEP per tornare ai
pad delle spaziature.

Per esempio: note sugli step 1, 5, 9 e 13 di una parte, 4 echi, pad 3 (A, 1/16) e pad 13 (B, 1/8).

1. Premi STEP, tieni premuto lo step 1 e gira di due scatti a destra: `b.--`, poi `b.01`. Un altro
   scatto: `b.02`.
2. Tieni premuto lo step 5 e gira di uno scatto a sinistra: `OFF`.
3. Tieni premuto lo step 9 e gira di uno scatto a destra: `b.--`.
4. Lascia lo step 13 su `A.--`.

Senti lo step 1 con 2 echi a un ottavo di distanza, lo step 5 secco, lo step 9 con 4 echi a un ottavo di
distanza e lo step 13 con 4 echi a un sedicesimo di distanza.

Con la parte a 0 echi, gli step su `A.--` e `b.--` sono secchi, mentre uno step su `b.02` ha comunque i suoi
2 echi. Così un solo colpo può avere un'eco mentre il resto della parte resta secco.

In un pattern nuovo ogni step è su `A.--`, la parte è a 0 echi e le due spaziature sono a 1/32, quindi suona
secco. 0 echi e `OFF` suonano uguali. WRITE salva con il pattern l'Echo degli step e le due spaziature.

Se esci dalla pagina con FUNC, STEP resta acceso, come in tIME: spegni STEP prima di tornare a modificare le
note se non vuoi scrivere step.

## Ratchet: dividere una nota in colpi ripetuti

Scegli 3 per la parte del rullante: ogni nota di rullante programmata che ha il via libera per suonare
diventa tre colpi equidistanti dentro il suo step. Le altre parti mantengono le loro impostazioni di Ratchet.

Ratchet si imposta per ogni parte, e con STEP acceso ogni step può avere un suo numero di colpi. Su rAtC
premi il pad 1, 2, 3 o 4, oppure gira SAMPLE/SELECT, per scegliere uno, due, tre o quattro colpi dentro uno
step. Il numero comprende il colpo originale: 1 è la riproduzione normale, senza ripetizioni.

### Ratchet step per step: premi STEP

Con il rullante a un colpo, premi STEP, tieni premuto lo step 15 e gira fino a `r.04`: il rullante suona
colpi singoli per tutta la battuta e un rullo di quattro colpi sullo step 15 che porta alla battuta
successiva.

Dentro rAtC premi **STEP**. I pad mostrano gli step che hanno un loro numero di colpi. Tieni premuti uno o
più step e gira SAMPLE/SELECT: ogni step tenuto premuto si sposta a partire dal proprio valore, fra `r.00` e
`r.04`. `r.00` vuol dire **come la parte**: lo step segue l'impostazione della parte. Da `r.01` a `r.04` lo
step ha da uno a quattro colpi, qualunque cosa dica la parte.

Mentre tieni premuti degli step, il display mostra quello più basso. Senza step premuti mostra il valore
della parte, e SAMPLE/SELECT cambia la parte come fuori da STEP. Premere i pad senza girare li seleziona
soltanto. Premi di nuovo STEP per tornare indietro.

## Limiti del timing

Echi e colpi del Ratchet seguono la nota originale del sequencer: se quella nota viene filtrata, le sue
ripetizioni non suonano. Una parte in mute resta in mute.

Uno step precedente molto corto può limitare quanto un colpo può essere anticipato. Swing estremo, cambi di
clock e combinazioni fitte possono influire sul timing. Il numero di colpi in programma e di voci che
suonano è limitato: qualche eco può andare persa, e una voce nuova può prendere il posto di una più vecchia.
