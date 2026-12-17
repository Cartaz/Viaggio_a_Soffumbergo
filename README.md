# Viaggio a Soffumbergo — Unreal Engine 5.8

Gioco 3D single-player e offline in **realismo fiabesco**. Una Toyota Yaris Hybrid rossa con albero maestro e coffa porta due topolini, Uaua e Bombi, da Faedis a Valle di Soffumbergo: guida sull'anello, sosta nel prato sotto il borgo, visita a piedi e ritorno senza ribaltarsi. Terreno LiDAR, edifici e strade seguono fonti documentate, ognuna con i propri limiti.

## Stato corrente (17 dicembre 2026)

| Area | Stato verificato | Ancora aperto |
|---|---|---|
| Guida | Giro fisico completo Chaos di **18.857,99 m, 31 fasi e 3 manovre**, senza ripristini né uscite dalla superficie guidabile. Superato sia in Editor sia con il vero `.exe` della candidata | Giro renderizzato a 4K/60 FPS sulla RX 6800 **non certificato** |
| A piedi | Uscita dalla Yaris, camminata di Uaua con Bombi che lo segue, rientro. Test nativi NullRHI superati a Valle, Campeglio e Canal, più una prova D3D12 a 1280×720 | Pathfinding, animazioni finali, camminata lunga nel borgo |
| Pacchetti Windows | Distribuzione stabile `4a05593a4282` (`build/DrivingWindows`). Candidata `onfoot_20261111_v1` qualificata 19/19 nell'ambito funzionale, **non promossa** (`release_promotion_authorized=false`) | Approvazione visiva e benchmark 4K |
| Territorio | 113 settori Landscape LiDAR a 0,5 m e circa 593.000 istanze di vegetazione PCG. Dati Eagle.fvg (DTM, DBM e due DSM) verificati su tutto il giro | Muri reali di Mont Joanes, facciate, fedeltà del borgo |

I dettagli e le prove di ogni voce sono nei documenti linkati sotto. Le sezioni datate che prima si accumulavano qui sono in [docs/CRONOLOGIA.md](docs/CRONOLOGIA.md). L'audit del 17/12/2026 è in [ANALISI.md](ANALISI.md).

## Come si avvia

Serve l'installazione locale completa: il checkout GitHub da solo **non basta** (vedi «Contenuti locali»).

- **Editor:** `Apri Unreal.cmd`, oppure `Unreal/SoffumbergoLab.uproject` con UE 5.8 (rilevato 5.8.4).
- **Gioco sul percorso:** `Avvia percorso Soffumbergo.cmd`, che usa il pacchetto in `build/DrivingWindows`, altrimenti l'Editor in modalità `-game`. Varianti: `Avvia terreno LiDAR.cmd` (mappa `ValleLiDAR`) e `Avvia territorio completo LiDAR.cmd` (`CircuitoSoffumbergo`). I tre launcher condividono gli argomenti 4K/60 definiti in `tools/launch_4k_args.cmd`.
- **Laboratorio di guida sintetico** (mappa `Lab`, preset A/B, solo per prove della fisica): `Avvia laboratorio Unreal.cmd`, tramite `launch_windows.ps1`.
- **Comandi:** W/S per avanti e indietro, A/D per sterzare, Spazio per frenare, C per cambiare vista, R per ripartire. Con l'auto ferma, E fa scendere: poi WASD e mouse muovono Uaua ed E vicino alla Yaris fa risalire. Esc per uscire.
- **Compilazione C++:** `build_unreal.ps1` (target Editor). Per un motore installato altrove si passa `-EngineRoot`; i tool Python leggono invece la variabile d'ambiente `UE_ROOT`.

## Verifiche

```
python -m compileall -q tools tests
python -m pip install -r requirements-tools.txt
python -m unittest discover -s tests
```

La CI GitHub (`.github/workflows/unreal_source.yml`) esegue solo questi controlli: non può avviare Unreal. Le modifiche al C++ vanno compilate con UE 5.8 e provate nel motore. Gli strumenti principali sono:
- `tools/run_driving_lap.py` per il giro completo;
- `-LabOnFootSmokeTest -CircuitTestStop=N` per il test a piedi;
- `tools/verify_on_foot_candidate.py` per verificare i pacchetti.

Bisogna sempre distinguere i risultati NullRHI da quelli renderizzati.

## Cartelle

- `Unreal/`: progetto e codice C++. Il modulo `SoffumbergoLab` contiene veicolo, topolini, GameMode, HUD e streaming del circuito; `SoffumbergoTerrainEditor` contiene gli importatori dell'Editor.
- `tools/`: pipeline GIS, importazioni, audit e collaudi. L'indice per area è in [tools/README.md](tools/README.md); i percorsi comuni sono in `tools/soffu_common.py`.
- `parameters/`: parametri versionati di strada, territorio, vegetazione e veicolo, compresi `profiles.json` e `mass_properties.json` (copie versionate dei file in `Unreal/Content/Data/`).
- `data/geography/`: geodati condivisibili, rilievi OSM e Street View, provenienza.
- `docs/`, `references/`, `reports/`: documentazione e tavole di riferimento.
- `tests/`: test Python eseguiti in CI.

## Contenuti locali esclusi da GitHub

Restano solo su questo PC, per dimensione, provenienza e diritti:
- `Unreal/Content/` (circa 6,1 GB, con mappe e asset importati);
- `terrain/`;
- le tessere LiDAR (`data/lidar/raw_20261020/`) e i dati Eagle.fvg (`results/eagle_bundle/`);
- `build/`, `results/` e `private/`.

Non ricostruire gli asset mancanti con finzioni non documentate. Un asset di gioco mancante produce un errore esplicito nel log (`/Game/Imported/...`).

## Storia e archivi

Unreal 5.8 è il motore scelto dal 22 ottobre 2026. Il vecchio progetto Godot è stato ritirato da `main` il 6 novembre e si trova in tre rami:
- [`archive/pre-unreal-cleanup-2026-11-06`](https://github.com/Cartaz/Viaggio_a_Soffumbergo/tree/archive/pre-unreal-cleanup-2026-11-06): ultimo stato committato prima della pulizia;
- [`archive/godot-working-tree-2026-11-06`](https://github.com/Cartaz/Viaggio_a_Soffumbergo/tree/archive/godot-working-tree-2026-11-06): i sorgenti Godot che erano rimasti non committati (script, test, tool e documenti; **senza** binari né asset MAH);
- [`archive/unreal-5-8-experiment-working-tree-2026-10-22`](https://github.com/Cartaz/Viaggio_a_Soffumbergo/tree/archive/unreal-5-8-experiment-working-tree-2026-10-22): il primo esperimento Unreal, compreso `bootstrap_unreal.py`.

La copia locale integrale, con manifesto SHA-256, è in `C:\Giochi\Archivi\Viaggio_a_Soffumbergo_20261106\Snapshot_audit_20261217`. Il ramo `wip/village-massing-20261111` conserva due tool di anteprima del borgo non ancora integrati.

Il 18 dicembre 2026 la repository è stata ricreata con una cronologia ripulita: niente percorsi personali, niente file sorgente del modello Yaris acquistato né mesh dei topolini (gli hash dei commit sono cambiati). La repository precedente, con le PR #1–#21, è archiviata come privata in `Cartaz/Viaggio_a_Soffumbergo_archivio_20261218`; la cronologia originale completa è anche nel bundle `Viaggio_a_Soffumbergo_cronologia_originale_20261218.bundle` della cartella di snapshot locale.

## Documentazione

[Stato dello sviluppo Unreal](docs/SVILUPPO_UNREAL.md) · [Strada guidabile](docs/STRADA_GUIDABILE.md) · [Territorio e vegetazione](docs/TERRENO_E_VEGETAZIONE.md) · [Stabilità grafica](docs/STABILITA_GRAFICA.md) · [Esplorazione a piedi](docs/ESPLORAZIONE_A_PIEDI_UNREAL_20261111.md) · [Pacchetto on-foot](docs/PACCHETTO_ONFOOT_UNREAL_20261111.md) · [Dati Eagle LiDAR](docs/EAGLE_LIDAR_VERIFICATO_20261111.md) · [Sopralluogo circuito](docs/CIRCUITO_SOPRALLUOGO.md) · [Cronologia](docs/CRONOLOGIA.md) · [Istruzioni per gli agenti](AGENTS.md)

**Licenze:** l'autore non ha ancora scelto una licenza generale per il gioco. Vedere [NOTICE.md](NOTICE.md) per dati OSM e FVG, riferimenti e asset di terzi.
