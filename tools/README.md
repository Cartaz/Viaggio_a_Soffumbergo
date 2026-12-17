# Indice dei tool

Ogni file di `tools/` compare qui una sola volta, raggruppato per area; il test `tests/test_tools_index.py` lo verifica. La descrizione riassume la docstring del file, che resta la fonte autorevole.

Legenda:
- **(UE)** = script Python da eseguire *dentro* Unreal Editor (`import unreal`). Non lanciarlo con Python normale.
- **(lib)** = importato da altri tool. Se lo modifichi, esegui `python -m unittest discover -s tests` e i collaudi delle aree che lo usano.
- **∅** = non citato da documenti, test o altri tool (censimento del 17/12/2026). Di solito è un passo una tantum legato a una candidata ormai superata. Leggi il codice e i relativi `results/` prima di riusarlo; non è stato cancellato per conservare la riproducibilità dei rapporti.

Percorsi comuni: `soffu_common.py` fornisce `ROOT`, `UE_ROOT` (sovrascrivibile con la variabile d'ambiente `UE_ROOT`), `UE_EDITOR_CMD` e `UNREAL_PAK`.

## Librerie e percorsi comuni
- `soffu_common.py` (lib) — radice del progetto e percorsi di Unreal Engine 5.8.
- `road_surface.py` (lib) — interroga i triangoli d'asfalto generati, in centimetri Unreal.
- `road_geometry.py` (lib) — geometria stradale derivata; non deduce mai la carreggiata reale dal DTM.
- `road_alignment.py` (lib) — correzioni d'asse limitate a tre scarpate osservate.
- `road_clearance.py` (lib) — supporto prudente del terreno nativo sotto la superficie stradale.
- `road_surface_fairing.py` (lib) — limita le pendenze della pavimentazione senza toccare il DTM.
- `roadside_joints.py` (lib) — sezioni e giunti condivisi delle strutture a bordo strada.
- `bank_transition.py` (lib) — sottofondo relativo alla strada su una scarpata osservata.
- `native_shoulder_overlay.py` (lib) — strato di terra conforme alla griglia nativa del Landscape.
- `distant_terrain_mesh.py` (lib) — mesh lontane con bordi fini originali.
- `navigation_alignment.py` (lib) — riporta punti documentati su un allineamento versionato.
- `navigation_line.py` (lib) — linea di guida al nodo ovest del ponte di Canal.
- `observed_roadside_extent.py` (lib) — limita i tratti ingegnerizzati alla topologia osservata.
- `prepare_reentry_checks.py` (lib) — sceglie l'area d'erba per la prova di rientro; le sue funzioni sono usate da 15 tool.

## Terreno LiDAR e mondo del circuito
- `inventory_lidar.py` — catalogo delle tessere LiDAR locali rispetto al percorso.
- `build_lidar_mosaic.py` ∅ — convalida e unisce i DTM, campionando il percorso candidato.
- `prepare_lidar.py` ∅ — campioni esatti → Landscape 505×505, senza rumore né ricampionamento.
- `export_world_tiles.py` — esporta l'intero mosaico come tessere Landscape native con buchi.
- `import_world_tiles.py` (UE) — importa o riprende le tessere del mosaico.
- `stitch_world_lods.py` (UE) ∅ — LOD dei bordi condivisi fra Landscape geografici.
- `prepare_circuit_world.py` — pubblica a runtime solo le tessere native verificate.
- `run_circuit_survey.py` — prova tutti i campioni del terreno con il caricamento asincrono nativo.
- `audit_lidar_native_coverage.py` ∅ — copertura e quantizzazione dal mosaico alle tessere native.
- `review_route_terrain.py` ∅ — copertura LiDAR valida e tratti ripidi da rivedere.
- `choose_terrain_spawn.py` ∅ — punto stradale poco pendente per prove su terreno nudo.
- `create_lidar_scene.py` (UE) ∅ — prima scena LiDAR (dopo la compilazione dei moduli editor).
- `create_circuit_scene.py` (UE) ∅ — scena persistente dell'intero territorio.
- `prepare_lidar_play_scene.py` (UE) ∅ — veicolo reale, camere e luce nella mappa LiDAR.
- `verify_lidar_scene.py` (UE) ∅ — riapre il Landscape salvato e ispeziona la sorgente PCG.
- `run_lidar_checks.py` — prove del veicolo Chaos sulla mappa LiDAR salvata.
- `summarize_circuit_validation.py` ∅ — separa le prove del terreno dall'obiettivo di guida completo.
- `benchmark_lidar_render.py` ∅ — diagnostica 4K parziale, auto ferma; non è un benchmark del gioco.

## Paesaggio lontano
- `prepare_distant_terrain.py` ∅ — prepara le tessere lontane con fonte, senza renderer.
- `refine_distant_terrain.py` — affina le celle lontane respinte.
- `audit_distant_terrain.py` — diagnostica radiale delle quote rispetto ai punti di vista registrati.
- `audit_distant_terrain_mesh.py` — ispeziona mesh lontane, cuciture e sonde R16.
- `prepare_distant_world.py` — prepara la geometria lontana verificata in un mondo isolato.
- `import_distant_world.py` (UE) — importa mesh lontane senza collisione e verifica dopo il ricaricamento.
- `run_distant_world_import.py` — esegue l'importazione precedente fino alla vera terminazione.
- `audit_distant_native_buffers.py` (UE) — legge i buffer LOD nativi senza disegnare.
- `run_distant_native_buffers.py` ∅ — esecuzione NullRHI sequenziale dell'audit precedente.

## Strada guidabile, candidate e pacchetti
- `review_alignment_draft.py` ∅ — controllo geometrico rapido prima di una bozza stradale.
- `build_driving_world.py` ∅ — strada candidata completa più terreno nativo raccordato.
- `import_driving_world.py` (UE) ∅ — importa strada e Landscape raccordato, preservando le mappe sorgente.
- `check_pavement_solver.py` ∅ — test di regressione analitici del risolutore della pavimentazione.
- `audit_pavement_gradients.py` ∅ — pendenze reali dei triangoli stradali serializzati.
- `audit_road_grading.py` ∅ — sterri e riporti residui rispetto al Landscape sorgente.
- `audit_grading_inventory.py` ∅ — inventario dei campioni modificati, cuciture comprese.
- `prepare_grading_review_queue.py` ∅ — priorità dei movimenti di terra da rivedere.
- `prepare_road_surface_probes.py` ∅ — sonde di larghezza, triangoli e collisione sotto i ponti.
- `run_road_survey.py` — controllo delle collisioni lungo tutta la carreggiata candidata.
- `package_road_draft.py` — esporta una candidata stradale senza sostituire la build attiva.
- `run_draft_road_check.py` — esegue una bozza stradale versionata senza attivarla.
- `verify_road_candidate.py` — controlli nativi di una candidata stradale esportata.
- `verify_candidate_cpu.py` ∅ — controlli dati e fisica su Windows, senza renderer.
- `verify_candidate_reentry.py` — prova di rientro renderizzata dopo una pipeline QA.
- `verify_runtime_revision.py` ∅ — verifica ed esporta una revisione del codice a dati invariati.
- `prepare_runtime_diagnostics.py` ∅ — versiona codice diagnostico preservando mondo e percorso.
- `review_candidate_cook.py` — revisione offline della compilazione dei materiali di un export.
- `record_build_manifest.py` ∅ — registra sorgenti, asset e pacchetto di un incremento.
- `fix_driving_presentation.py` (UE) ∅ — quote geografiche sopra il suolo dell'atmosfera.
- `check_circuit_launcher.py` ∅ — confronta il bootstrap esportato con la mappa del launcher.
- `launch_4k_args.cmd` — argomenti 4K/60 e percorso dell'Editor (sovrascrivibile con `UE_ROOT`) condivisi dai launcher `.cmd` in radice.

## Banchine, scarpate, drenaggio e strutture a bordo strada
- `prepare_bank_surface.py` ∅ — maschera del materiale di una scarpata osservata.
- `import_bank_surface.py` (UE) — materiale nativo in un livello PCG clonato.
- `run_bank_surface_import.py` ∅ — esegue l'importazione precedente fino alla terminazione.
- `prepare_bank_transition.py` — derivata locale isolata di una scarpata.
- `import_bank_transition.py` (UE) — clona una mappa e sostituisce heightfield e overlay.
- `audit_bank_transition.py` — audit indipendente della transizione di scarpata.
- `audit_steep_bank_preservation.py` ∅ — ricontrolla le tre scarpate riviste visivamente.
- `prepare_shoulder_repair.py` ∅ — sostituisce solo gli overlay di terra delle banchine.
- `import_shoulder_repair.py` (UE) — sostituisce l'overlay di terra nei livelli clonati.
- `run_shoulder_import.py` ∅ — importazione una tantum con prove di processo.
- `audit_shoulder_repair.py` ∅ — audit di immutabilità delle banchine sostituite.
- `prepare_shoulder_material_variant.py` ∅ — overlay di terra classificato per pendenza.
- `import_shoulder_material_variant.py` (UE) — materiale mascherato nei livelli clonati.
- `audit_shoulder_material_variant.py` ∅ — confronta la variante di materiale con la madre.
- `audit_bridge_shoulders.py` ∅ — strisce di banchina senza appoggio accanto ai ponti.
- `inspect_bridge_profiles.py` ∅ — sezioni DTM ai ponti mappati e confermati.
- `prepare_bridge_review.py` ∅ — separa le campate dei ponti dai profili su terreno nudo.
- `audit_drainage_margin.py` — margine asfalto-cordolo prima del drenaggio.
- `prepare_drainage_surface.py` — finitura locale sulla banchina esistente.
- `import_drainage_surface.py` (UE) — importa la finitura in un livello clonato.
- `run_drainage_surface_import.py` — esegue l'importazione precedente.
- `audit_drainage_assets.py` (UE) — rilegge materiali e texture salvati.
- `run_drainage_asset_audit.py` — esegue l'audit precedente in NullRHI.
- `prepare_roadside_structures.py` (lib) — strutture antropiche osservate in una derivata.
- `import_roadside_structures.py` (UE) — aggiunge le strutture ai livelli clonati.
- `audit_roadside_structures.py` — controlla i solidi importati rispetto all'asfalto.
- `audit_roadside_chain_connectivity.py` ∅ — interruzioni interne di guardrail e muretti.
- `verify_structure_draft.py` — verifica una derivata di strutture senza promuoverla.
- `run_structure_gallery.py` — tre viste del veicolo a ogni struttura osservata.
- `prepare_rockfall_edges.py` ∅ — rete paramassi drappeggiata e cordolo al piede.
- `prepare_masked_rockfall_variant.py` ∅ — rete con maschera esagonale metrica.
- `import_rockfall_edges.py` (UE) — aggiunge rete e cordolo nei livelli clonati.
- `audit_rockfall_edges.py` — audit di preservazione e ingombro della rete.
- `run_guardrail_check.py` (lib) — contatto fisico lento con il guardrail e retromarcia.
- `run_guardrail_coverage.py` ∅ — la prova precedente su tutti e sei i guardrail osservati.

## Itinerario, guida e manovre
- `prepare_driving_itinerary.py` ∅ — risolve la deviazione del panorama documentata.
- `plan_stop_maneuvers.py` ∅ — manovre avanti e indietro dentro asfalto e banchine.
- `audit_maneuver_clearance.py` ∅ — ingombri pianificati contro superfici e impronte OSM.
- `run_driving_lap.py` — guida la Yaris reale con i soli comandi; una cartella di prove per ogni giro.
- `background_driving_lap.py` ∅ — esecutore di prove lunghe con log persistenti.
- `analyze_driving_frames.py` ∅ — riassume la telemetria dei frame di un giro.
- `analyze_driving_hitch_context.py` ∅ — contesto temporale degli scatti di un giro renderizzato.
- `run_input_checks.py` — prova i comandi da tastiera nel viewport nativo in 4K.
- `prepare_reentry_review_inventory.py` ∅ — ricerca più fitta degli accessi, con i rifiuti contati.
- `link_unchanged_reentry_review.py` ∅ — riusa un accesso osservato dopo i controlli geometrici.
- `run_reentry_check.py` — prova di uscita e rientro in una copia isolata del gioco.
- `prepare_route_review.py` ∅ — anomalie LiDAR collegate alle stazioni Street View.
- `run_sky_capture_stability.py` ∅ — prova lunga 4K/60 nel punto di un crash precedente.
- `collect_shutdown_evidence.ps1` ∅ — raccoglie le prove di arresti e riavvii di Windows.
- `inspect_gpu_watchdog.cpp` ∅ — diagnostica del watchdog GPU (sorgente da compilare a parte).

## Vegetazione PCG
- `prepare_vegetation_masks.py` ∅ — copertura OSM allineata alla griglia del Landscape.
- `build_vegetation_scene.py` (UE) ∅ — foliage nativo e generazione PCG sul Landscape LiDAR.
- `fetch_world_vegetation_cover.py` ∅ — estratto OSM in sola lettura per l'intero territorio.
- `prepare_world_vegetation_masks.py` ∅ — maschere su tutta la griglia con esclusioni per tipo di pianta.
- `refine_world_vegetation_masks.py` ∅ — esclude i terreni gestiti ambigui.
- `audit_world_vegetation_masks.py` ∅ — controlla le maschere accettate contro geometria e NoData.
- `prepare_world_vegetation.py` ∅ — isola i livelli PCG dell'intero mondo.
- `import_world_vegetation.py` (UE) — PCG nativo sui livelli isolati, con prove di rigenerazione.
- `run_world_vegetation_import.py` — esegue l'importazione precedente.
- `audit_world_vegetation.py` — trasformazioni PCG salvate contro geometria e terreno.
- `verify_world_foliage_assets.py` (UE) ∅ — percorso facoltativo degli scafi dei tronchi.
- `run_pcg_runtime_census.py` — censisce le istanze PCG in streaming e le confronta con l'Editor.

## Edifici, Mont Joanes e fonti regionali (FVG, Eagle)
- `prepare_building_context_review.py` ∅ — inventario degli edifici a bordo strada da verificare.
- `audit_driven_building_clearance.py` ∅ — pose campionate del telaio contro le impronte mappate.
- `audit_swept_building_clearance.py` (lib) — inviluppo del telaio fra pose fisiche registrate.
- `review_mont_joanes_clearance.py` (lib) — tavole dei conflitti di Mont Joanes.
- `fetch_fvg_building_footprints.py` (lib) — piccola istantanea WFS FVG con provenienza.
- `compare_fvg_building_footprints.py` (lib) — impronte regionali contro OSM e asfalto.
- `audit_fvg_full_lap_clearance.py` — giro completo contro tutti gli edifici regionali.
- `render_fvg_hotspot_overview.py` — mappe di confronto pubbliche con attribuzioni.
- `audit_mont_joanes_height_sources.py` (lib) — altimetria degli hotspot di Mont Joanes, solo come evidenza.
- `inspect_eagle_bundle.py` (lib) — inventario sicuro dello ZIP Eagle.fvg senza estrarlo.
- `extract_eagle_route_surfaces.py` — estrazione verificata di DBM e DSM per le tessere del percorso (`--archive` obbligatorio).
- `audit_eagle_route_coverage.py` — copertura di tutte le pose f437 nei quattro prodotti.
- `audit_eagle_surface_clearance.py` — evidenza LiDAR verticale nelle sovrapposizioni telaio/impronta.

## Esplorazione a piedi e candidata Windows
- `package_on_foot_candidate.py` — crea una candidata Windows separata dopo un giro completo nativo.
- `verify_on_foot_candidate.py` (lib) — prove native della candidata a piedi.
- `attest_on_foot_candidate.py` — gate di qualifica in sola lettura (non promuove mai).
