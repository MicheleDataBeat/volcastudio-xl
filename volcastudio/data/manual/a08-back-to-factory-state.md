# Back to factory state

There are two ways back, and you can use either or both:

- keep DataBeat OS 1.1 and load the **Korg factory patterns**, rebuilt by
  Studio as a DataBeat OS 1.1 bank;
- put the **Korg firmware** back on the Volca.

Before either, take a [pattern backup](a04-patterns.md#take-a-backup) and
keep the audio of your samples. A backup holds patterns only.

## The Korg factory patterns on DataBeat OS 1.1

DataBeat OS 1.1 does not contain the factory patterns: loading one gives you an
empty memory. Studio rebuilds them from your own Korg 1.42 updater, the same
file it uses to build DataBeat OS. Studio ships no Korg data: the patterns come
from your copy of the updater, on your computer.

Your Korg 1.42 updater contains two sets of ten factory patterns: set 1 and
set 2. Each set becomes a bank of its own.

1. Have your Korg 1.42 updater at hand. To download it, see
   [installing DataBeat OS 1.1](a07-firmware.md#1-download-the-korg-updater).
2. Desktop App: **02 / Patterns → Convert to DataBeat OS 1.1…**, choose
   **Set 1** or **Set 2**, then **Rebuild Korg factory patterns…**. It uses
   the updater you added in **04 / Firmware**, and asks for the zip as
   downloaded, or the WAV inside it, only when you have not added one. Browser
   App, **03 Memory**: choose **Set 1** or **Set 2**, then **Rebuild Korg
   factory patterns** uses the updater you added in **05 Firmware**, and
   **From the updater file…** takes the zip or the WAV. Studio rebuilds
   nothing until you choose a set. Both apps propose a name for the new bank
   that starts with `korg-factory-set-1` or `korg-factory-set-2` and that no
   existing bank uses. You can change it.
3. Studio converts the ten patterns of that set into the DataBeat OS 1.1 format
   and saves them as a new bank, one per memory 1–10. Your other banks stay as
   they are, and the new bank opens.
4. Tick the memories you want and
   [restore them](a04-patterns.md#restore-memories).
5. Select a restored memory on the Volca and press PLAY.

To get the other set too, choose it and rebuild again.

Each factory pattern keeps its notes, sounds, knob settings and recorded motion
exactly, as any [Korg pattern](a05-converting-patterns.md#what-each-pattern-keeps)
does. The DataBeat OS settings start neutral: every step plays in every bar, no
echoes, one hit per note.

Studio checks the file with the same checksums it uses to build DataBeat OS.
Another file is refused. If one pattern of the set does not convert exactly,
Studio saves no bank for that set and lists the reasons.

A pattern calls samples by their slot numbers. The factory patterns play
whatever samples sit in those slots: with your own kit loaded, you hear your
samples. Studio sends kits from WAV files and contains none of Korg's samples.

**What this keeps and what it loses:**

- Kept: DataBeat OS 1.1 and all its functions, the sample audio, the global
  settings, and every memory you do not restore over.
- Lost: the patterns stored in the memories you restore over. They come back
  only from a backup.

## Go back to the Korg firmware

**Switch the Volca on with MEMORY + PLAY to return to Korg.** This opens the
Volca's forced update mode. Use the original Korg updater; no intermediate
firmware or factory reset is needed.

Keep a complete backup of your DataBeat OS patterns first, including the
current pattern if it has unsaved edits.

1. In Studio, select **Korg volca sample 1.42**. If it is not in the firmware
   list, add your official Korg updater, zip or WAV, first.
2. Wire the selected audio output directly to the Volca's **SYNC IN**.
   Disconnect speakers and headphones from that output, stop other computer
   audio and turn off audio processing. Use reliable power.
3. With the Volca off, hold **MEMORY + PLAY** and switch it on. The display
   shows **UPdt with the final dot lit**. Release both buttons.
4. Confirm the Korg transfer in Studio. Do not interrupt the signal or switch
   the Volca off. Wait for **End** on the Volca, then restart it. To check the
   installed version, switch it on while holding **REC**.

**Use MEMORY + PLAY for this return, even if Studio shows FUNC + PLAY.**
FUNC + PLAY opens the normal update mode, which can reject the older Korg
updater with a version error. The Korg WAV itself stays unchanged.

Studio can report that the signal was sent; only **End** on the Volca confirms
that the update is complete.

**What this keeps and what it loses:**

- Lost: the functions DataBeat OS adds, such as the LIVE pages,
  Predictability, Echo and Ratchet.
- On the Volca: changing firmware does not convert the pattern memories, and
  the Korg firmware does not understand the extra settings of DataBeat OS.
- Kept on the computer: your Studio library, kits and banks. No conversion
  leads from the DataBeat OS 1.1 format back to Korg patterns, so keep your
  original backups.

To use DataBeat OS again later,
[install DataBeat OS 1.1](a07-firmware.md#3-install) as the first time.
