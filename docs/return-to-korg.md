# Return to Korg firmware

For the **first-generation Korg Volca Sample**.

**Power on with MEMORY + PLAY to return from DataBeat OS to Korg.**
This opens the Volca's forced-update mode. Use the original Korg updater;
no intermediate firmware or factory reset is needed.

Keep a complete backup of your DataBeat OS patterns first, including the current
pattern if it has unsaved edits. Changing firmware does not convert those
patterns, and Korg does not understand DataBeat OS's extra settings.

1. In VolcaStudio XL, select **Korg volca sample 1.42**. If it is not in the
   firmware list, add your official Korg updater ZIP or WAV to Studio first.
2. Connect the selected computer audio output directly to the Volca's
   **SYNC IN**. Disconnect speakers and headphones from that output, stop
   other computer audio and disable audio processing. Use reliable power.
3. With the Volca off, hold **MEMORY + PLAY** and turn it on. The display shows
   **UPdt with the final dot lit**. Release both buttons.
4. Confirm the Korg transfer in Studio. Do not interrupt the signal or switch
   off the Volca. Wait for **End on the Volca**, then restart it. To check the
   installed version, power on while holding **REC**.

**Use MEMORY + PLAY for this return even if Studio shows FUNC + PLAY.**
FUNC + PLAY opens normal update mode, which can reject the older Korg updater
with a version error. The Korg WAV itself stays unchanged.

Studio can report that the signal was sent; **End on the instrument** confirms
that the update completed.

To keep DataBeat OS 1.1 and load Korg's factory patterns instead, Studio
rebuilds them from your Korg updater as a DataBeat OS 1.1 bank: see
[back to factory state](../volcastudio/data/manual/a08-back-to-factory-state.md).
