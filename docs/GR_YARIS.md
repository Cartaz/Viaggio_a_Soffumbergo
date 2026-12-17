# GR Yaris rossa — versione storica

Sostituita dalla Yaris Hybrid MAH su successiva richiesta dell’utente; vedere [modello attivo](YARIS_HYBRID_MAH.md).

Richiesta esplicita dell’utente, 19 ottobre 2026: partire da `gcmyarisgr/dlc.rpf`, cambiare il colore e mantenere anche l’allestimento GR. Il precedente modello Trend procedurale è conservato come lavoro storico.

Il pacchetto locale contiene `gcmyarisgr.yft`, `gcmyarisgr_hi.yft` e `gcmyarisgr.ytd`. Estratto l’archivio RPF aperto senza modificarlo. Importata la geometria ad alto dettaglio con Sollumz 2.9.0, szio 1.3.0.dev9 e PyMateria 0.2.0. Texture della mod acquisite dal dizionario YTD e impacchettate nel GLB. Materiale carrozzeria primario rosso, shader convertiti in PBR; per nero, pneumatici e piccola mappa speculare condivisi con GTA sono usati materiali locali, senza richiedere l’installazione di GTA V.

## File attivi

- `art/vehicles/gr_yaris/gr_yaris_red.glb`: modello rosso completo, autonomo.
- `art/vehicles/gr_yaris/gr_yaris_red_game.glb`: variante con foro da 0,32 × 0,32 m per l’albero, verificato con raggi sulla geometria.
- `art/source/gr_yaris/gr_yaris_red.blend`: sorgente convertito, materiali e immagini impacchettati.
- `godot/scenes/gr_yaris_visual.tscn`: ispezione del modello standard; `yaris_game_visual.tscn` è il collegamento attivo del laboratorio.
- `godot/tests/gr_yaris_check.gd`: prova della GR nel laboratorio; i vecchi test di quattro portiere/portellone descrivono il precedente modello Trend.

## Adattamento e limiti

La geometria viene scalata uniformemente per allineare il passo al laboratorio da 2,56 m. I quattro centri ruota e il raggio nominale sono adattati agli ancoraggi esistenti; l’unica ruota grafica della mod viene replicata correttamente sui quattro lati. Le due portiere e il volante hanno pivot effettivi. La GR è a tre porte; non vengono inventate porte posteriori. Il portellone non è articolato nella sorgente fornita e rimane statico. Le sedute/ancoraggi dei personaggi mantengono il fitting sperimentale; non sono un rilievo ergonomico. Masse, forze e pneumatici del laboratorio non diventano automaticamente quelli di una GR di serie.

La conversione usa il modello fornito dall’utente; nessuna licenza di pubblicazione viene attribuita agli asset della mod. L’archivio originale resta integro. Non viene pubblicata una release o modificata la visibilità della repository.

## Collaudo

Avvio dal comando originale verificato: **40 controlli superati, 0 errori**. Passano anche i 28 test generali Python e il controllo degli script. Dettagli e immagini in [Verifica locale](../reports/gr_yaris/VERIFICA.md). Non è una misura delle prestazioni in 4K del viaggio completo.
