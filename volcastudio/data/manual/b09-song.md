# SonG: play memories in a chain

A song plays pattern memories one after another, one pass of the pattern each,
and starts again from the first. For example, positions 1, 2 and 3 with memory
1 and position 4 with memory 2 play memory 1 three times, memory 2 once, then
start over.

## Build a song

1. Choose the memory to start with, as usual with MEMORY and a pad.
2. Open SonG. With no song the display shows SonG and the pads are dark.
3. Press pad 1. Position 1 takes the memory in use and the display shows, for
   example, `01.03`: position 1, memory 3.
4. Press pad 2 to add position 2 with the same memory, then turn SAMPLE/SELECT
   to choose its memory, 1–10. Add positions the same way, up to sixteen.

The lit pads are the positions. A position's pad selects it; the next pad adds
a position with a copy of the last memory; pads further on do nothing, so the
positions always stay in a row. To remove a position, select it and turn
SAMPLE/SELECT below 1: the following positions move back. Removing the only
position ends the song.

## Play it

When stopped, pad 1 sets up the song at once and Play starts it; while playing,
the song takes over when the current pattern ends. The playing position
blinks. Changes you make while it plays apply from the next position. Leaving
the page keeps the song: SonG is where you arrange it, and you play it from
LIVE and the other pages.

Play starts the song from position 1. Stop keeps the position, and the next
Play starts again from position 1. MIDI Continue goes on from where it stopped.

**During a song everything works as with a pattern**: STEP and the notes, MUTE,
PART < and PART >, REC, the knobs and MIDI control changes, the pads,
SAMPLE/SELECT, LIVE with MUTE and MEMORY held, the loop and every extension
page. Edits change the memory in use.

## What happens at each new position

- **The same memory keeps playing** without reloading, as when a pattern
  repeats: your edits, mutes, knob moves, a LIVE effect and the loop carry on.
- **Another memory loads** as MEMORY and a pad would: the running LIVE effect
  ends, and the parts, mutes and knobs are the new memory's. Unsaved edits of
  the memory you leave are lost when it loads again from its saved copy: keep
  them with WRITE and that memory's pad first.
- Bars keep counting through the song, so Predictability and the bar filter
  follow the song's bars, not each memory's.

**Pattern mutes and the loop belong to each memory.** A memory's part mutes and
its loop are what WRITE saved. For example, positions 1–3 have memory 2 and
position 4 has memory 4. Mute a part outside LIVE while memory 2 plays: that
pattern mute stays through positions 1–3. Memory 4 arrives with its own pattern
mutes. When memory 2 loads again, it brings its saved mutes; unsaved changes
are gone. The loop follows the same rule.

**Global mutes stay across those changes.** Set them with MUTE held in LIVE or
on **GLob**. They silence the part even when the new memory lets it play. WRITE
saves the pattern mutes and the loop; it does not save global mutes.

## Save and recall

- **WRITE + pad 11–16** saves the song in song slot 1–6 and selects it, when
  stopped or while the song plays; playback goes on.
- **MEMORY + pad 11–16** recalls it, at once when stopped, at the end of the
  pattern while playing. These are the Volca Sample's own six song slots: songs
  already saved there are recalled as songs and shown as they are, gaps
  included.
- **WRITE + pad 1–10** saves the pattern in use to that memory, also during a
  song: at once when stopped, at the next step while playing. The song goes on.
- **MEMORY + pad 1–10** loads that memory and ends the song: at once when
  stopped, at the end of the bar while playing.
- Recalling a song turns REC off and leaves STEP as it is.

A save takes a short while. If the song reaches a position with another memory
while a save runs, that position keeps playing the current memory; the
following positions follow the usual rule.

The six songs, memory 10 and the global settings share one area of memory,
which every save of a song or of memory 10 rewrites. As on the standard Volca
Sample, do not switch the Volca off during a save.
