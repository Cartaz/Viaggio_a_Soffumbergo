# Yaris Hybrid rossa — modello locale attivo

L’utente ha richiesto di sostituire la GR con `2021Toyota Yaris Hybird (No Driver) MAH Channel/2021Toyota Yaris Hybird MAH Channel.bussidmod`. Il file originale resta integro. L’intestazione dichiara titolo “2021Toyota Yaris Hybird”, descrizione “3d model by fisherman.”, autore “cvt MAH Channel”. Nessuna licenza di pubblicazione viene attribuita alla mod.

## Conversione

I quattro flussi dati sono stati letti come dati, senza eseguire il contenuto della mod. Recuperate tutte le undici texture KTX/ETC1, compresi canali alpha; immagini incorporate nei file finali. Convertite 56 mesh, quattro ruote, quattro portiere con specchietti e volante. Esclusi due oggetti ausiliari: il cubo del volume auto e il volante generico duplicato. Carrozzeria e calotte specchietti rosse, materiali PBR e vetri trasparenti. Abitacolo e volante adattati alla guida a sinistra del laboratorio.

Il passo è allineato ai 2,56 m del laboratorio, la larghezza nominale è 1,745 m. Le ruote seguono sospensioni, sterzo e rotolamento esistenti, con raggio nominale 0,31045 m. La variante di gioco include il foro da 0,32 × 0,32 m per l’albero, verificato sulla geometria. Il portellone non è separato nella sorgente e rimane statico. Gli ancoraggi dei personaggi sono un adattamento sperimentale.

## File

- `art/vehicles/yaris_hybrid_mah/yaris_hybrid_red.glb`: modello completo con immagini incorporate.
- `art/vehicles/yaris_hybrid_mah/yaris_hybrid_red_game.glb`: variante con apertura per l’albero.
- `art/source/yaris_hybrid_mah/yaris_hybrid_red.blend`: sorgente convertito con immagini impacchettate.
- `godot/scenes/yaris_hybrid_visual.tscn`: ispezione del modello; `yaris_game_visual.tscn` collega il modello al laboratorio.
- `godot/tests/hybrid_yaris_check.gd`: verifica della nuova integrazione; i test GR e Trend restano storici.

Masse, forze, pneumatici e scheletri di Bianca/Bernie restano quelli del laboratorio. I parametri da autobus della mod BUSSID non vengono importati. La conversione non costituisce una calibrazione fisica della Yaris di serie. La GR precedente e le sue sorgenti restano disponibili; nessuna release viene pubblicata.

## Prove eseguite

Godot 4.5.1 su Windows, avviato dal launcher esistente: 42 controlli superati senza errori, sei immagini del laboratorio ispezionabili in `reports/yaris_hybrid_mah/`. Verificati quattro contatti, massa unica di 1605 kg, apertura/chiusura di tutte le portiere, visuali, scheletri a 35 ossa, accelerazione, rotolamento, sterzo, sospensioni, frenata e reset. Superati anche i 28 test Python esistenti e il controllo dei tre script GDScript modificati. La camera dell’abitacolo è posizionata fra i sedili anteriori per evitare il poggiatesta. Queste prove riguardano il laboratorio, non il viaggio completo.

## Revisione superfici, badge e targhe

Su richiesta dell’utente: rimossi i due parabrezza e il lunotto duplicati (2.056 triangoli sovrapposti). La riflessione per la guida a sinistra ora coinvolge solo le isole del cruscotto; fanali, sottoscocca e finiture esterne conservano le loro coordinate originali. Separate fisicamente lenti e finiture sovrapposte da 0,8–2 mm. La vernice del tetto distingue le superfici esterne dai rivestimenti interni.

I badge anteriori e posteriori hanno simbolo cromato e fondo Hybrid azzurro e nero, colorato sulla geometria curva originale senza decalcomanie coplanari. Sostituite entrambe le targhe originali con geometria autonoma: `GK 299 DV`, fondo bianco, fasce blu, dodici stelle UE e I. Le scritte hanno una distanza fisica dal supporto.

Verifiche successive alla revisione: nessun triangolo esattamente duplicato nell’asset completo; 42 controlli del laboratorio superati, nessun errore; dodici viste native con primi piani e giro attorno all’auto, conservate in `reports/yaris_hybrid_mah/surface-review/`. Archivio BUSSID, fisica, launcher e personaggi verificati identici tramite SHA-256. Le prove visive documentano le zone controllate e non costituiscono un controllo di ogni possibile inquadratura.

## Correzione del montante posteriore

Corretta la chiazza nera segnalata nello screenshot dell’utente: la finitura dei pannelli del tetto e dei montanti è ora assegnata per componenti geometriche complete, evitando confini a zigzag fra triangoli rossi e neri. Conservate le guarnizioni e le cornici dei vetri separate. Verificati entrambi i montanti con due primi piani nel laboratorio nativo, oltre alle dodici viste esistenti; immagini `reports/yaris_hybrid_mah/pillar_right.png` e `pillar_left.png`. La correzione modifica soltanto i materiali; geometria, badge, targa GK 299 DV, fisica e personaggi restano invariati.
