# Echo and Ratchet

## Echo: quieter hits after each note

Choose 2 on ECho and press pad 5: each original note of the part is followed by
two quieter hits, two steps apart.

Echo is set for each part, with two spacings, A and B. On ECho, turn
SAMPLE/SELECT to choose 0–4 extra hits (the display shows `E.04` for four).
Zero adds none. Each echo is quieter than the hit before it. Pads 1–8 choose
spacing A and pads 9–16 spacing B, with the same eight values; the two chosen
pads are lit.

| Pad A | Pad B | Note value without swing | Spacing in steps |
| --- | --- | --- | --- |
| 1 | 9 | 1/32 | 1/2 |
| 2 | 10 | 1/16 triplet | 2/3 |
| 3 | 11 | 1/16 | 1 |
| 4 | 12 | 1/8 triplet | 4/3 |
| 5 | 13 | 1/8 | 2 |
| 6 | 14 | Dotted 1/8 | 3 |
| 7 | 15 | 1/4 | 4 |
| 8 | 16 | 1/2 | 8 |

The spacing follows the original note's step duration, swing included. Echoes
use that note's sound settings. The triplets are rounded to the nearest tick of
the internal clock (half a millisecond): the fourth echo is at most about
0.7 ms early or late.

With STEP on, each step chooses between the two spacings, switches its echoes
off or gets its own number of echoes.

### Echo step by step: press STEP

Inside ECho, press **STEP**. The pads show the notes of the selected part, as
in PrEd and tIME. They never show the Echo values, and changing a value
changes no light. Pressing a pad only selects its step, also a step without a
note, which lights only while you hold it. Hold one or more steps and turn
SAMPLE/SELECT: each held step moves from its own value, in this order, and
stops at both ends:

`OFF` ← `A.--` → `b.--` → `b.01` → `b.02` → `b.03` → `b.04`

| Display | The step's notes |
| --- | --- |
| `A.--` | The part's number of echoes on spacing A (the default) |
| `OFF` | No echo |
| `b.--` | The part's number of echoes on spacing B |
| `b.01`–`b.04` | 1–4 echoes on spacing B, whatever the part's number, also 0 |

While you hold steps, the display shows the lowest step you hold. With no step
held it shows `E.0n`, and SAMPLE/SELECT changes the part's number of echoes, as
with STEP off. Press STEP again to go back to the spacing pads.

For example: notes on steps 1, 5, 9 and 13 of a part, 4 echoes, pad 3 (A, 1/16)
and pad 13 (B, 1/8).

1. Press STEP, hold step 1 and turn two clicks right: `b.--`, then `b.01`. One
   more click: `b.02`.
2. Hold step 5 and turn one click left: `OFF`.
3. Hold step 9 and turn one click right: `b.--`.
4. Leave step 13 on `A.--`.

You hear step 1 with 2 echoes an eighth apart, step 5 dry, step 9 with 4 echoes
an eighth apart and step 13 with 4 echoes a sixteenth apart.

With the part at 0 echoes, steps on `A.--` and `b.--` are dry, and a step on
`b.02` still gets its 2 echoes. That way a single hit can have an echo while
the rest of the part stays dry.

A new pattern has every step on `A.--`, the part at 0 echoes and both spacings
at 1/32, so it plays dry. 0 echoes and `OFF` sound the same. WRITE saves the
steps' Echo and both spacings with the pattern.

Leaving the page with FUNC keeps STEP on, as in tIME: turn STEP off before
editing notes again if you do not want to write steps.

## Ratchet: split a note into repeated hits

Choose 3 for the snare part: each programmed snare note that is allowed to play
becomes three evenly spaced hits within its step. Other parts keep their own
ratchet settings.

Ratchet is set for each part, and with STEP on each step can have its own
number of hits. On rAtC, press pad 1, 2, 3 or 4, or turn SAMPLE/SELECT, to
choose one, two, three or four hits within a step. The number includes the
original hit: 1 is ordinary playback, with no repeats.

### Ratchet step by step: press STEP

With the snare at one hit, press STEP, hold step 15 and turn to `r.04`: the
snare plays single hits all bar long and a four-hit roll on step 15 into the
next bar.

Inside rAtC, press **STEP**. The pads show the steps that have their own number
of hits. Hold one or more steps and turn SAMPLE/SELECT: each held step moves
from its own value, from `r.00` to `r.04`. `r.00` means **as the part**: the
step follows the part's setting. `r.01` to `r.04` give that step one to four
hits, whatever the part says.

While you hold steps, the display shows the lowest step you hold. With no step
held it shows the part's own value, and SAMPLE/SELECT changes the part as
outside STEP. Pressing pads without turning only selects them. Press STEP again
to go back.

## Timing limits

Echoes and ratchets follow the original sequenced note: if that note is
filtered out, its repetitions do not play. A muted part stays muted.

A very short preceding step can limit how far a hit can move early. Extreme
swing, clock changes and dense combinations can affect timing. The number of
scheduled hits and sounding voices is finite: some echoes can be dropped, and a
new voice can replace an older one.
