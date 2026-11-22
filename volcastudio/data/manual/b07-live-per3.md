# LIVE: PEr3, moving filters and LoFi

Open **PEr3**, after PErF. Hold a pad for a moving filter or for LoFi; release
it to go back to the dry sound. A new pad replaces the one that is running.

## Moving filters, pads 1–13

Filters and LoFi act on the mixed stereo output, left and right separately.
Each filter moves its cutoff in time with the tempo. A low-pass filter removes
the high end as it closes, a high-pass removes the low end as it rises, and a
band-pass keeps only a band of frequencies, which it moves up and down.

The movement starts from the bottom of its range when you press the pad.
Changing tempo changes the speed of the sweep without restarting it. Here a
bar is four quarter notes.

| Pad | Filter | Range | Full cycle of the movement |
| --- | --- | --- | --- |
| 1 | High-pass, slow rise | 60–5000 Hz | Rises and falls back over two bars |
| 2 | Band-pass wah | 400–2500 Hz | Opens and closes every quarter note |
| 3 | Band-pass wah | 400–2500 Hz | Opens and closes every half note |
| 4 | Band-pass radio, narrow | 900–1600 Hz | Moves slightly up and down over two bars |
| 5 | Low-pass dub sweep | 150–4000 Hz | Opens and closes over two bars |
| 6 | Low-pass dub sweep | 150–4000 Hz | Opens and closes over one bar |
| 7 | Low-pass | | Smoothly opens and closes over one bar |
| 8 | Low-pass | | Smoothly opens and closes every quarter note |
| 9 | Low-pass | | Rises and falls evenly over half a bar |
| 10 | Low-pass | | Closes over a quarter note, then jumps open again |
| 11 | Low-pass, breathing sweep | | Closes with a curved fall over one bar, then opens again |
| 12 | High-pass | | Smoothly rises and falls over one bar |
| 13 | Band-pass | | Smoothly rises and falls over two bars |

No filter on this page goes over 0 dBFS, whatever comes in: each one lowers its
input by just enough. The low-pass pads (5–11) sound about 3 dB below the dry
signal, the high-pass pads (1 and 12) about 8 dB below, and the band-pass pads
(2–4 and 13) about 3 dB below at the centre of their band and quieter away from
it, because they keep only part of the sound.

## LoFi, pads 14–16

The LoFi makes the sound coarser, with fewer level steps, and holds each sample
for more than one sample period:

| Pad | Effect while held |
| --- | --- |
| 14 | Light LoFi: 12-bit steps, each sample held twice |
| 15 | Medium LoFi: 8-bit steps, each sample held 4 times |
| 16 | Strong LoFi: 5-bit steps, each sample held 4 times |

Before the hold, pads 15 and 16 pass the sound through a low-pass at 2.7 kHz,
so hi-hats do not turn into clicks. They sound slightly darker and about 1.3 dB
lower than the dry signal.

## Moving from one pad to another

A filter starts from the sound already playing and comes in over about 15 ms.
The LoFi comes in over about half a millisecond, and every effect goes out in
about half a millisecond. Between two low-pass pads, or between the two
high-pass pads, the filter carries on with the new movement. Between LoFi pads,
the new setting starts at once. Any other change, between two band-pass pads,
between filter types or between a filter and the LoFi, passes through the dry
signal.

## Seven voices while PEr3 plays

While a PEr3 effect is active, playback uses up to seven voices. If eight
voices are sounding when you engage it, the oldest voice stops. Once the effect
has ended, eight voices are available again, and a new note can take the freed
slot. PErF, PErF., PEr4 and PEr5 keep all eight voices.
