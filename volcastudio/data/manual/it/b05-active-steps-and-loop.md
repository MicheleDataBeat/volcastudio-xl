# Step attivi e loop dentro la battuta

## Step attivi: accorciare il ciclo

Spegni lo step 5 e lo step 6 arriva subito dopo lo step 4: il ciclo si accorcia. Con tre step spenti il ciclo
dura 13 step.

Apri **AStP**, che nel menu viene dopo SonG. I pad accesi sono gli step che suonano. Premi un pad per spegnere
il suo step o riaccenderlo; premi più pad insieme per cambiarli tutti. Senti la modifica subito, anche mentre
il pattern suona. L'ultimo step rimasto acceso non si spegne, come sul Volca Sample standard. In questa pagina
SAMPLE/SELECT non fa nulla e PART < e PART > non cambiano niente: gli step attivi appartengono a tutto il
pattern, a tutte e dieci le parti insieme.

Le note di uno step spento restano nel pattern: riaccendi lo step e tornano.

Echo e Ratchet seguono il tempo, non gli step: un'eco uno step dopo lo step 4 suona insieme allo step 6
quando lo step 5 è spento, e il Ratchet divide comunque il proprio step. Il loop dentro la battuta finisce
sull'ultimo step attivo al suo interno: LooP 1–8 con lo step 8 spento ripete un ciclo di 7 step.

Per esempio, imposta LooP 1–8 con tre passate, poi spegni lo step 8 in AStP: il pattern suona 1–7 tre volte,
poi 9–16, una frase dispari di 29 step.

WRITE salva gli step attivi nel pattern. In una song ogni memoria porta con sé i suoi step attivi, come i suoi
mute e il suo loop: le modifiche fatte senza WRITE si perdono quando si carica un'altra memoria.

Da LIVE, **REC** apre AStP, e REC in AStP torna a LIVE: vedi
[REC: saltare agli step attivi](b07-live-controls.md#rec-saltare-agli-step-attivi).

## Loop dentro la battuta: ripetere un tratto del pattern

Gli step 1–8 con tre passate suonano `1…8, 1…8, 1…8, 9…16`.

Apri LooP, poi tieni premuti il primo e l'ultimo step che vuoi ripetere. Se tieni premuti più di due pad,
l'intervallo lo danno i due più esterni; un solo pad seleziona un loop di uno step. Gira SAMPLE/SELECT per
1–16 passate totali, o sotto 1 per OFF. Dentro LIVE, con STEP acceso hai gli stessi comandi senza uscire
dalla pagina: vedi [impostare il loop da LIVE](b07-live-controls.md#impostare-il-loop-da-live).

Una passata non aggiunge ripetizioni. OFF lascia visibile l'intervallo senza ripeterlo. I pattern nuovi
partono con gli step 1–8, tre passate e il loop su OFF. Intervallo, numero di passate e scelta ON/OFF
appartengono al pattern in uso.

### Quando ha effetto una modifica del loop

Le modifiche del loop hanno effetto dopo il prossimo confine che il sequencer ha già scelto. Le note
anticipate possono completare un ritorno già preparato. Un intervallo senza step attivi viene saltato. Un
cambio di pattern o di song in attesa ha la precedenza. Stop/Start e il caricamento di un pattern fanno
ripartire il loop dalle impostazioni del pattern in uso. In una song la posizione successiva parte dopo la
frase intera, ripetizioni del loop comprese; una posizione con la stessa memoria lascia girare il loop,
un'altra memoria lo fa ripartire dalle impostazioni di quella memoria.

Il salvataggio con WRITE e un backup audio sospendono il loop per un attimo, poi lo fanno ripartire, a meno
che un annullamento esplicito non abbia disattivato quel ritorno. Il salvataggio non annulla un effetto LIVE
che stai tenendo premuto. In LIVE, pressioni, sostituzioni e rilasci mantengono l'intervallo del loop e le
passate rimanenti. Attivare un loop o cambiare un loop attivo annulla LIVE.
