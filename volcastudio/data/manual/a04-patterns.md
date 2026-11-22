# Pattern backup and restore

A **bank** is a file with the Volca's ten pattern memories and, when it comes
from a backup, a separate snapshot of the pattern that was in use. Studio
restores patterns in the **DataBeat OS 1.1 pattern format**. Sample kits and
global settings are separate from pattern banks.

On the Volca, your edits change the pattern in use, and WRITE saves it to a
memory. A complete backup keeps the stored memories and also the current
pattern, with edits you have not saved with WRITE.

## Take a backup

You need DataBeat OS on the Volca, a USB-MIDI interface from the computer to
the Volca's **MIDI IN**, and a cable from the Volca's **headphone** output to a
computer audio input. Choose an input without automatic gain, noise
suppression or effects.

1. Desktop App, **02 / Patterns**: **Capture pattern backup…**. Browser App,
   **03 Memory**: type a name, **Capture backup**, then **Start capture**.
2. The Volca stops playing and sends its patterns as sound. Leave its controls
   alone for about two minutes.
3. Studio saves the bank only when the ten memories and the current snapshot
   all arrive complete. An interrupted or damaged recording saves nothing.

On macOS, allow the app to use the microphone the first time. **Decode
recorded backup…** (Desktop App) or **Decode a recording…** (Browser App)
turns a complete recording of an earlier backup into a bank; it does not ask
the Volca for a new one.

A backup holds patterns only: no sample audio, global settings, songs, LIVE
gestures or captured effect audio. A backup can hold memories in different
formats, and Studio keeps each one byte for byte.

## Open a bank

Desktop App: **Open bank** (Ctrl+O). Browser App: open a saved bank in
**Memory**, or **Open a file…**. Studio shows each memory with its format.
Memories in the DataBeat OS 1.1 format can be restored. Memories from DataBeat
OS 1.0 or from the earlier XL firmware stay in the bank as they are and are not
restored: convert the bank first, see
[converting your patterns](a05-converting-patterns.md).

Studio never overwrites a bank file. A new backup gets a name that starts with
the format of its contents (for example `mixed-`), then the source name and the
time. Browser App: **Download copy** saves the bank file for another computer.

## Restore memories

**Restoring replaces the memories you select on the Volca.** Edits made on the
Volca since that backup are lost. Sample audio and global settings stay as they
are.

1. Open the bank. Desktop App: **Select compatible memories**, or tick the
   memories. Browser App: tick them, or **All compatible**.
2. Choose the output wired to SYNC IN and **Restore selected memories…**.
3. Read the destinations in the confirmation and confirm.
4. After **Signals sent**, select a restored memory on the Volca and listen.

## Restore the current snapshot

The snapshot of the pattern that was in use goes to a memory only when you
choose one. Desktop App: **Restore current snapshot…**, then a memory 1–10.
Browser App: **Restore snapshot…** and its destination. Select that memory on
the Volca afterwards: the restore changes the stored memory and leaves the
pattern in use as it is.

## Start from empty patterns

A reset creates empty patterns in the DataBeat OS 1.1 format: no notes and no
motion, every step plays in every bar, Time at zero, no echoes, one hit per
note, chromatic scale and the loop OFF. The ordinary controls go back to the
Korg defaults.

- Desktop App: enter the memories to clear and **Reset memories + current
  buffer…**. Studio sends the memories through SYNC IN, then resets the pattern
  in use over MIDI, so choose **Select MIDI output** first.
- Browser App: **Create neutral patterns** prepares them offline; restore them
  like any bank. *Also reset the current edit buffer through MIDI* clears the
  pattern in use on the Volca after the memories, discarding its unsaved edits.

## Keep the restore signals

Browser App: **Download selected SYRO files…**, or **Download snapshot SYRO…**
after choosing the snapshot's destination, saves a ZIP without playing
anything. These are data signals: played into SYNC IN, they replace the
memories they name.
