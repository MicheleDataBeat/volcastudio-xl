# Predictability, bar filter and Time

## Predictability: choose which bars play a step

Put a kick on step 1 and give it P.03: it plays on bars 1 and 5. Give another
kick step ALL and it plays on every bar, as far as the part's
[bar filter](#bar-filter-leave-a-whole-part-out-of-a-bar) allows.

Predictability repeats over eight bars. Each step of each part has its own
choice: ALL plus P.01–P.23, 24 choices in total.

1. Open PrEd for the part you want to edit.
2. Hold one or more step pads.
3. Turn SAMPLE/SELECT to change the choice for those steps.

The display shows the choice of the lowest-numbered pad you hold. Turning
without holding a pad changes nothing. Setting a choice on an empty step does
not create a note. Initializing a pattern sets every choice to ALL.

Read each row from left to right: each symbol is one bar, from 1 to 8. `X`
lets the step play in that bar; `0` skips it. All parts share the same bar
count.

| Setting | Bars 1–8 |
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

## Bar filter: leave a whole part out of a bar

Exclude bar 12 for the kick: the kick drops out once in a sixteen-bar phrase,
and bar 4 still plays it.

The bar filter has sixteen independent choices for each part: pad 1 is bar 1
and pad 16 is bar 16. Open its page and press a pad to allow or exclude the
part in that bar. Lit means allowed; unlit means excluded. After bar 16 the
count starts again at bar 1.

Predictability counts eight bars, so its sequences repeat twice in the sixteen
bars of the filter. Predictability and the bar filter both have to allow the
original note. If that note is skipped, its echoes and ratchets are skipped
too. An excluded open hi-hat does not suppress a closed hi-hat that is allowed
to play.

Stop/Start restarts the bar count at bar 1. An intra-bar loop completes its
repeats before the count advances; each internal return stays in the same bar.
Manual triggers and LIVE beat repeat ignore both filters.

## Time: move a step earlier or later

Open tIME, hold the step pads you want to edit and turn SAMPLE/SELECT.
Negative values move hits earlier; positive values move them later. Zero keeps
their ordinary timing. The display shows the value of the lowest-numbered pad
you hold, even if an earlier step is lit in the note map.

Each step of each part has its own value, from −15 to +15. One unit is 1/32 of
that step's duration, swing included. For example, +4 delays a hit by one
eighth of its step.

The [groove templates](a06-grooves.md) of VolcaStudio XL write these same
values.
