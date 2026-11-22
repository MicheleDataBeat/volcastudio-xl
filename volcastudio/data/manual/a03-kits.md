# Kits

A kit is up to **100 samples** within the Volca's budget of about
**65 seconds**. Studio saves each kit as independent copies of its samples, in
the slot order you choose, and sends it to the Volca.

## Build a kit

- **Order.** Put the samples in slot order. Browser App: **↑ ↓**, **Alt+↑/↓**
  or drag; **Delete** removes. Desktop App: the order and remove controls of
  the kit panel.
- **Budget.** The meter counts slots and seconds of the final audio, after any
  change of pitch. Over 100 samples or 65 seconds it turns red and Studio
  refuses to save. A single sample longer than 65 seconds is refused.
- **Name and save.** Browser App: type a kit name (lowercase, for example
  `dusty-breaks`) and **Save as new kit**. Desktop App: enter a name and
  **Save independent kit**; **Ctrl+S** saves.

Studio keeps the kit you are building between sessions: the Desktop App
reopens its draft at the next start, and the Browser App keeps its workbench.
A draft points to files in your libraries; only a saved kit holds its own
copies of the audio.

## Change pitch

Varispeed changes pitch and length together, like tape speed: a sample raised
by 12 semitones plays at double speed and lasts half as long.

- Select one or more kit rows, press **J** to lower or **K** to raise, type
  0–99 semitones and press Enter. Zero changes nothing. A second change adds to
  the total, shown beside the sample (for example **−7** or **+12**). Studio
  never overwrites your source files.
- **Make ×2 variant** adds a version one octave higher and half as long, and
  keeps the original. In the Browser App the shortcut is **Ctrl+D** (**⌘+D** on
  a Mac).

Key alignment brings the samples you choose to the pitch class of a reference
sample, with the nearest shift between −6 and +5 semitones.

- Desktop App: **Align kit keys…**, choose the reference in **Master key**,
  tick the samples to move and press **Align selected**.
- Browser App: **Align keys…**, choose the reference in **Master key** and
  select the samples to move; Studio proposes the shifts.

When the note in a file name and the note Studio hears disagree, you pick
**Filename** or **Measured** for that sample. Samples with no clear note stay
as they are, unless you set a shift by hand. Nothing changes until you press
**Accept aligned kit** (Desktop App) or **Accept proposal** (Browser App).

Alignment matches a pitch class only: it does not change major to minor or
reharmonize chords and melodies. Listen to the result before you save. On the
Volca, [SCAL](b06-scale-pitch-eg-zones.md#scal-keep-speed-on-a-scale) then
maps SPEED to a scale from each sample's own pitch.

## Send a kit

**Sending clears all 100 sample slots on the Volca before loading the kit.** A
pattern backup does not contain sample audio, so keep the audio of anything you
want to load again.

1. Wire the transfer output to SYNC IN (see
   [before you start](a01-before-you-start.md#cables)).
2. Desktop App: **Send saved kit…**. Browser App: **Send saved kit to Volca…**.
   Studio prepares the signals and shows a summary.
3. Confirm: **Clear & send** in the Browser App, the confirmation dialog in the
   Desktop App.
4. After **Signals sent**, check the samples and their order on the Volca.

**Check signals offline** prepares and checks every signal without opening an
audio device or sending anything. A kit with unsaved changes cannot be checked
or sent: save it first.

## Open, archive and move kits

- **Open a saved kit.** Desktop App: **Open saved kit…** (Ctrl+Shift+O).
  Browser App: **02 Commons**. **Save changes** (Desktop App) or replacing the
  opened kit (Browser App) archives the previous version first.
- **Archive.** **Move to archive…** takes a kit off the list and keeps it in
  Studio's archive. Restoring an archived version never overwrites a kit with
  the same name.
- **Move to another computer.** Browser App, **02 Commons**: **Export ZIP**
  saves a kit byte for byte; **Import kit ZIP** creates a new kit from it.
- **Keep the transfer signals.** Browser App: **Download SYRO files…** and
  **Prepare download** save a ZIP with the clear and upload WAVs. These are
  data signals: playing the clear signals into SYNC IN erases all 100 slots.
