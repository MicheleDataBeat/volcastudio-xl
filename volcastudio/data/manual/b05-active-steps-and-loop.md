# Active steps and the intra-bar loop

## Active steps: shorten the cycle

Switch off step 5 and step 6 comes right after step 4: the cycle gets shorter.
With three steps off the cycle lasts 13 steps.

Open **AStP**, after SonG in the menu. The lit pads are the steps that play.
Press a pad to switch its step off or on again; press several pads together to
switch them all. You hear the change at once, also while the pattern plays.
The last step left on does not go off, as on the standard Volca Sample.
SAMPLE/SELECT does nothing here, and PART < and PART > change nothing on this
page: the active steps belong to the whole pattern, all ten parts together.

The notes of a step that is off stay in the pattern: switch the step on again
and they come back.

Echo and Ratchet follow time, not steps: an echo one step after step 4 sounds
together with step 6 when step 5 is off, and a ratchet still divides its own
step. The intra-bar loop ends on the last active step inside it: LooP 1–8 with
step 8 off repeats a cycle of 7 steps.

For example, set LooP 1–8 with three passes, then switch off step 8 in AStP:
the pattern plays 1–7 three times, then 9–16, an odd phrase of 29 steps.

WRITE saves the active steps in the pattern. In a song each memory brings its
own active steps, as its mutes and loop do: changes made without WRITE are lost
when another memory loads.

From LIVE, **REC** opens AStP, and REC in AStP goes back to LIVE: see
[REC: jump to the active steps](b07-live-controls.md#rec-jump-to-the-active-steps).

## Intra-bar loop: repeat part of the pattern

Steps 1–8 with three passes play `1…8, 1…8, 1…8, 9…16`.

Open LooP, then hold the first and last steps you want to repeat. If you hold
more than two pads, the outermost ones set the interval; one pad selects a
single-step loop. Turn SAMPLE/SELECT for 1–16 total passes, or below 1 for OFF.
Inside LIVE, STEP on gives you the same controls without leaving the page: see
[setting the loop from LIVE](b07-live-controls.md#set-the-loop-from-live).

One pass adds no repeat. OFF keeps the interval visible without repeating it.
New patterns start with steps 1–8, a pass count of three and the loop OFF.
Interval, count and the ON/OFF choice belong to the current pattern.

### When a loop change takes effect

Loop edits take effect after the next boundary the sequencer has already
selected. Notes moved early can finish a return that was already prepared. An
interval with no enabled steps is bypassed. A pending pattern or song change
takes priority. Stop/Start and pattern load rearm the loop from the current
pattern's settings. In a song, the next position starts after the complete
expanded phrase; a position with the same memory keeps the loop running,
another memory rearms it from that memory's settings.

Saving with WRITE and taking an audio backup briefly suspend the loop, then
rearm it, unless an explicit cancellation has disabled that return. Saving
does not cancel a LIVE effect you are holding. LIVE presses, replacements and
releases keep the loop interval and remaining passes. Enabling a loop or
changing an enabled loop cancels LIVE.
