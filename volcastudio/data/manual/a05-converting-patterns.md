# Converting your patterns to DataBeat OS 1.1

DataBeat OS 1.1 plays patterns in its own format only. VolcaStudio XL converts
into that format the patterns of the Korg firmware, of the earlier XL firmware
(LMX2) and of DataBeat OS 1.0 (LMX3).

Studio converts each memory exactly or leaves it as it is: nothing is
approximated, and no choice is made for you. It writes the result to a new
bank file and never changes the original.

## The order of the steps

**From DataBeat OS 1.0 or the earlier XL firmware:**

1. With that firmware still on the Volca,
   [take a backup](a04-patterns.md#take-a-backup), or use a bank you already
   saved.
2. [Convert the bank](#convert-a-bank).
3. [Install DataBeat OS 1.1](a07-firmware.md).
4. Open the converted bank and
   [restore the memories](a04-patterns.md#restore-memories).
5. Load a memory on the Volca and listen.

Installing firmware does not convert the memories stored on the Volca. If you
installed DataBeat OS 1.1 before taking a backup, take one now: a backup from
DataBeat OS 1.1 also carries memories in other formats, byte for byte, and
Studio converts them.

**From the Korg firmware:** the audio backup is a DataBeat OS function, so
Studio cannot take one from the Korg firmware. Install DataBeat OS 1.1, take a
backup, convert it and restore it. Korg patterns you already have in a bank
file convert directly.

## Convert a bank

Desktop App: **02 / Patterns → Convert to DataBeat OS 1.1…**. Browser App:
**03 Memory → Convert to DataBeat OS 1.1**.

1. Open the bank, or a backup just taken from the Volca.
2. Studio lists memories 1–10 and the current snapshot, each with its source
   and what will happen to it (Browser App: **Review the loaded bank**).
   Nothing is written yet. The sources read
   **original Korg pattern**, **earlier XL firmware (LMX2)**, **DataBeat OS 1.0
   (LMX3)**, **DataBeat OS 1.1 (LMX6)**, **empty memory** or **unsupported
   pattern format**.
3. For every part that waits for an Echo spacing, choose one (see
   [your choice of spacing](#echo-spacings-dotted-14-and-one-bar-your-choice)).
4. Give the new bank a name and convert: **Convert and save as a new
   bank…** in the Desktop App, **Convert to a new bank** in the Browser App.
   Both apps propose the same name: the open bank's name followed by the
   new format, with a number added if a bank already has that name. Studio
   writes a new bank, keeps the original and opens the new bank.
   [Restore](a04-patterns.md#restore-memories) the memories from it.

What Studio can do with each memory:

| Memory | In the new bank |
| --- | --- |
| Ready to convert | Converted exactly |
| Already in the DataBeat OS 1.1 format | Copied unchanged |
| Empty | Copied unchanged |
| Needs a spacing choice | Converted once every listed part has a spacing; until then copied unchanged |
| Refused | Copied unchanged, with every reason listed |

"Copied unchanged" means byte for byte: the new bank holds that memory exactly
as the old one did. Studio then sums up what it converted, what it left
unchanged, what waits for a choice and what it refused, with the reasons.

When no memory converts, because they are all empty, already in the
DataBeat OS 1.1 format, refused or waiting for a choice, Studio writes no new
bank and says so.

## What each pattern keeps

**From DataBeat OS 1.0.** The converted memories sound as they did. Every step
starts with its Echo on spacing A and its Ratchet as the part, bars 9–16 repeat
bars 1–8, and spacing B of each part starts equal to spacing A. Echo spacings
keep their durations: 1/2, 1, 2, 3, 4 and 8 steps become pads 1, 3, 5, 6, 7
and 8. Steps switched off in a 1.0 pattern stay off, and AStP changes them.

**From the earlier XL firmware.** Each step keeps the bars it plays in. The same
bars can carry a different P number on DataBeat OS 1.1: compare the bars in the
[Predictability table](b03-predictability-bars-time.md#predictability-choose-which-bars-play-a-step).
The part's four-bar filter repeats through the sixteen bars of DataBeat OS 1.1.
Echo and Ratchet then convert as for DataBeat OS 1.0.

**From the Korg firmware.** Notes, sounds, knob settings and recorded motion
stay exactly as they were. The DataBeat OS settings start neutral: every step
plays in every bar, no echoes, one hit per note.

## Echo spacings dotted 1/4 and one bar: your choice

DataBeat OS 1.0 has two Echo spacings with no equivalent in DataBeat OS 1.1:
dotted 1/4, six steps, and one bar, sixteen steps. For every part that uses
one, Studio shows a spacing selector with no value set, and proposes none.

| Pad | Spacing | Steps |
| --- | --- | --- |
| 1 | 1/32 | 1/2 |
| 2 | 1/16 triplet | 2/3 |
| 3 | 1/16 | 1 |
| 4 | 1/8 triplet | 4/3 |
| 5 | 1/8 | 2 |
| 6 | Dotted 1/8 | 3 |
| 7 | 1/4 | 4 |
| 8 | 1/2 | 8 |

Your choice changes where that part's echoes fall. Two echoes on dotted 1/4
come six and twelve steps after the note; on 1/4 they come four and eight steps
after it, on 1/2 eight and sixteen. Your choice becomes both spacing A and
spacing B of that part. A part with 0 echoes plays dry whatever spacing you
choose; the spacing counts once you add echoes on the Volca.

A memory converts only when every listed part has a spacing. Leave one empty
and that memory goes into the new bank unchanged, listed as waiting for a
choice. When you are ready to choose, convert the new bank: the memories
already converted stay as they are.

A memory that Studio refuses for another reason gets no spacing selector, even
if it also uses one of these spacings: a choice would not make it
convertible.

## What Studio refuses, and why

A refused memory goes into the new bank unchanged. Studio lists every problem
in it, with the part and the step.

- **Recorded knob motion that DataBeat OS 1.1 cannot store.** Some values of
  recorded motion have no place in the DataBeat OS 1.1 format. Converting them
  would change the motion, so Studio refuses the memory.
- **Data that does not match its own format**, such as a damaged pattern or
  settings outside their range. Studio does not guess what such data meant.
- **A format Studio does not recognise.** The memory stays in the bank byte for
  byte.

No conversion leads out of DataBeat OS 1.1: a pattern in its format does not go
back to DataBeat OS 1.0 or to the Korg firmware. Keep your original backups.
For a conversion without the app window, see the
[command line](a10-command-line.md).
