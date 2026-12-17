# Personaggi e banco pose

**Banco precedente conservato.** La versione attiva di Bianca e Bernie è descritta in [Personaggi](PERSONAGGI.md) e [Animazioni](ANIMAZIONI.md). Questo banco usa mouse_rig_legacy.json e si avvia con Avvia banco precedente.cmd.

Aggiornamento del 19 ottobre 2026: **topolini cartooneschi bipedi con guidatore seduto**. Il riferimento principale delle proporzioni è ora Emile di Ratatouille, indicato dall’utente dopo i due riferimenti di posa: ventre ampio, spalle strette, arti corti. Nell’ultima revisione l’utente ha chiesto **musetto a punta carino e nessun dente visibile**. Rimangono lunghezze ossee fisse, scala uniforme e comandi adattati alle zampe.

## Consegna eseguibile

Aprire `Avvia personaggi.cmd`. Il banco ha cinque viste: insieme auto/coffa, guidatore e comandi, profilo di seduta e rinvii, passeggera in piedi sulla coffa, posa e passo su due zampe. I tasti 1–5 scelgono la vista, F11 cambia schermo intero e Esc esce. La dimostrazione muove sterzo e pedali; disattivandola si usano i tre cursori. Un interruttore mostra ossa e punti di appoggio.

I tre esemplari visibili usano lo stesso rig di **18 ossa**: guidatore seduto, passeggera in piedi e campione di passo bipede sul posto. Le misure ossee non cambiano tra le pose. Il nuovo modello è scolpito proceduralmente in Blender: torso, testa, guance e muso formano una superficie continua; arti e coda hanno superfici continue pesate sulle ossa. Corpo e testa si deformano con pesi sfumati. Occhi con iride, pupilla, riflesso, palpebre e sopracciglia; orecchie con bordo e interno, dita arrotondate, vibrisse e sorriso chiuso. Nessuna geometria di denti o singoli peli.

La geometria è originale, senza mesh o pixel del riferimento incorporati. Il generatore riproducibile è `tools/blender/build_mouse.py`; legge la posa canonica `data/config/mouse_bind_pose.json`. Il sorgente locale è `art/source/generated/soffumbergo_mouse.blend`, l’asset caricato dal gioco è `godot/assets/characters/soffumbergo_mouse.glb`. Il modello candidato ha 661.636 triangoli e 36 parti; ottimizzazione e topologia di produzione restano aperte. I materiali del pelo usano variazioni di colore sui vertici, senza texture fotografiche.

Scala uniforme candidata: **1,10**. Questa scala è stata scelta per far rientrare il personaggio eretto nell’ingombro provvisorio del tetto. La massa di 85 kg del laboratorio fisico non è stata trasferita al modello grafico né assunta come massa finale. Il banco pose non aggiunge corpi fisici e non cambia masse o inerzie del laboratorio di guida.

## Comandi e seduta

La seduta di studio è rialzata di 15 cm e accorciata davanti ai pedali. Il guidatore mantiene il bacino sul cuscino, le posteriori sui pedali prolungati e le anteriori sulla presa circolare compatta. Queste sono modifiche narrative di studio, non misure di un abitacolo Toyota reale.

Freno e acceleratore hanno due meccanismi distinti a parallelogramma. Le leve di ingresso sono lunghe 20 cm, quelle di uscita 10 cm; la biella conserva la lunghezza durante l’intera corsa. La corsa verticale all’appoggio è 4 cm, quella al pedale originale 2 cm. Il bersaglio delle posteriori tiene conto dello spessore dell’appoggio e della pianta della zampa, anziché mettere il centro della zampa dentro il pedale.

L’IK segnala un bersaglio irraggiungibile e mantiene comunque le lunghezze; non prolunga le ossa. È solo una prova cinematica: non comprende carichi sui rinvii, ritorno elastico, urti o guida attraverso il meccanismo fisico.

## Verifiche effettuate

Il banco `godot/tests/character_fit_bench.gd` esegue **5.120 controlli** sulle pose effettive di Skeleton3D: 27 combinazioni di sterzo/acceleratore/freno, passeggera, 120 fasi del passo, lunghezze delle aste, regioni esterna e interna irraggiungibili e corsa dei due lati. Tutti passati. Gli errori numerici di lunghezza e contatto sono inferiori a un micrometro; questo non significa che l’anatomia sia approvata o che siano state validate tutte le collisioni.

Il banco `mouse_asset_bench.gd` aggiunge **182 controlli** sull’asset importato: 18 ossa, assi di riposo dopo la conversione Blender/glTF, collegamento delle mesh e pesi normalizzati su 332.203 vertici. Questo controllo copre anche la correzione degli assi necessaria per evitare rotazioni errate delle superfici, che il solo test delle posizioni ossee non rileva.

Il banco GPU ha prodotto cinque viste e una vista dello scheletro a **3840 × 2160**. Nel campione di 600 fotogrammi, con tre personaggi animati, mantiene circa 60 FPS sulla RX 6800, p95 16,785 ms e p99 16,908 ms. Misure correnti in `reports/character_render_validation.json`; prove del rig in `reports/character_fit_validation.json`; immagini in `captures/characters/`. `character_visual_review.gd` produce inoltre fronte, tre quarti, profilo e posa di guida senza pannello, usando lo stesso asset e le stesse luci del gioco.

```powershell
& '..\Strumenti\Godot-4.5.1\Godot_v4.5.1-stable_win64_console.exe' --headless --path . --script res://godot/tests/character_fit_bench.gd --quit-after 300
& '..\Strumenti\Godot-4.5.1\Godot_v4.5.1-stable_win64_console.exe' --path . --fullscreen --script res://godot/tests/character_render_bench.gd
```

## Ancora aperto

Revisione finale della sagoma, ottimizzazione e topologia di produzione, raccordo delle spalle e limiti delle deformazioni, abiti da picnic e differenziazione dei due protagonisti, cintura, passaggio attraverso la portiera, scaletta, camminata con collisioni del terreno e reazioni fisiche dei passeggeri. Il campione del passo è sul posto e non dimostra assenza di pattinamento lungo un percorso. La carrozzeria è una sezione di studio e non la Yaris definitiva. I vecchi output Blender del primo generatore restano ingombri storici e non rappresentano questa revisione bipede.
