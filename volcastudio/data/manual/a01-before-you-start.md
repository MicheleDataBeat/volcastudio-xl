# Before you start

VolcaStudio XL prepares sample kits, pattern banks, groove templates and
firmware for the first-generation Korg Volca Sample, and sends them to it.
It comes in two editions with the same functions: the **Desktop App**, a
desktop window, and the **Browser App**, which opens in Google Chrome. Both
share libraries, kits, pattern banks and firmware on one computer; each keeps
its own audio and MIDI device choices. Volca Sample 2 is not supported.

## Where things are

| Task | Desktop App | Browser App |
| --- | --- | --- |
| Samples, listening, kits | **01 / Samples** | **01 Gathering**, saved kits in **02 Commons** |
| Pattern backup, restore, conversion | **02 / Patterns** | **03 Memory** |
| Grooves | **03 / Grooves** | **04 Movement** |
| Firmware | **04 / Firmware** | **05 Firmware** |
| This manual | **05 / Manual** | **Guide & manual** |
| Audio and MIDI devices | **Audio output** field and device menus | **06 Connections** |

## Cables

| What you do | Cable | Browser App, in Connections |
| --- | --- | --- |
| Send samples, patterns, grooves or firmware | Computer audio output → Volca **SYNC IN** (3.5 mm) | **Transfer output** |
| Take a pattern backup | Volca **headphone** output → computer audio input | **Backup input** |
| Request a backup, or reset the current pattern | USB-MIDI interface → Volca **MIDI IN** | **MIDI output** |

The Desktop App has its own device choices: **Audio output** for previews and
transfers, plus an audio input and a MIDI output for backups. Each app
remembers its devices by name. If a device is missing, the app stops and asks
you to choose again instead of falling back to another one.

Kits, pattern restores, grooves and firmware travel as audio into SYNC IN.
These are data signals: never listen to them through speakers or headphones,
and disconnect speakers and headphones from the output wired to SYNC IN.
Before a transfer, pause other audio and notifications on the computer and turn
off EQ, enhancements and spatial audio on that output.

## Check every transfer on the Volca

The signal goes one way, from the computer to the Volca. SYNC IN sends nothing
back, so Studio cannot tell which firmware the Volca runs or whether a transfer
arrived. **Signals sent** means the computer finished playing the transfer.
Check the result on the Volca: the samples and their order, the restored
memories, or **End** on the display after a firmware update.

Every transfer that changes the Volca asks for confirmation first, and the
confirmation starts on Cancel. Cancelling stops the remaining work; it cannot
undo what the Volca has already received.

## Firmware and functions

Sample transfers work with the Korg firmware and with DataBeat OS. A pattern
backup needs DataBeat OS on the Volca; restoring patterns and sending grooves
need DataBeat OS 1.1. Studio contains
no firmware: it builds DataBeat OS 1.1 from the Korg updater you download, on
your computer. See [installing DataBeat OS 1.1](a07-firmware.md).

The Volca's own functions are in Korg's owner's manual, on
[Korg's volca sample download page](https://www.korg.com/us/support/download/product/0/370/).
For what DataBeat OS adds or changes, see
[what DataBeat OS changes](b01-what-changes.md).
