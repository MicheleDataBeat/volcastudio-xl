# rb.ty: reverb, delay and freeze

Open rb.ty and turn SAMPLE/SELECT:

| Program | Effect |
| --- | --- |
| 0–2 | Native reverbs |
| 3 | Mono lo-fi delay |
| 4 | Freeze |

Only one of these programs runs at a time. LIVE can run alongside it. Delay and
freeze receive the mono effect send, not the whole stereo mix. A part whose
send is off stays audible directly but does not feed them.

The program, the delay/freeze duration, speed, direction and stop state are
live effect controls, separate from pattern storage. WRITE does not store them
or the captured audio. Opening rb.ty again keeps the current effect; changing
to another program clears its audio history. Changing to delay starts with two
steps; changing to freeze starts with one step, normal speed and no reverse.

## Try delay, then capture a loop

1. Choose a part with a sustained sound or a busy rhythm. Outside extension
   pages, turn STEP off. If its effect send is off, press FUNC, hold
   **PART >**, press that part's pad (1–10), release PART > and turn FUNC off.
   This toggles the send: do it only if you need to turn the send on.
2. Set REVERB MIX near the middle. Open rb.ty, choose **3**, start the
   sequencer and press **pad 2** for a two-step delay.
3. Choose **4** and press **pad 4**. Freeze records four steps starting at the
   next step boundary, then repeats them. Use a sound that continues through
   that window: a short capture between sparse notes can record silence.
4. Try pads **9–12** to change that same fragment. Press transport Stop to hear
   it without the sequencer. Lower MIX to zero and raise it again: the fragment
   is still there.
5. Press **pad 5** to stop the frozen loop.
6. To record another fragment and resume, start the sequencer and press one of
   **pads 1–4**. Speed, reverse and MIX do not restart a pad-5 stop.

## Duration and freeze controls

Pads 1–4 select one, two, three or four straight steps: a sixteenth, eighth,
dotted eighth or quarter note. At 120 BPM these last 125, 250, 375 and 500 ms.
Longer windows reduce the storage sample rate; tempo-change artifacts are part
of the lo-fi effect.

In freeze, pressing any of pads 1–4 requests a new recording at the next step
boundary, even if that duration is already selected. The sequencer needs to be
running for a new capture.

| Freeze pad | Action |
| --- | --- |
| 1–4 | Choose a duration, record a new fragment and resume after a pad-5 stop |
| 5 | Stop the loop and cancel a pending recording; keep program 4 selected |
| 9 | Play the existing fragment at half speed |
| 10 | Play it at normal speed |
| 11 | Play it at double speed |
| 12 | Toggle its playback direction |

Pads 9–12 change the existing fragment, also while the sequencer is stopped.
They do not record another one. Pad 15 lights while a recording is pending; pad
16 shows an unavailable clock or capture window. A request that cannot be
carried out leaves the last valid audio state in place.

## Freeze, MIX and transport

With freeze, REVERB MIX adds the frozen loop to the direct sound. At zero, only
the direct sound is heard. Turning MIX down does not stop or erase the
recording; raising it brings that same loop back. You can capture at MIX zero.
A note with Time, Echo or Ratchet enters the capture at full send, like the
other notes of a part whose send is on. Programs 0–3 keep their native
MIX/send behaviour.

Transport Stop keeps an active frozen loop playing. Start requests another
capture with the selected controls. A pad-5 stop stays stopped through
Stop/Start, page exit and speed/reverse changes; resume with a new recording
from pads 1–4. Switching to another program and back to 4 also starts a new
capture; reopening rb.ty does not.

An audio backup clears the effect history. Delay resumes empty. An active
freeze needs a new capture with the selected controls; a pad-5 stop remains
stopped.
