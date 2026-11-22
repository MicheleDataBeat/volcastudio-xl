# Convertire i pattern per DataBeat OS 1.1

DataBeat OS 1.1 suona solo i pattern nel suo formato. VolcaStudio XL converte in quel formato i pattern
del firmware Korg, del firmware XL precedente (LMX2) e di DataBeat OS 1.0 (LMX3).

Studio converte ogni memoria in modo esatto, oppure la lascia com'è: non approssima nulla e non sceglie
niente al posto tuo. Scrive il risultato in un nuovo file di banco e non modifica mai l'originale.

## In che ordine procedere

**Da DataBeat OS 1.0 o dal firmware XL precedente:**

1. Con quel firmware ancora sul Volca, [fai un backup](a04-patterns.md#fare-un-backup), oppure usa un
   banco che hai già salvato.
2. [Converti il banco](#convertire-un-banco).
3. [Installa DataBeat OS 1.1](a07-firmware.md).
4. Apri il banco convertito e [ripristina le memorie](a04-patterns.md#ripristinare-le-memorie).
5. Carica una memoria sul Volca e ascolta.

Installare un firmware non converte le memorie salvate sul Volca. Se hai installato DataBeat OS 1.1
prima di fare un backup, fanne uno subito: un backup fatto con DataBeat OS 1.1 contiene anche le memorie
in altri formati, byte per byte, e Studio le converte.

**Dal firmware Korg:** il backup via audio è una funzione di DataBeat OS, quindi Studio non può farlo
dal firmware Korg. Installa DataBeat OS 1.1, fai un backup, convertilo e ripristinalo. I pattern Korg che
hai già in un file di banco si convertono direttamente.

## Convertire un banco

Desktop App: **02 / Patterns → Convert to DataBeat OS 1.1…**. Browser App:
**03 Memory → Convert to DataBeat OS 1.1**.

1. Apri il banco, oppure un backup appena fatto dal Volca.
2. Studio elenca le memorie 1–10 e l'istantanea corrente, ognuna con la sua origine e con quello che le
   succederà (Browser App: **Review the loaded bank**). Non scrive ancora niente. Come origine compare
   **original Korg pattern**, **earlier XL firmware (LMX2)**, **DataBeat OS 1.0
   (LMX3)**, **DataBeat OS 1.1 (LMX6)**, **empty memory** oppure **unsupported
   pattern format**.
3. Per ogni parte in attesa di una spaziatura Echo, scegline una (vedi
   [scegliere la spaziatura](#spaziature-echo-14-puntato-e-una-battuta-scegli-tu)).
4. Dai un nome al nuovo banco e converti: **Convert and save as a new
   bank…** nella Desktop App, **Convert to a new bank** nella Browser App. Le due app propongono lo
   stesso nome: quello del banco aperto seguito dal nuovo formato, con un numero in più se un banco ha
   già quel nome. Studio scrive il nuovo banco, conserva l'originale e apre quello nuovo.
   [Ripristina](a04-patterns.md#ripristinare-le-memorie) le memorie da lì.

Che cosa può fare Studio con ogni memoria:

| Memoria | Nel nuovo banco |
| --- | --- |
| Pronta per la conversione | Convertita esattamente |
| Già nel formato DataBeat OS 1.1 | Copiata senza modifiche |
| Vuota | Copiata senza modifiche |
| Richiede la scelta di una spaziatura | Convertita quando ogni parte elencata ha una spaziatura; fino ad allora copiata senza modifiche |
| Rifiutata | Copiata senza modifiche, con l'elenco di tutti i motivi |

«Copiata senza modifiche» vuol dire byte per byte: il nuovo banco contiene quella memoria esattamente
com'era nel vecchio. Alla fine Studio riepiloga che cosa ha convertito, che cosa ha lasciato invariato,
che cosa è in attesa di una scelta e che cosa ha rifiutato, con i motivi.

Se nessuna memoria si converte, perché sono tutte vuote, già nel formato DataBeat OS 1.1, rifiutate o in
attesa di una scelta, Studio non scrive nessun nuovo banco e te lo dice.

## Che cosa conserva ogni pattern

**Da DataBeat OS 1.0.** Le memorie convertite suonano come prima. In partenza ogni step ha l'Echo sulla
spaziatura A e il Ratchet come la parte, le battute 9–16 ripetono le battute 1–8 e la spaziatura B di ogni
parte è uguale alla spaziatura A. Le spaziature Echo mantengono la loro durata: 1/2, 1, 2, 3, 4 e 8 step
diventano i pad 1, 3, 5, 6, 7 e 8. Gli step spenti in un pattern 1.0 restano spenti, e si cambiano con
AStP.

**Dal firmware XL precedente.** Ogni step conserva le battute in cui suona. Su DataBeat OS 1.1 le stesse
battute possono avere un numero P diverso: confronta le battute nella
[tabella di Predictability](b03-predictability-bars-time.md#predictability-scegliere-in-quali-battute-suona-uno-step).
Il filtro di quattro battute della parte si ripete lungo le sedici battute di DataBeat OS 1.1. Echo e
Ratchet si convertono poi come per DataBeat OS 1.0.

**Dal firmware Korg.** Note, suoni, impostazioni delle manopole e motion registrato restano esattamente
com'erano. Le impostazioni di DataBeat OS partono neutre: ogni step suona in ogni battuta, niente echi,
un colpo per nota.

## Spaziature Echo 1/4 puntato e una battuta: scegli tu

DataBeat OS 1.0 ha due spaziature Echo che in DataBeat OS 1.1 non hanno equivalente: 1/4 puntato, sei
step, e una battuta, sedici step. Per ogni parte che ne usa una, Studio mostra un selettore della
spaziatura senza alcun valore, e non ne propone nessuno.

| Pad | Spaziatura | Step |
| --- | --- | --- |
| 1 | 1/32 | 1/2 |
| 2 | Terzina di 1/16 | 2/3 |
| 3 | 1/16 | 1 |
| 4 | Terzina di 1/8 | 4/3 |
| 5 | 1/8 | 2 |
| 6 | 1/8 puntato | 3 |
| 7 | 1/4 | 4 |
| 8 | 1/2 | 8 |

La tua scelta cambia il punto in cui cadono gli echi di quella parte. Con 1/4 puntato, due echi arrivano
sei e dodici step dopo la nota; con 1/4 arrivano quattro e otto step dopo, con 1/2 otto e sedici. La
spaziatura che scegli diventa sia la spaziatura A sia la spaziatura B di quella parte. Una parte con 0
echi suona secca, qualunque spaziatura tu scelga; la spaziatura conta dal momento in cui aggiungi echi
sul Volca.

Una memoria si converte solo quando ogni parte elencata ha una spaziatura. Se lasci una parte senza
spaziatura, quella memoria va nel nuovo banco senza modifiche, elencata come in attesa di una scelta.
Quando sei pronto a scegliere, converti il nuovo banco: le memorie già convertite restano come sono.

Se Studio rifiuta una memoria per un altro motivo, non le mostra il selettore della spaziatura, anche se
quella memoria usa pure una di queste spaziature: nessuna scelta la renderebbe convertibile.

## Che cosa rifiuta Studio, e perché

Una memoria rifiutata va nel nuovo banco senza modifiche. Studio elenca tutti i suoi problemi, con la
parte e lo step.

- **Motion delle manopole che DataBeat OS 1.1 non può memorizzare.** Alcuni valori del motion registrato
  non hanno posto nel formato DataBeat OS 1.1. Convertirli cambierebbe il motion, quindi Studio rifiuta
  la memoria.
- **Dati che non rispettano il proprio formato**, come un pattern danneggiato o impostazioni fuori dal
  loro intervallo. Studio non prova a indovinare che cosa volessero dire quei dati.
- **Un formato che Studio non riconosce.** La memoria resta nel banco byte per byte.

Nessuna conversione porta fuori da DataBeat OS 1.1: un pattern nel suo formato non torna a
DataBeat OS 1.0 né al firmware Korg. Conserva i tuoi backup originali. Per convertire senza la finestra
dell'app, vedi la [riga di comando](a10-command-line.md).
