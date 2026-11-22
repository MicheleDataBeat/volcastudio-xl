# Che cosa cambia DataBeat OS

DataBeat OS 1.1 gira sul Korg Volca Sample di prima generazione. All'accensione il display fa scorrere
**dAtAbEAt OS**. Le funzioni che DataBeat OS non tocca funzionano come le descrive il manuale d'uso
Korg: lo trovi nella
[pagina di download del volca sample sul sito Korg](https://www.korg.com/us/support/download/product/0/370/).

DataBeat OS si installa con VolcaStudio XL: vedi
[installare DataBeat OS 1.1](a07-firmware.md). Per tornare al firmware Korg, accendi il Volca tenendo premuti
**MEMORY + PLAY** e invia da Studio l'updater Korg originale: vedi
[tornare al firmware Korg](a08-back-to-factory-state.md#tornare-al-firmware-korg).

Una **parte** è una delle dieci parti sonore; uno **step** è una delle sedici posizioni del sequencer.

## In più rispetto al firmware Korg

- Cinque pagine di effetti LIVE che suonano mentre tieni premuto un pad: ottave, beat repeat,
  vinyl stop, backcue e scratch su
  [PErF](b07-live.md) e [PErF.](b07-live-perf-dot.md); filtri in movimento e LoFi su
  [PEr3](b07-live-per3.md); trentadue gesti di scratch su
  [PEr4 e PEr5](b07-live-per4-per5.md).
- I [mute globali](b07-live-controls.md#mute-globali-silenziare-una-parte-in-tutte-le-memorie),
  che tengono muta una parte in tutte le memorie e le song.
- [Predictability](b03-predictability-bars-time.md#predictability-scegliere-in-quali-battute-suona-uno-step),
  con 24 scelte su otto battute per ogni step, e un
  [filtro delle battute](b03-predictability-bars-time.md#filtro-delle-battute-escludere-una-parte-intera-da-una-battuta)
  di sedici battute per ogni parte.
- [Time](b03-predictability-bars-time.md#time-anticipare-o-ritardare-uno-step), per anticipare o ritardare
  ogni step.
- [Echo](b04-echo-and-ratchet.md#echo-colpi-più-deboli-dopo-ogni-nota) con due spaziature e
  [Ratchet](b04-echo-and-ratchet.md#ratchet-dividere-una-nota-in-colpi-ripetuti), per ogni parte e per ogni
  step.
- Il [loop dentro la battuta](b05-active-steps-and-loop.md#loop-dentro-la-battuta-ripetere-un-tratto-del-pattern).
- [Scale, durate musicali dell'inviluppo e zone del campione](b06-scale-pitch-eg-zones.md).
- [Delay e freeze](b08-reverb-delay-freeze.md) accanto ai riverberi.
- [Song](b09-song.md) costruite sul Volca, con un massimo di sedici posizioni di memoria.

## Spostato o diverso

- FUNC resta acceso dopo una pressione, e da lì si aprono le pagine di estensione. LIVE è la prima pagina.
  Vedi [entrare e uscire da una pagina](b02-edits-and-write.md#entrare-e-uscire-da-una-pagina).
- Gli step attivi (FUNC + PLAY sul firmware Korg) hanno una pagina tutta loro,
  [AStP](b05-active-steps-and-loop.md#step-attivi-accorciare-il-ciclo). Da LIVE
  la apri con REC.
- In LIVE, tenendo premuto MUTE imposti i mute globali, tenendo premuto MEMORY scegli un pattern e con STEP
  imposti il loop. Vedi [i comandi di LIVE](b07-live-controls.md).
- I pattern sono salvati nel formato di DataBeat OS 1.1. I pattern di DataBeat OS 1.0 vanno prima
  convertiti: vedi [pattern, clock e MIDI](b10-patterns-studio-clock-midi.md) e
  [convertire i pattern](a05-converting-patterns.md).

## Non disponibile

- I pattern di fabbrica: se ne carichi uno, trovi una memoria vuota. VolcaStudio XL può ricostruirli dal tuo
  updater Korg: vedi [tornare allo stato di fabbrica](a08-back-to-factory-state.md).
- La registrazione a step con FUNC + REC.
- Il salto di step con FUNC + STEP.
