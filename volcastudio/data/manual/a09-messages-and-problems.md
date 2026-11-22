# Messages and problems

## What the messages mean

| Message | Meaning |
| --- | --- |
| **Signals sent** | The computer finished playing the transfer. SYNC IN sends nothing back: check the result on the Volca. |
| After **Check signals offline** | Studio prepared and checked every signal of a kit without opening an audio device or sending anything. |
| **Stopped while sending** | The transfer ended early. What the Volca received before the stop stays there. |
| *Choose the audio output…* | No transfer output is chosen. Choose the output wired to SYNC IN. |
| *… is not connected* | The chosen device is missing. Plug it back in, refresh the devices and choose it again. |
| *No audio outputs found* | Connect the interface or adapter, then refresh the devices. |
| *MIDI is unavailable* | Connect the USB-MIDI interface and refresh. On Linux, ALSA MIDI must be available. |
| *The audio input could not be opened* | Allow microphone access for the app (macOS and Windows privacy settings), check the cable, refresh. |
| *Another operation is in progress* | One transfer runs at a time, across both apps. Wait, or cancel it. |

## After Stopped while sending

- **Kit:** some slots may be cleared or loaded. Check the connection, then send
  the whole kit again.
- **Patterns or groove bank:** look at the memories it was replacing on the
  Volca.
- **Firmware:** do not retry as you would a kit. Follow the
  [installation steps](a07-firmware.md#3-install) from the start, or the
  [return to Korg](a08-back-to-factory-state.md#go-back-to-the-korg-firmware) if that
  was the transfer.

## Common problems

| Problem | What to do |
| --- | --- |
| Samples on the Volca sound wrong or are missing | Check that the cable goes to SYNC IN, raise the output volume without distortion, turn off sound effects and EQ, and send again. |
| The kit meter is red | Remove samples, or shorten some by raising their pitch with **K**. |
| A backup saves nothing | Studio saves a backup only when all ten memories and the current snapshot arrive complete. Check the headphone cable, choose an input without automatic gain, noise suppression or effects, and leave the Volca untouched for the whole capture. |
| A memory cannot be restored | It is in an older format. [Convert the bank](a05-converting-patterns.md) first. |
| A memory stays unchanged after conversion | It waits for a spacing choice, or Studio refused it: the conversion summary gives the reason, part and step. |
| Listening comes from the wrong speakers | Browser App: choose Chrome's output in the computer's sound settings; **Transfer output** only controls transfers. Desktop App: choose another **Audio output**. |
| A registered folder is unavailable | Reconnect its drive and refresh, or **Unregister** it. |

## Audio outputs

Studio lists only outputs that can play the transfer signal, normal choice
first. On Linux, while a shared output such as PipeWire is available, Studio
leaves out outputs that would take the sound card for themselves and silence
Chrome or your music software. On Windows the same interface can appear once
for each audio system (MME, DirectSound, WASAPI); prefer its WASAPI or MME
entry.
