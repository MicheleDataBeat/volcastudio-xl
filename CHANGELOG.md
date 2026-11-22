# Changelog

## 1.2.0 — 22 November 2026

- One firmware entry: **DataBeat OS 1.1**. In **Firmware**, add the Korg volca
  sample System Updater 1.42 you downloaded; Studio builds DataBeat OS 1.1 from
  it on your computer and checks the result against its pinned SHA-256
  (image `5d2dd053…4ef1`, updater WAV `b0fa3052…bf8c`). **Korg volca sample
  1.42** stays in the list for returning to Korg's firmware. The list shows
  each entry as its name and version: **DataBeat OS 1.1**, **Korg volca sample
  1.42**.
- For a Volca that stays on DataBeat OS 1.0, **VolcaStudio XL 1.1.0** builds
  DataBeat OS 1.0 from the same updater and stays on the download page, under
  **All versions and release notes**.
- One pattern format for restores, neutral patterns and grooves: the
  **DataBeat OS 1.1 pattern format**. Banks in other formats open with every
  byte kept. Korg patterns restore as they are.
- **Convert to DataBeat OS 1.1** in both apps (Desktop App: **Patterns**;
  Browser App: **Memory**) turns Korg patterns, patterns from the earlier XL
  firmware (LMX2) and patterns from DataBeat OS 1.0 (LMX3) into a new
  DataBeat OS 1.1 bank. Each memory converts exactly or stays as it was, and
  the summary lists every reason. A part whose Echo spacing is dotted 1/4 or one
  bar waits for the spacing you choose. Nothing is preselected, and a memory
  without its choices stays as it was. The original file never changes, and
  when no memory converts Studio writes nothing.
- **Rebuild Korg factory patterns** reads the factory patterns from your own
  Korg 1.42 updater. The updater holds two sets of ten, set 1 and set 2. Choose
  **Set 1** or **Set 2** next to the button first: nothing is preselected, and
  the button waits for your choice. Studio saves that set as a DataBeat OS 1.1
  bank, memories 1–10. The patterns come from your copy of the updater: Studio
  contains no Korg data.
- The manual is inside both apps, in English and Italian: **05 / Manual** in
  the Desktop App, **Guide & manual** in the Browser App, with a search field.
  It covers VolcaStudio XL and what DataBeat OS 1.1 adds, moves or removes
  compared with the Korg firmware. It replaces the separate DataBeat OS manual
  of 1.1.0; the download page publishes its English chapters.
- From a source checkout, `python -m volcastudio.convert IN_BANK OUT_BANK`
  converts a bank the same way, with `--choice` for each spacing; like the
  apps, it writes nothing when no memory converts.

**Fixed**

- Desktop App: the progress bar label was light text on a light fill. The
  words over the fill were hard to read, and on a full bar, such as "All
  signals sent … · 100%" after a kit transfer, the label almost disappeared.
  The label now reads at any fill.
- Desktop App: on a new installation Studio's patterns folder did not exist
  yet, so the dialogs for opening a bank, saving a bank copy, capturing or
  decoding a backup and saving a groove bank started in another folder. They
  now start in the patterns folder, which Studio creates when needed.
- Firmware: both apps showed an internal status code for each entry, in the
  list and in the details, and the Desktop App showed the entry's raw data in
  the details and in the confirmation before an update. The details now start
  with the entry's name and version and a sentence saying what it is, without
  the status code.

## 1.1.0 — 30 October 2026

- Two editions: the VolcaStudio XL Desktop App and the VolcaStudio XL Browser
  App. Packages are named `VolcaStudio-XL-Desktop-<version>-<platform>` and
  `VolcaStudio-XL-Browser-<version>-<platform>`. The firmware section of both
  editions is called **Firmware**; the Desktop App's pages are **Sections**.
- One firmware entry: **DataBeat OS 1.0**, built on the computer from the user's
  own Korg volca sample System Updater 1.42 and checked against its pinned
  SHA-256 (image `13c0652b…a918`, updater WAV `d5d51b35…ba52`). It is a
  production release, accepted on the instrument. **Korg volca sample 1.42**
  remains available to return to Korg's firmware. DataBeat OS 1.0 is the
  internal build 1.1.0-experimental.4; the map between the two numbers is kept
  in `tools/make_lumon_patch.py` (`PUBLIC_RELEASES`).
- One pattern format: the **DataBeat OS 1.0 pattern format**. Backups, restores,
  neutral patterns and grooves use it. Banks in another format stay archived
  byte for byte and are not restored; Studio does not convert banks.
- The groove editor works on DataBeat OS 1.0 patterns and changes only the
  microtiming bytes. A stock pattern takes the DataBeat OS 1.0 format exactly
  when a groove is applied.
- Keep newly opened banks and newly built firmware visible when an older
  background refresh finishes later.
- Guides: Desktop App, Browser App, firmware, patterns and grooves describe the
  current workflow; the DataBeat OS 1.0 manual is included in every package and
  on the download page.
