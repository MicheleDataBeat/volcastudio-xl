# Modifiche, salvataggio e pagine di estensione

## Le modifiche suonano subito

**Le modifiche cambiano il pattern in uso.** Continua a suonare, esci da una pagina di estensione e
rientraci: per sentire una modifica non serve WRITE. Le modifiche seguono il timing delle note e degli effetti
su cui agiscono. Le note già preparate per la riproduzione possono mantenere le impostazioni precedenti; le
modifiche del loop seguono le
[regole del loop](b05-active-steps-and-loop.md#quando-ha-effetto-una-modifica-del-loop).

Per esempio, dai P.03 a uno step della cassa, esci da PrEd e suona: la cassa segue già quella scelta. Premi
WRITE quando vuoi poter richiamare più tardi questa versione del pattern da una memoria.

**LOOP, REVERSE e la mandata effetti di una parte agiscono subito, salvati o no.** Attivane o disattivane
uno e la nota successiva della parte lo segue, anche se è una nota spostata da Time o una nota con Echo o
Ratchet. Gli echi e i colpi del Ratchet conservano lo stato degli interruttori della loro nota. Una nota che Time
anticipa viene preparata 15/32 di step prima del suo step, quindi un interruttore premuto in quell'ultimo
tratto (circa 80 ms a 88 BPM) vale per la nota successiva. Quando si carica un'altra memoria, una nota
anticipata del suo primo step suona già con gli interruttori salvati nella memoria in arrivo.

## WRITE salva tutto il pattern

WRITE salva tutto il pattern in una memoria, come sul Volca Sample standard. Le funzioni in più agiscono man
mano che le imposti, senza WRITE. Siccome FUNC resta acceso dopo una pressione, il salvataggio va a termine
anche se FUNC è ancora acceso o se entri in una pagina di estensione mentre è in corso.

| Impostazione | Si applica a |
| --- | --- |
| Predictability, Time | Ogni step di ogni parte |
| Stato di Echo e colpi del Ratchet di uno step (STEP acceso) | Ogni step di ogni parte |
| Filtro delle battute, Echo (numero, spaziature A e B), Ratchet, scala | La parte selezionata |
| Loop dentro la battuta | Tutto il pattern |
| Step attivi | Tutto il pattern |
| Mute del pattern (MUTE e un pad fuori da LIVE) | Ogni parte; salvati nel pattern |
| Mute globali (MUTE tenuto premuto in LIVE, o GLob) | Ogni parte in tutte le memorie; non salvati nel pattern |
| Gesti LIVE | L'esecuzione in corso; non memorizzati nel pattern |
| Programma rb.ty, durata di delay/freeze e controlli di riproduzione | L'effetto in corso; non memorizzati nel pattern |
| Audio catturato dal freeze | Una registrazione temporanea; non memorizzato nel pattern |

WRITE salva tutte le impostazioni della tabella, dalla prima riga fino ai mute del pattern. Caricando la
memoria le ritrovi: una parte muta quando salvi resta muta quando ricarichi quella memoria.

I mute globali sono a parte. WRITE non li salva, caricare una memoria non li cambia e all'accensione del Volca
sono tutti disattivati. L'audio dei campioni e le impostazioni globali sono separati dalle memorie dei
pattern.

## Entrare e uscire da una pagina

FUNC resta acceso dopo una pressione. Premilo di nuovo per spegnerlo.

1. Seleziona la parte che vuoi modificare.
2. Premi FUNC per accenderlo.
3. Gira SAMPLE/SELECT per scegliere una pagina di estensione.
4. **Premi di nuovo FUNC per entrare in quella pagina.**

Per uscire da una pagina premi FUNC: torni alla scelta della pagina con FUNC acceso. Premi FUNC ancora una
volta per tornare ai comandi normali.

Mentre scegli una pagina la spia di FUNC resta accesa. Dentro una pagina lampeggia; in LIVE lampeggia anche
la spia di MUTE.

Dentro una pagina, **PART <** e **PART >** cambiano ancora la parte e la pagina la segue: il display resta
sulla pagina e mostra i valori della nuova parte (il filtro delle battute mostra il suo numero), e il
beat repeat di LIVE usa la nuova parte dalla pressione successiva di un pad.

LIVE è la prima pagina del menu e si apre su PErF. Dentro LIVE gira SAMPLE/SELECT per arrivare a PErF. con
il punto, poi a **PEr3**, **PEr4** e **PEr5**: vedi
[scorrere le pagine LIVE](b07-live.md#scorrere-le-pagine-live).

Se avvii WRITE (FUNC + MEMORY) mentre scegli una pagina, entrare nella pagina lo annulla, come succede
premendo FUNC sul Volca Sample standard. Le sue spie smettono di lampeggiare e non viene salvato nulla.

Con FUNC acceso, STEP e PLAY fanno quello che fanno senza FUNC: STEP accende e spegne la modalità STEP, PLAY
avvia e ferma la riproduzione. Il salto di step (FUNC + STEP) non è disponibile, e FUNC + PLAY resta PLAY: gli step attivi
sono nella [pagina AStP](b05-active-steps-and-loop.md#step-attivi-accorciare-il-ciclo). Gli step attivi già
salvati in un pattern suonano come sono stati salvati, e con AStP li cambi di nuovo.

## Le pagine

| Pagina | SAMPLE/SELECT | Pad |
| --- | --- | --- |
| LIVE | Con STEP spento: cinque pagine, da PErF a PEr5; con STEP acceso: OFF o 1–16 passate del loop | Tieni premuto il pad di un effetto; tieni premuto MUTE per i mute globali; tieni premuto MEMORY per scegliere un pattern; con STEP acceso, imposta il loop |
| PrEd | Cambia la Predictability degli step che tieni premuti | Tieni premuti uno o più step |
| Filtro delle battute | — | Attiva e disattiva le battute 1–16 |
| rb.ty | Scegli riverbero 0–2, delay 3 o freeze 4 | Imposta la durata e controlla il freeze |
| tIME | Cambia il microtiming degli step che tieni premuti | Tieni premuti uno o più step |
| ECho | Scegli 0–4 colpi in più; con STEP acceso e step tenuti premuti, il loro Echo: OFF, A.--, b.--, b.01–b.04 | I pad 1–8 scelgono la spaziatura A, i pad 9–16 la spaziatura B; con STEP acceso, tieni premuti gli step |
| rAtC | Scegli 1–4 colpi dentro uno step; con STEP acceso e step tenuti premuti, i loro colpi | I pad 1–4 scelgono lo stesso numero di colpi; con STEP acceso, tieni premuti gli step |
| LooP | Imposta OFF o 1–16 passate totali | Tieni premuti il primo e l'ultimo step del loop |
| SCAL | Scegli la scala 0–15 | I pad 1–16 scelgono le stesse scale |
| SonG | Scegli la memoria 1–10 per la posizione selezionata; sotto 1 la rimuove | Il pad 1 avvia una song; seleziona una posizione o aggiungi la successiva |
| AStP | — | Accendi e spegni gli step 1–16 per tutto il pattern; i pad accesi sono gli step che suonano |
| GLob | — | I pad 1–10 attivano e disattivano i mute globali delle parti 1–10 |

## I pad su PrEd e tIME

Con STEP acceso, PrEd e tIME mostrano le note programmate della parte selezionata dopo che sei entrato nella
pagina con la seconda pressione di FUNC. Finché stai ancora scegliendo una pagina con FUNC acceso, la mappa
delle note resta nascosta.

Su PrEd e tIME i pad selezionano gli step per l'impostazione di quella pagina: non aggiungono né tolgono
note. Le altre manopole dei parametri restano sospese finché non esci dalla pagina, e una manopola mossa nel
frattempo può applicare la sua posizione attuale al ritorno dei comandi normali. Con STEP spento sono
accesi solo i pad che tieni premuti.

Fuori dalle pagine di estensione la modalità STEP fa il suo lavoro di sempre. Con STEP e FUNC entrambi
accesi, i pad modificano ancora le note mentre FUNC cambia le funzioni delle manopole. Ti ritrovi così quando
esci da LIVE con STEP ancora acceso dopo averci impostato il loop: spegni STEP prima di premere FUNC se vuoi
solo cambiare pagina.
