# What DataBeat OS changes

DataBeat OS 1.1 runs on the first-generation Korg Volca Sample. At startup the
display scrolls **dAtAbEAt OS**. The functions DataBeat OS leaves as they are
work as Korg's owner's manual describes them: find it on
[Korg's volca sample download page](https://www.korg.com/us/support/download/product/0/370/).

VolcaStudio XL installs DataBeat OS: see
[installing DataBeat OS 1.1](a07-firmware.md). To go back to the Korg
firmware, switch the Volca on with **MEMORY + PLAY** and send the original Korg
updater from Studio: see
[go back to the Korg firmware](a08-back-to-factory-state.md#go-back-to-the-korg-firmware).

A **part** is one of the ten sound parts; a **step** is one of the sixteen
sequencer positions.

## Added to the Korg firmware

- Five pages of LIVE effects that play while you hold a pad: octaves, beat
  repeat, vinyl stops, backcues and scratches on
  [PErF](b07-live.md) and [PErF.](b07-live-perf-dot.md); moving filters and
  LoFi on [PEr3](b07-live-per3.md); thirty-two scratch gestures on
  [PEr4 and PEr5](b07-live-per4-per5.md).
- [Global mutes](b07-live-controls.md#global-mutes-silence-a-part-across-memories),
  which hold a part silent across memories and songs.
- [Predictability](b03-predictability-bars-time.md#predictability-choose-which-bars-play-a-step),
  with 24 choices over eight bars for each step, and a
  [bar filter](b03-predictability-bars-time.md#bar-filter-leave-a-whole-part-out-of-a-bar)
  of sixteen bars for each part.
- [Time](b03-predictability-bars-time.md#time-move-a-step-earlier-or-later), to
  move each step earlier or later.
- [Echo](b04-echo-and-ratchet.md#echo-quieter-hits-after-each-note) with two
  spacings, and [Ratchet](b04-echo-and-ratchet.md#ratchet-split-a-note-into-repeated-hits),
  for each part and for each step.
- The [intra-bar loop](b05-active-steps-and-loop.md#intra-bar-loop-repeat-part-of-the-pattern).
- [Scales, musical envelope lengths and sample zones](b06-scale-pitch-eg-zones.md).
- [Delay and freeze](b08-reverb-delay-freeze.md) next to the reverbs.
- [Songs](b09-song.md) built on the Volca, from up to sixteen memory positions.

## Moved or working differently

- FUNC stays on after one press, and the extension pages open from it. LIVE is
  the first page. See [opening and leaving a page](b02-edits-and-write.md#open-and-leave-a-page).
- The active steps (FUNC + PLAY on the Korg firmware) have their own page,
  [AStP](b05-active-steps-and-loop.md#active-steps-shorten-the-cycle). From LIVE,
  REC opens it.
- Inside LIVE, MUTE held sets the global mutes, MEMORY held chooses a pattern
  and STEP sets the loop. See [LIVE controls](b07-live-controls.md).
- Patterns are stored in the DataBeat OS 1.1 pattern format. Patterns from
  DataBeat OS 1.0 need converting first: see
  [patterns, clock and MIDI](b10-patterns-studio-clock-midi.md) and
  [converting your patterns](a05-converting-patterns.md).

## Not available

- The factory patterns: loading one gives you an empty memory. VolcaStudio XL
  can rebuild them from your own Korg updater: see
  [back to factory state](a08-back-to-factory-state.md).
- Step recording with FUNC + REC.
- The step jump with FUNC + STEP.
