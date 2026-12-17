# Milestone: laboratorio dinamico ripetibile

Consegna del 19 ottobre 2026. Questo blocco verifica la meccanica di guida del **modello rigido provvisorio** nel motore Jolt. Non chiude tutta P1: anatomia, sedute, rig, cinematismi e struttura elastica restano da realizzare. Non è una calibrazione della Yaris reale.

## Come provarlo

Avviare `Avvia laboratorio.cmd`. I pulsanti a sinistra o i tasti **1–8** selezionano una prova. La guida libera usa WASD/frecce e spazio; le altre prove hanno un guidatore automatico. Un comando di guida passa immediatamente al controllo manuale, conservando posa e velocità attuali. **R** ricrea la prova scelta e segnala il ripristino; **F11** cambia finestra/schermo intero; **Esc** esce.

| Tasto | Prova | Condizioni e obiettivo |
| --- | --- | --- |
| 1 | Guida libera | Piazzale sintetico con riferimento circolare e rampa |
| 2 | Salita 8° | Piano inclinato, accelerazione a gas fisso e frenata; nessun aggancio alla superficie |
| 3 | Cerchio progressivo | Raggio desiderato 20 m; un guidatore corregge solo acceleratore, freno e sterzo, aumentando la velocità |
| 4 | Frenata asciutto | Coefficiente d’attrito 0,9; partenza con impulso centrale noto equivalente a 8 m/s |
| 5 | Frenata scivoloso | Stesso impulso e stessi freni, coefficiente 0,25 |
| 6 | Recupero da due ruote | Posa iniziale inclinata di 20°, rilasciata alla gravità e ai contatti |
| 7 | Ribaltamento per gravità | Posa iniziale inclinata di 45°, senza spinte o rotazioni successive imposte |
| 8 | Curva e recupero | Stesso cerchio della prova 3; dopo almeno 0,15 s su due ruote il guidatore rilascia lo sterzo e frena |

Le pose iniziali e l’impulso delle frenate sono condizioni dichiarate del banco, non animazioni o scorciatoie della partita. Il cerchio e il recupero in curva partono da fermo: il sollevamento e il ribaltamento derivano da carichi e forze. Non c’è una soglia di velocità che faccia ruotare l’auto. L’osservazione del sollevamento nella prova 8 modifica soltanto i normali comandi del guidatore. Il ripristino manuale R è distinto dal recupero fisico.

## Risultati ripetibili

**39 esecuzioni e 33 confronti passati**, con Godot 4.5.1/Jolt. Sette esercizi a 60, 120 e 240 Hz fisici; per il cerchio e il recupero, confronto aggiuntivo con orologio di rendering simulato a 30, 60 e 144 FPS. L’esecuzione senza grafica non misura le prestazioni GPU.

Riscontri a 120 Hz:

| Misura | Risultato |
| --- | ---: |
| Salita massima sul piano a 8° | 2,83 m |
| Frenata asciutto da circa 8 m/s | 4,72 m |
| Frenata scivoloso dalla stessa velocità | 10,69 m |
| Primo sollevamento sostenuto nel cerchio | 8,32 m/s, circa 29,95 km/h |
| Velocità al superamento dell’orientamento di ribaltamento | 9,02 m/s, circa 32,47 km/h |
| Errore medio dal raggio di 20 m prima del sollevamento | 0,141 m |
| Differenza del primo sollevamento fra 120 e 240 Hz | 0,0183% |
| Differenza della velocità di ribaltamento fra 120 e 240 Hz | 0,0340% |

Nel recupero in curva viene raggiunto lo stesso primo sollevamento; l’auto torna verticale e si ferma senza ripristino. Nella prova con posa iniziale a 20° torna su quattro ruote; a 45° si adagia sul fianco, con collisioni anche della struttura alta. Sono riscontri di questi scenari, non una garanzia di recupero da qualunque incidente.

Il banco richiede che la forza tangenziale non superi il budget d’attrito, che la frenata scivolosa sia almeno 1,5 volte più lunga di quella asciutta e che il confronto 120/240 Hz delle velocità di sollevamento/ribaltamento rimanga entro il 5%. I confronti del ritmo di rendering consentono al massimo l’1% di scarto. Ogni prova controlla inoltre finitezza, completamento e criteri specifici: avanzamento in salita, arresto, orientamento, contatto su due ruote o recupero.

Le soglie sono criteri del banco, non proprietà Toyota certificate. La frenata sulla pendenza rimane leggermente cedevole perché il freno è regolarizzato a bassa velocità: non è un freno di stazionamento o un interblocco di parcheggio.

## Prove e dati da conservare

- `reports/dynamics_validation.json`: parametri, misure, esiti, comandi e SHA-256 degli ingressi del banco.
- `captures/dynamics/`: un log per ogni configurazione.
- `godot/scripts/lab_exercise.gd`: ambiente e guidatore condivisi tra laboratorio visibile e test; nessuna copia distinta delle forze.
- `godot/tests/lab_controls_bench.gd`: selezione con tasti e pulsanti, passaggio al manuale, riavvio della stessa prova e unicità del veicolo fisico; eseguito sia senza grafica sia nella finestra nativa.
- `captures/lab_exercises_4k.png`: controllo visivo della nuova interfaccia a 3840 × 2160.
- Telemetria interattiva in `user://telemetry`: carichi, velocità, input, sterzo, utilizzo dell’aderenza e velocità angolare.

Da PowerShell nella radice:

```powershell
.\.venv\Scripts\python.exe tools/validate_dynamics.py --godot '..\Strumenti\Godot-4.5.1\Godot_v4.5.1-stable_win64_console.exe'
& '..\Strumenti\Godot-4.5.1\Godot_v4.5.1-stable_win64_console.exe' --path . --fullscreen --script res://godot/tests/lab_controls_bench.gd
& '..\Strumenti\Godot-4.5.1\Godot_v4.5.1-stable_win64_console.exe' --path . --fullscreen --script res://godot/tests/render_bench.gd --log-file captures/render-smoke.log -- --exercise=2
```

Il test di interfaccia aspetta fotogrammi di rendering per la consegna degli eventi tastiera: attendere soltanto tick fisici produceva false mancate selezioni nella finestra nativa. La prova grafica con il cerchio in movimento e il nuovo pannello mantiene circa 60 FPS a 4K nel campione di 600 fotogrammi; dettagli nel rapporto GPU. Il risultato riguarda solo questi segnaposto.

## Passaggio successivo e limiti aperti

La prossima parte di P1 è fissare silhouette, scala uniforme e pose dei topolini nell’abitacolo e sulla coffa; adattare seduta, volante, appoggi e prolunghe alle zampe, poi provare sterzata, frenata e uscita sullo stesso rig. La massa sperimentale di 85 kg non determina l’anatomia finale.

Restano aperti il tensore completo nel corpo dinamico, flessione della struttura e reazioni indipendenti della passeggera, inclinazione quasi statica, confronto con/senza carico, slittamento con rotazione delle ruote, urti più ampi e calibrazione su terreni diversi. Il percorso reale, la visita, le animazioni e le build Linux/Windows non sono implementati da questa milestone.
