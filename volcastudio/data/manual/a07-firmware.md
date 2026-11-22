# Installing DataBeat OS 1.1

Studio contains no firmware. You download Korg's official updater, and Studio
builds DataBeat OS 1.1 from it on your computer, checks the result and keeps
both in its firmware list:

- **DataBeat OS 1.1**, to install DataBeat OS;
- **Korg volca sample 1.42**, to [go back to the Korg firmware](a08-back-to-factory-state.md#go-back-to-the-korg-firmware).

**Back up your patterns before you install.** Patterns from DataBeat OS 1.0 and
from the earlier XL firmware do not play on DataBeat OS 1.1 until you convert
them: see [the order of the steps](a05-converting-patterns.md#the-order-of-the-steps).

## 1. Download the Korg updater

1. Open Korg's
   [volca sample download page](https://www.korg.com/us/support/download/software/0/370/1475/).
2. Read Korg's software licence agreement on that page. Downloading means you
   accept it.
3. Under **System Updater**, download version **1.42**:
   `volcasample_updater_1_42.zip` (about 3.1 MB). Version 1.3.0 cannot be used.
4. Keep the zip as it is. Studio accepts the zip or the
   `volcasample_sys_0142.wav` inside it. Do not convert, trim or re-save the
   WAV.

If the page moves, search Korg's support site for *volca sample System Updater
1.42*. Studio checks the file itself; to check it by hand:

| File | SHA-256 |
| --- | --- |
| `volcasample_updater_1_42.zip` | `f0df310b8bd43b6367dbd0c54ba75e3db53942087e1a4b1ae049f8f08e1731f3` |
| `volcasample_sys_0142.wav` (inside the zip) | `8fe4f43c333a753d589a4d7eff7859e8fce7155cf54b889f4848d595721a55a9` |

The Korg updater stays Korg's and you use it under Korg's licence on your own
computer. Studio contains only DataBeat OS's own changes and the instructions
to apply them to your copy. DataBeat OS is unofficial and not affiliated with
or endorsed by Korg.

## 2. Add it to Studio

Desktop App: **04 / Firmware → Add Korg 1.42 updater…**. Browser App:
**05 Firmware → Choose the Korg 1.42 updater…**.

Studio reads the updater, builds DataBeat OS 1.1 and checks it: the updater and
the image it builds must match their known checksums, or nothing is saved. Any
other file is refused. Building takes a few seconds, works offline and plays no
audio. Adding the same file again changes nothing. If **DataBeat OS 1.1** is
not in the list, add the updater.

## 3. Install

Use reliable power, and stop other audio on the computer, notifications
included.

1. Select **DataBeat OS 1.1**.
2. Choose the audio output wired directly to the Volca's **SYNC IN**.
   Disconnect speakers and headphones from that output and turn off EQ,
   normalization, crossfade and other processing.
3. Switch the Volca on while holding **FUNC + PLAY**. The display reads
   **UPdt**. Release the buttons.
4. **Begin update…** and confirm. The transfer lasts about 40 seconds. Do not
   interrupt it or switch the Volca off.
5. Wait for **End** on the Volca, then switch it off and on again. At startup
   the display scrolls **dAtAbEAt OS**.

**Signals sent** means the computer finished playing; only **End** on the Volca
means the update is complete. Studio does not retry on its own, and cancelling
cannot undo an update the Volca has partly received.

You do not need to install Korg 1.42 before DataBeat OS: Studio only uses
Korg's file to build DataBeat OS. Saved samples stay on the Volca.

## Staying on DataBeat OS 1.0

VolcaStudio XL 1.2 builds DataBeat OS 1.1 and restores patterns in its format.
**VolcaStudio XL 1.1.0** builds DataBeat OS 1.0 from the same Korg updater and
stays on the [download page](https://micheledatabeat.github.io/volcastudio-xl-releases/):
keep it for backups, restores and grooves on a Volca with DataBeat OS 1.0.
Studio 1.2 opens DataBeat OS 1.0 banks and converts them, but does not restore
them to the Volca.
