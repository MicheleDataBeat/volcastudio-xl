# Scales, pitch envelope and sample zones

## SCAL: keep SPEED on a scale

SCAL chooses a scale for the selected part. Use SAMPLE/SELECT for 0–15, or pads
1–16 for the same choices: pad 1 selects scale 0, pad 16 selects scale 15. The
scale maps semitone-mode SPEED relative to the sample's original pitch; it does
not detect or tune the sample's root note. FUNC + SPEED stays continuous.

| Number | Scale |
| --- | --- |
| 0 | Chromatic |
| 1 | Major / Ionian |
| 2 | Natural minor / Aeolian |
| 3 | Dorian |
| 4 | Phrygian |
| 5 | Lydian |
| 6 | Mixolydian |
| 7 | Locrian |
| 8 | Harmonic minor |
| 9 | Melodic minor, ascending |
| 10 | Major pentatonic |
| 11 | Minor pentatonic |
| 12 | Minor blues |
| 13 | Whole tone |
| 14 | Diminished, whole–half |
| 15 | Diminished, half–whole |

The scale starts from each sample's own pitch. Before you send a kit,
VolcaStudio XL can bring the samples to the pitch class of a reference sample:
see [change pitch](a03-kits.md#change-pitch).

## Pitch envelope in musical lengths

PITCH EG INT sets an envelope depth of about −24…+24 semitones, with zero at
the centre. ATTACK and DECAY choose musical lengths in these knob regions:

| Display code | Duration |
| --- | --- |
| 0 | Instant |
| 1 | 1/16 |
| 2 | 1/8 |
| 3 | Dotted 1/8 |
| 4 | 1/4 |
| 5 | Dotted 1/4 |
| 6 | 1/2 |
| 7 | One bar |

These lengths follow the straight clock, before swing. With FUNC, ATTACK and
DECAY keep free timing. Free envelope values saved in a pattern stay free until
you edit them; motion and held-step editing keep the chosen musical or free
mode. The pitch envelope moves continuously between its endpoints,
independently of the scale.

## Sample zones

FUNC + START and FUNC + LENGTH choose the start and the end from sixteen equal
zones of the sample. The end cannot come before the start. The ordinary knobs
keep their continuous sample controls. Zone choices also work with motion.
