# LIVE: mutes, patterns, loop and REC

Inside LIVE, four buttons reach other controls without the menu: MUTE held for
the global mutes, MEMORY held to choose a pattern, STEP for the loop and REC for
the active steps.

## Global mutes: silence a part across memories

Hold MUTE in LIVE and press the kick's pad: the kick stays muted as the song
moves through its memories. Press that pad again with MUTE held to remove the
global mute. If the current memory has its own kick mute, the kick still stays
silent.

On any LIVE page, hold **MUTE** and press pads **1–10** to switch the global
mutes of parts 1–10. Release MUTE to return to the page you were on.

A part is silent if it is muted in the pattern or muted globally. Removing a
global mute does not remove a mute saved in the pattern, and changing a pattern
mute does not change its global mute.

While MUTE is held, the pads show both kinds:

| Pattern mute | Global mute | Pad light |
| --- | --- | --- |
| Off | Off | Dark |
| Off | On | Steadily lit |
| On | Off | Blinking |
| On | On | Blinking in the opposite phase: lit while the pattern-only blinking pads are dark |

Muting a part cuts it as the ordinary mute does. Turning LEVEL does not make a
globally muted part audible. Removing the global mute does not restart a note
already cut: the next note can play if the pattern also allows it.

Global mutes stay through memory changes, song positions, Stop and PLAY. WRITE
does not save them. At power-on they are all off.

An effect already held when you press MUTE keeps running under its usual rules.
Release its pad to release the effect, even while MUTE is held; that pad does
not also switch a mute. A pad still down when you release MUTE does not start
an effect: release it and press again.

Outside LIVE, MUTE keeps controlling the pattern's ordinary part mutes.

## GLob: the global-mute page

Open **GLob**, after AStP in the extension menu. Pads 1–10 switch the same
global mutes, with the same lights as MUTE held in LIVE. Press FUNC to leave.
The global mutes stay as you set them.

## Choose a pattern without leaving LIVE

Hold **MEMORY** and press a pad to choose a pattern, as outside LIVE. LIVE stays
open. When stopped, the pattern loads at once. While playing, it takes over at
the next step, or at the end of the bar during a song, which ends the song.
Pads 11–16 choose song 1–6 as outside LIVE; a song starts when the current
pattern ends.

Loading the pattern ends the running effect, and its pad light goes out. A song
that moves to a position with another memory loads it in the same way; a
position with the same memory keeps the effect running. A pad still down when
you release MEMORY does not start an effect: release and press it again for a
new LIVE gesture.

While MEMORY is held, every pad you hold counts, including the pad of a running
effect. The highest pad 1–10 chooses the pattern. If you hold only pads 11–16,
the highest chooses the song. Each press or release while MEMORY is down
chooses again, and releasing MEMORY confirms the choice. Release the effect's
pad first when you want a lower pattern.

## Set the loop from LIVE

Press **STEP** inside LIVE to use the pads and SAMPLE/SELECT as on the LooP
page: hold the first and last steps of the interval, and turn SAMPLE/SELECT for
1–16 passes, or below 1 for OFF. The display and pad lights are LooP's, and the
STEP light stays on. Turning STEP on ends the effect you are holding, or one
still waiting to return, as leaving LIVE does.

Press STEP again to return to the effects. The loop keeps running with its
interval and remaining passes, and the effects play over it. A pad still down
when you turn STEP off does not start an effect: release it and press it again.

This is the pattern's own loop setting, the one LooP edits: WRITE saves it, and
it stays when you leave LIVE. Edits that LooP would refuse, for example while
WRITE is saving, are ignored here too.

With STEP on, MUTE and MEMORY still work as on the effect pages; release them
to return to the loop controls. A pattern you load keeps STEP on and shows its own
loop. Choosing a song with pads 11–16 also keeps STEP on, and during a song
STEP works as with a pattern.

As in ordinary STEP editing, turning a knob while you hold pads stores its
value in those steps of the selected part as step motion. Set the interval
first and release the pads before you use the knobs. With no pad held, a knob
changes the part as usual.

If you leave LIVE with STEP on, PrEd and tIME show the notes as usual, and LIVE
opens again with the loop controls.

## REC: jump to the active steps

On any LIVE page, press **REC**: the
[AStP page](b05-active-steps-and-loop.md#active-steps-shorten-the-cycle) opens at
once, without the menu, and REC stays off. Switch steps there, then press REC
again to return to the LIVE page you came from.

Opening AStP ends the effect you are holding, or one still waiting to return,
as leaving LIVE does. For example, with the kick on every beat and the hi-hat
on sixteenths: hold a beat repeat, let it go, press REC, switch off steps 13–16
(the cycle becomes 12 steps), press REC and you are back on the effects.

If REC was already on when you entered LIVE, the first REC switches it off as
usual and you stay in LIVE; the next one opens AStP. With MUTE or MEMORY held,
and outside LIVE and AStP, REC works as on the standard Volca Sample, apart
from step recording.

## Recording while playing

**Step recording is not available.** REC with FUNC on does nothing, so a FUNC
left on cannot turn a stopped Volca into step recording and rewrite a memory.
Recording while playing works as on the standard Volca Sample: turn REC on,
play, and the pads and knobs you play are recorded; REC armed while stopped
starts the sequencer from the first pad.
