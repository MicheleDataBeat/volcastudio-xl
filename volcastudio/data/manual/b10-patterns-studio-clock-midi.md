# Patterns, clock and MIDI

## The DataBeat OS 1.1 pattern format

DataBeat OS 1.1 stores patterns in its own format. A pattern in another format
does not play, save or take knob edits: convert it first with VolcaStudio XL.
The Volca still has ten pattern memories. Loading a factory pattern gives you
an empty pattern.

Converted from DataBeat OS 1.0, patterns sound as they did. Every step
starts with its Echo on spacing A and its Ratchet as the part, bars 9–16 repeat
bars 1–8, and spacing B of each part starts equal to spacing A. Echo spacings
keep their durations: 1/2, 1, 2, 3, 4 and 8 steps become pads 1, 3, 5, 6, 7
and 8. Steps switched off in a 1.0 pattern stay off, and AStP changes them.

The dotted 1/4 and one-bar spacings of DataBeat OS 1.0 have no equivalent in
DataBeat OS 1.1. VolcaStudio XL lists every part that uses one of them, and
you choose a new spacing for each; until you do, that memory is not converted.
Studio keeps the original bank and saves a new one. The whole procedure is in
[converting your patterns](a05-converting-patterns.md).

## What a backup holds

A complete audio backup contains the ten stored pattern memories and a
separate snapshot of the pattern in use, including edits you have not saved
with WRITE. A backup can contain memories in different formats; select the
compatible ones. Restoring the current snapshot to a memory needs an explicit
destination. Restoring a bank does not convert its format.

Pattern backups do not contain sample audio, global settings, songs, LIVE
gestures or captured effect audio. Keep your sample library and your original
backups. The steps in VolcaStudio XL are in
[pattern backup and restore](a04-patterns.md).

## Clock and MIDI

When this Volca runs on its own clock and a long vinyl stop or backcue
overloads it, the Volca catches up at once. The steps that fall inside the
catch-up stay silent, and after the brake the pattern is back on its original
bar, with no rushed or added notes. MIDI clock and **SYNC OUT** stay in time
with the pattern, so a machine following this Volca stays with it too.

**Data bytes without a status are ignored.** A MIDI message starts with a
status byte (note on, control change and so on) followed by its data bytes; a
sender may keep sending data after one status (running status). If the Volca
receives data bytes before any status, for example when you switch it on while
a sequencer is already streaming notes, it ignores them until the next status
byte, as MIDI 1.0 asks, and plays from there. The Korg firmware stored them
past the end of its message buffer and could overwrite memory the panel uses.

VolcaStudio XL uses MIDI to request an audio pattern backup and, if you choose,
to reset the current edit buffer.
