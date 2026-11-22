# Convertire dalla riga di comando

La [conversione dei pattern](a05-converting-patterns.md) funziona anche da terminale, in una copia del
codice sorgente di Studio. I pacchetti dell'app non includono questo comando.

```
python -m volcastudio.convert IN_BANK OUT_BANK [--choice SLOT:PART=SPACING ...] [--dry-run]
```

- **IN_BANK** è un banco che Studio sa aprire: un file `.vspatterns`, un file `.syx` o un singolo
  pattern.
- **OUT_BANK** è il nuovo banco. Un file esistente non viene mai sovrascritto.
- **--choice** indica la spaziatura Echo per una parte in attesa di una scelta. **SLOT** è la memoria,
  1–10, oppure `current` per l'istantanea corrente; **PART** vale 1–10; **SPACING** è uno tra `1/32`,
  `1/16t`, `1/16`, `1/8t`, `1/8`, `1/8.`, `1/4`, `1/2`. Ripeti **--choice** per ogni parte.
- **--dry-run** elenca che cosa succederebbe e non scrive nulla.

## Esempio

La memoria 3 di `my-patterns.vspatterns` ha la parte 2 sulla spaziatura 1/4 puntato:

```
python -m volcastudio.convert my-patterns.vspatterns my-patterns-1.1.vspatterns --dry-run
python -m volcastudio.convert my-patterns.vspatterns my-patterns-1.1.vspatterns --choice 3:2=1/4
```

Il primo comando elenca ogni memoria con la sua origine e il suo esito e, per la memoria 3, il
**--choice** da completare, con le spaziature disponibili. Il secondo scrive il nuovo banco con la
parte 2 della memoria 3 su 1/4.

## Esito

| Codice di uscita | Significato |
| --- | --- |
| 0 | Ogni memoria è stata convertita, oppure è già nel formato DataBeat OS 1.1, oppure è vuota |
| 1 | Qualcosa è stato rifiutato o è in attesa di una scelta; l'elenco dice che cosa e perché |
| 2 | Un errore d'uso: argomenti sbagliati, un banco che Studio non sa leggere, una scelta non richiesta o non disponibile, oppure un OUT_BANK che esiste già |

Senza **--dry-run**, OUT_BANK viene scritto quando almeno una memoria si converte, con codice 0 o 1: le
memorie rifiutate e quelle in attesa di una scelta ci finiscono senza modifiche. Se nessuna memoria si
converte, il comando non scrive nulla e lo dice, come fanno le app.
