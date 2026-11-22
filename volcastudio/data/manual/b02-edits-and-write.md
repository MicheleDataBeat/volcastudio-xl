# Editing, saving and the extension pages

## Your edits play at once

**Your edits change the pattern in use.** Keep playing, leave an extension page
and come back to it: you do not need WRITE to hear a change. Changes follow the
timing of the notes and effects they control. Notes already prepared for
playback may keep their previous settings; loop changes follow the
[loop rules](b05-active-steps-and-loop.md#when-a-loop-change-takes-effect).

For example, give a kick step P.03, leave PrEd and play: the kick already
follows that choice. Press WRITE when you want to recall this version of the
pattern from a memory later.

**LOOP, REVERSE and a part's effect send act at once, saved or not.** Turn one
of them on or off and the part's next note follows it, including a note that
Time moves and a note with Echo or Ratchet. Echoes and ratchet hits keep the
switches of their own note. A note that Time moves earlier is prepared 15/32 of
a step before its step, so a switch pressed in that last stretch (about 80 ms
at 88 BPM) reaches the following note. When another memory loads, an early
note of its first step already plays with the switches saved in the memory
that arrives.

## WRITE saves the whole pattern

WRITE saves the whole pattern to a memory, as on the standard Volca Sample. The
extra functions apply as you set them, without WRITE. Because FUNC stays on
after one press, the save completes even if FUNC is still on or you enter an
extension page while it runs.

| Setting | Applies to |
| --- | --- |
| Predictability, Time | Each step of each part |
| Echo state and Ratchet hits for a step (STEP on) | Each step of each part |
| Bar filter, Echo (number, spacings A and B), Ratchet, scale | The selected part |
| Intra-bar loop | The whole pattern |
| Active steps | The whole pattern |
| Pattern mutes (MUTE and a pad outside LIVE) | Each part; saved in the pattern |
| Global mutes (MUTE held in LIVE, or GLob) | Each part across memories; not saved in the pattern |
| LIVE gestures | The current performance; not stored in the pattern |
| rb.ty program, delay/freeze duration and playback controls | The current effect; not stored in the pattern |
| Captured freeze audio | A temporary recording; not stored in the pattern |

WRITE saves every setting from the top of the table down to the pattern mutes.
Loading the memory brings them back: a part muted when you save stays muted
when you load that memory again.

Global mutes are separate. WRITE does not store them, loading a memory does not
change them, and they are all off when you switch the Volca on. Sample audio
and global settings are separate from pattern memories.

## Open and leave a page

FUNC stays on after one press. Press it again to turn it off.

1. Select the part you want to edit.
2. Press FUNC to turn it on.
3. Turn SAMPLE/SELECT to choose an extension page.
4. **Press FUNC again to enter that page.**

To leave a page, press FUNC: you are back at page selection with FUNC on.
Press FUNC once more to return to the ordinary controls.

While you choose a page, the FUNC light stays on. Inside a page it blinks; in
LIVE the MUTE light blinks too.

Inside a page, **PART <** and **PART >** still change the part, and the page
follows it: the display stays on the page and shows the new part's values (the
bar filter shows its number), and LIVE beat repeat uses the new part from the
next pad press.

LIVE is the first page in the menu and opens on PErF. Turn SAMPLE/SELECT
inside LIVE to reach PErF. with a point, then **PEr3**, **PEr4** and **PEr5**:
see [turning the LIVE pages](b07-live.md#turn-the-live-pages).

If you start WRITE (FUNC + MEMORY) while choosing a page, entering the page
cancels it, as pressing FUNC does on the standard Volca Sample. Its lights stop
blinking and nothing is saved.

With FUNC on, STEP and PLAY do what they do without FUNC: STEP turns STEP
editing on and off, PLAY starts and stops. The step jump (FUNC + STEP) is not
available, and FUNC + PLAY stays PLAY: the active steps are on the
[AStP page](b05-active-steps-and-loop.md#active-steps-shorten-the-cycle). Active
steps already saved in a pattern play as saved, and AStP changes them again.

## The pages

| Page | SAMPLE/SELECT | Pads |
| --- | --- | --- |
| LIVE | With STEP off: five pages, from PErF to PEr5; with STEP on: OFF or 1–16 loop passes | Hold an effect; hold MUTE for global mutes; hold MEMORY to choose a pattern; with STEP on, set the loop |
| PrEd | Change Predictability for the steps you hold | Hold one or more steps |
| Bar filter | — | Toggle bars 1–16 |
| rb.ty | Choose reverb 0–2, delay 3 or freeze 4 | Set duration and control freeze |
| tIME | Change microtiming for the steps you hold | Hold one or more steps |
| ECho | Choose 0–4 extra hits; with STEP on and steps held, their Echo: OFF, A.--, b.--, b.01–b.04 | Pads 1–8 choose spacing A, pads 9–16 spacing B; with STEP on, hold steps |
| rAtC | Choose 1–4 hits within a step; with STEP on and steps held, their own hits | Pads 1–4 choose the same hit count; with STEP on, hold steps |
| LooP | Set OFF or 1–16 total passes | Hold the first and last steps of the loop |
| SCAL | Choose scale 0–15 | Pads 1–16 choose the same scales |
| SonG | Choose memory 1–10 for the selected position; below 1 removes it | Pad 1 starts a song; select a position or add the next one |
| AStP | — | Switch steps 1–16 on and off for the whole pattern; the lit pads are the steps that play |
| GLob | — | Pads 1–10 switch the global mutes of parts 1–10 |

## Pads on PrEd and tIME

With STEP on, PrEd and tIME show the selected part's programmed notes once you
have entered the page with the second FUNC press. The note map stays hidden
while you are still choosing a page with FUNC on.

On PrEd and tIME the pads select steps for that page's setting: they do not
add or remove notes. The other parameter knobs are suspended until you leave
the page, and a knob moved in the meantime can apply its current position when
ordinary control resumes. With STEP off, only the pads you hold are lit.

Outside extension pages, STEP editing keeps its ordinary role. With STEP and
FUNC both on, the pads still edit notes while FUNC changes the knobs'
functions. You land in this state when you leave LIVE with STEP still on after
setting the loop there: turn STEP off before pressing FUNC if you only want to
change page.
