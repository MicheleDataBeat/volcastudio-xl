# LIVE: effects you hold

Select a part, open LIVE and hold a pad. The effect plays while you hold it.
LIVE gestures are not stored in the pattern. LIVE opens on **PErF**, the first
of five pages.

## PErF: the first page

Pads 4–7 affect only the selected part. The others affect all parts or the
stereo master, as listed.

| Pad | Effect |
| --- | --- |
| 1 | All sounding voices one octave down, at half playback speed |
| 2 | All sounding voices one octave up, at double playback speed |
| 3 | Master gate: silence the stereo output in the second half of each swung step |
| 4–7 | Selected-part beat repeat at 1/8, 1/16, 1/32 or 1/64 |
| 8 | Vinyl stop, 1/2 note; return at the next qualifying sequenced note |
| 9 | Vinyl stop, 1/4 note; return at the next qualifying sequenced note |
| 10 | Vinyl stop, 1/8 note; return at the next qualifying sequenced note |
| 11 | Vinyl stop, 1/16 note; return at the next qualifying sequenced note |
| 12 | Backcue, 1/2 note; return at the next qualifying sequenced note |
| 13 | Backcue, 1/4 note; return at the next qualifying sequenced note |
| 14 | Backcue, 1/8 note; return at the next qualifying sequenced note |
| 15 | Backcue, 1/16 note; return at the next qualifying sequenced note |
| 16 | Scratch: repeated 1/16 braking with decreasing volume |

Only one LIVE effect runs at a time. Pressing a new pad replaces the current
effect. Releasing that pad does not bring back an older one you are still
holding. If several new pads arrive together, the lowest-numbered one wins.

## Turn the LIVE pages

In LIVE with STEP off, turn SAMPLE/SELECT clockwise to move through:

**PErF → PErF. → PEr3 → PEr4 → PEr5**

Turn counterclockwise to go back. Each click moves one page. More clicks past
PErF or PEr5 do nothing. With STEP on, SAMPLE/SELECT keeps setting the loop
passes. With MUTE or MEMORY held, it does not change the page.

Changing page ends the effect you are holding. A pad still down does not start
the new page's effect: release it and press again. LIVE always opens on PErF.
FUNC leaves every page in the same way.

MUTE, MEMORY and STEP return you to the LIVE page you were on. REC opens AStP;
REC there returns to that same LIVE page. PART < and PART > still choose the
part, without selecting a different LIVE page. The FUNC light blinks and the
pad of the running effect is lit on every LIVE page.

The other pages: [PErF.](b07-live-perf-dot.md),
[PEr3](b07-live-per3.md), [PEr4 and PEr5](b07-live-per4-per5.md). MUTE,
MEMORY, STEP and REC inside LIVE: [LIVE controls](b07-live-controls.md).

## Octaves and beat repeat

Pads 1–2 change the sounding voices at once, fading tails included. They keep
each note's pitch envelope and SPEED settings. Release to go back to ordinary
speed: samples continue from where they are rather than restarting. Reverb,
delay and freeze audio already captured keeps its own rate. Samples still stop
at their endpoints.

Beat repeat starts at the next step boundary and follows swing. While you hold
it, it replaces the selected part's sequenced hits, echoes and ratchets, using
that part's current sound settings. Other parts keep playing. Mute, voice
limits and hi-hat exclusion still apply. Missed subdivisions are skipped.

## Vinyl stop and backcue

**Vinyl stop, pads 8–11**, slows each voice to zero in its current direction: a
sample playing forward keeps moving forward, a sample already in reverse keeps
moving backward. **Backcue, pads 12–15**, reverses each voice's direction while
slowing it to zero. Both use the same four braking lengths:

| Note length | At 120 BPM |
| --- | --- |
| 1/2 | 1000 ms |
| 1/4 | 500 ms |
| 1/8 | 250 ms |
| 1/16 | 125 ms |

The length uses the clock at the moment you press the pad, before swing. The
sequencer must be running and a usable clock must be available.

Release before the brake finishes to get ordinary playback back at once. After
a complete brake, the output waits for the next qualifying original sequenced
note. That note must:

- pass Predictability and the part's bar filter;
- belong to an enabled, unmuted part;
- have an available sample and nonzero volume;
- survive the exclusive hi-hat rule.

The return happens at that note's scheduled time, including its Time offset.
Echoes, ratchets, manual triggers and beat repeat do not trigger the return.
The automatic return can happen while you still hold the pad: release it and
press again to start another brake.

When this Volca runs on its own clock, a long brake on a busy pattern can
overload it. The Volca then catches up at once: MIDI clock and **SYNC OUT**
stay on time, the steps that fall inside the catch-up stay silent, and after
the brake the pattern is back on its original bar.

## Scratch

Pad 16 restarts a braking ramp every straight 1/16 while you hold it. The
master volume falls through 100%, 87.5%, 75%, 62.5%, 50%, 37.5%, 25% and 12.5%
over the first eight cycles, then reaches zero. The effect stays active and
silent while you hold it.

Release to wait for the next qualifying original sequenced note, with the same
conditions as for vinyl stop. Even a short scratch press waits for that note
after release. When that note arrives, ordinary direction, speed and volume
come back.
Scratch acts on the voices playing at that moment: it does not record a loop,
reset sample positions or restart voices that have ended.

## Endpoints, loops and leaving LIVE

A voice that reaches its sample endpoint ends normally; returning from a LIVE
effect does not restart it. Backcue can move a non-looped slice before its
selected start, within the original sample. Looped slices keep their bounds.
Scratch's volume change affects the stereo master, effect tails included.

Leaving LIVE, changing page in LIVE, turning STEP on, pressing Stop, loading a
pattern, initializing or starting an audio backup cancels LIVE and restores
ordinary playback without waiting for a musical boundary. In a song, a position
with another memory is a pattern load; a position with the same memory is not.
LIVE effects do not change the saved notes or motion. They keep the intra-bar
loop and its remaining passes, as described in
[when a loop change takes effect](b05-active-steps-and-loop.md#when-a-loop-change-takes-effect).
Global mutes stay separate from the effect you are holding.
