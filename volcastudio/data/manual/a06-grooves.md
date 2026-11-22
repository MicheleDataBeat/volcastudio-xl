# Grooves

A groove template moves the steps of a part slightly earlier or later, with
the same −15…+15 values you set on the
[tIME page](b03-predictability-bars-time.md#time-move-a-step-earlier-or-later),
each unit 1/32 of a step. Studio has 270 named templates over 217 timing
profiles: MPC3000, Dilla-inspired instrument grids, analytical straight,
quintuple, sextuple and septuple swings, and two D'Angelo selections. A
template holds timing values and nothing else, and the Volca plays it with its
ordinary Time, without any extra effect.

Compare templates with the Volca's SWING at 0. Swing set on the Volca adds to
the template, and editing Time on the Volca later edits the groove.

## Preserve or start empty

- **Preserve** changes only the sixteen Time values of the parts you assign.
  Notes, samples, Predictability, motion, bar filter, Echo, Ratchet, loop,
  scales and everything else stay. It needs a bank with a copy of every memory
  you select.
- **Reset + groove** starts from empty patterns in the DataBeat OS 1.1 format
  and applies the templates. It needs no bank and no backup.

A Korg pattern takes the DataBeat OS 1.1 format exactly when you save it with a
groove: apart from that, only its timing changes. A memory from DataBeat OS 1.0
or from the earlier XL firmware is refused: grooves never convert formats, so
[convert the bank](a05-converting-patterns.md) first.

## Apply a groove

The same template choices apply to every memory you select. For different
grooves in different memories, repeat the work with another selection.

Desktop App, **03 / Grooves**:

1. Open a pattern bank for Preserve, or tick Reset + groove.
2. Choose the memories: **Clear selection** then one or several, or
   **All 10 patterns**.
3. Choose a template for each part. Type in a template list to search it.
4. **3 / Apply templates & save bank…** writes a new bank. Nothing is sent yet.
5. Choose the output wired to SYNC IN, then **4 / Send saved groove bank to
   Volca…** and confirm the memories shown.

Browser App, **04 Movement**:

1. **Pattern source**: **Stored memories** (tick them, or **All 10
   patterns**), or **Current snapshot from the loaded bank** with one
   **Destination memory** 1–10.
2. Choose **Preserve** or **Reset + groove**, then a template for each part.
3. **Review change plan** shows destinations and templates without saving.
4. Enter a new bank name and **Apply templates & save bank**.
5. **Send saved groove bank to Volca…** and confirm.

**Sending replaces the selected memories on the Volca.** A bank saved earlier
can replace edits you made since: back them up first. Changing the plan after
saving disables sending until you save again.

When you start from a loaded bank, the Browser App also saves a complete
`.rollback.vspatterns` copy of the bank you opened, current snapshot included.
Edits made on the Volca after that bank was saved are not in it.

## Browse the catalogue

Browser App, **Groove catalogue**: choose a **Category** or search by name.
**Timing profile** groups the templates that give the same sixteen values. The
table shows each step's value and marks it **measured**, **reconstructed** or
**analytic**, with the source and its unrounded timing below. **Use for part**
and **Use this template** fill a part's choice; browsing alone changes nothing.

Template sources: Samples From Mars, Kit Maker and pATCHES. The catalogue holds
only their timing values, with none of their audio or MIDI files.
