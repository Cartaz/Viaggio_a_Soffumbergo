# ANALISI — audit completo del 17 dicembre 2026

Ambito: progetto attivo `C:\Giochi\Sviluppo\Viaggio a Soffumbergo Unreal`, repository GitHub `Cartaz/Viaggio_a_Soffumbergo` (pubblica) e archivio storico `C:\Giochi\Archivi\Viaggio_a_Soffumbergo_20261106`.
Durante l'audit non è stato modificato nessun file di progetto. Il report distingue **[V] verificato** (eseguito o letto nel codice) da **[S] sospetto** (da confermare).

## Riassunto in 5 righe

1. Il nucleo è sano: il C++ Unreal compila con UE 5.8.4, i 62 test Python passano e il test nativo a piedi (NullRHI) supera la prova. **Conviene sistemarlo, non riscriverlo.**
2. Il rischio più grave non riguarda il codice ma l'**ordine del lavoro**: la PR #20 è aperta, con la CI annullata dopo 365 ore, e il suo contenuto si trova anche come modifiche non committate su `main`. Due tool esistono solo sul disco.
3. L'archivio storico contiene **lavoro mai salvato su GitHub** (circa 330 file Godot non committati), mentre il README dichiara che il ramo di archivio ne è una «copia integrale». Non è così.
4. Metà dei 141 tool Python non è referenziata da nessuna parte. Documentazione e AGENTS.md sono registri cronologici in sola aggiunta, con affermazioni superate e 15 riferimenti a tool rimossi. Per un agente che li legge, sono la principale fonte di confusione.
5. `LabVehicle.cpp` è una classe tuttofare (915 righe) con letture JSON non protette. I test «contratto» C++ cercano stringhe esatte nel sorgente e bloccano ogni rifattorizzazione.

## 1. Cos'è e come si avvia

- **Scopo:** gioco single-player offline in UE 5.8. Una Yaris con albero maestro guida da Faedis a Valle di Soffumbergo, poi i topolini Uaua e Bombi esplorano a piedi. Terreno LiDAR FVG reale e dati OSM/FVG.
- **Stack:** C++ UE 5.8, con modulo runtime `SoffumbergoLab` (2.681 righe, 22 file) e modulo editor `SoffumbergoTerrainEditor`. Circa 14.800 righe di Python in 141 tool (pipeline GIS, import in Unreal, collaudi). Launcher `.cmd`/`.ps1` e CI GitHub su Ubuntu (solo Python).
- **Avvio:** `Apri Unreal.cmd` (editor) oppure `Avvia percorso Soffumbergo.cmd` (pacchetto in `build/DrivingWindows`). Il checkout GitHub da solo **non basta**: `Unreal/Content` (6,1 GB), `terrain/`, `build/` (70 GB), `results/` (14 GB) e i dati LiDAR esistono solo in locale.

### Prove eseguite oggi [V]

| Prova | Esito |
|---|---|
| `python -m compileall -q tools tests` | OK |
| `python -m unittest discover -s tests` (.venv, Python 3.12.14) | **62/62 OK** in 0,29 s |
| Build UBT `SoffumbergoLabEditor Win64 Development` (UE 5.8.4) | **Succeeded**: sorgenti già aggiornati, eseguito solo il link. Un avviso `[Upgrade] IncludeOrderVersion = Unreal5_6` |
| Test nativo `-LabOnFootSmokeTest -CircuitTestStop=1 -nullrhi` su `CircuitoGuidabile` | **passed=true** in 33 s. Uaua 113 cm, Bombi 128 cm, auto spostata di 0,07 cm. Nessun errore del gioco nel log; 21 warning, tutti dell'editor (`LogEditorDataStorageUI`) |
| Mappe e pacchetti richiamati dai launcher | Presenti (`Lab`, `ValleLiDAR`, `CircuitoSoffumbergo`, `CircuitoGuidabile`, 3 exe) |
| Scansione dei segreti nella cronologia git (repo attuale + repo archiviato, 152+21 commit) | Nessuna chiave, token o password trovati |
| GitHub | Repo **pubblica**, senza licenza. 4 PR aperte (#1, #3, #10, #20), 19 rami remoti. L'ultima CI (#20) è **annullata dopo 365 ore** |

Non eseguiti: giro completo di 18,9 km, prova D3D12/4K e packaging. Richiedono ore e i report esistono già in `results/`. Non li ho rieseguiti né certificati.

## 2. Problemi trovati

### Gravità ALTA

**A1. Lavoro non salvato nell'archivio storico** [V]
- `C:\Giochi\Archivi\...\Viaggio a Soffumbergo` (repo Godot) ha **23 file modificati e 307 non tracciati** sul ramo `main`. Rispetto al ramo GitHub `archive/pre-unreal-cleanup-2026-11-06`, **475 file mancano e 45 sono diversi**. Tra i mancanti ci sono 57 script `godot/scripts`, 69 test `godot/tests`, una ventina di tool (`validate_*.py`, `sync_*.py`, `tools/blender`, `tools/coffa`), 12 config `data/config` e 7 file `data/geography`. Il ramo di archivio ha 18 script e 7 test Godot, contro i 75 e 75 in locale.
- Di conseguenza `README.md:9` («una copia integrale dello stato precedente… è recuperabile dal ramo archive») è **falso**.
- La worktree `Soffumbergo-Unreal-5-8` (7,5 GB, di cui 7,4 GB in `experiments/unreal_5_8`) ha un file `.git` che punta a un percorso che non esiste più, quindi git non funziona lì. I suoi commit (`experiment/unreal-5-8`, `84f47cf`) sono già in `origin/main`. Lo stato della cartella di lavoro però non è verificabile con git. Contiene, tra l'altro, il `bootstrap_unreal.py` citato dal codice (vedi M6).
- **Correzione:** congelare l'archivio in uno ZIP con manifesto SHA-256 (senza cancellare nulla). Poi decidere se committare i sorgenti Godot e i tool in un nuovo ramo `archive/godot-working-tree-2026-11-06`, escludendo gli asset MAH non ridistribuibili, e correggere il README.

**A2. `main` locale sporco e duplicato della PR #20 aperta, con CI bloccata** [V]
- Le modifiche locali (`AGENTS.md`, `README.md`, il doc `PACCHETTO_ONFOOT…` e 3 tool con i relativi 3 test) sono **identiche byte per byte** a `origin/feature/on-foot-packaged-qualification-20261111` (PR #20). La run CI 43097237009 della PR risulta «cancelled» dopo 365 ore.
- Due tool **non stanno in nessun ramo**: `tools/extract_eagle_dbtsped_layers.py` e `tools/prepare_village_massing.py`. Il secondo importa `shapefile` (pyshp), installato nel `.venv` ma **assente da `requirements-tools.txt`**. Se venisse committato con un test, la CI fallirebbe.
- Anche il clone locale è **shallow** (`git rev-parse --is-shallow-repository` restituisce `true`): in locale si vedono solo 21 commit, quindi niente blame o bisect sulla storia completa.
- **Correzione:** rilanciare la CI della PR #20 e fare il merge se è verde. Ripulire `main` con un pull dopo il merge, senza `reset` distruttivi. Spostare i 2 tool orfani in un ramo dedicato, aggiungendo `pyshp` ai requisiti. Infine `git fetch --unshallow`.

### Gravità MEDIA

**M1. Documentazione e istruzioni per agenti non allineate** [V]
- `docs/SVILUPPO_UNREAL.md:1` è datato «22 ottobre 2026», eppure AGENTS.md lo impone come lettura obbligatoria.
- `README.md` e `AGENTS.md` sono registri cronologici in sola aggiunta. Esempi: `README.md:17` «report aggiornati al 25 ottobre» e `README.md:19` «Non è stato eseguito un nuovo collaudo» sono superati dalle sezioni dell'11 novembre più in basso. AGENTS.md contiene 2 «Note storiche» superate.
- 15 documenti citano **tool o test rimossi**: `check_project.py`, `fetch_geography.py`, `prepare_route.py`, `extract_sector_b.py`, `build_qgis_survey.py`, `reconstruct_loop_candidate.py`, `import_valle_lidar05.py`, `test_sector_*.py`, `test_circuito_f.py` e altri. Sono in `docs/ACQUISIZIONE_FONTI_GIS.md`, `QGIS_LIDAR_SOPRALLUOGO.md`, `SETTORE_B/C/E/F/V_*.md`, `TRACCIATO_OSM_CANDIDATO_20261020.md` e `reports/SETTORE_A_SOPRALLUOGO.md`.
- **Correzione:** riscrivere README e AGENTS come **stato corrente** (≤ 1 pagina ciascuno) e spostare la cronologia in `docs/CRONOLOGIA.md`. Aggiornare `SVILUPPO_UNREAL.md`. Segnare i dossier di ottobre come «storici (tool in archivio)».

**M2. Circa 68 tool senza alcun riferimento** [V per il conteggio, S per «morto»]
- 68 dei 141 file in `tools/` non sono citati da documenti, test, script né da altri tool. Esempi: `analyze_driving_frames.py`, `background_driving_lap.py`, `create_circuit_scene.py`, `create_lidar_scene.py`, `fix_driving_presentation.py`, `prepare_lidar.py`, `review_alignment_draft.py`, `verify_candidate_cpu.py` e `inspect_gpu_watchdog.cpp`. Molti sono passi una tantum legati a candidate superate (hash `1a13…`, `aeb2…`, `e37b…`).
- **Correzione:** creare un `tools/README.md` con un indice «pipeline attiva / collaudo / storico». Spostare i tool storici in `tools/legacy/` dopo averli confermati uno per uno. Nessuna cancellazione finché un collaudo li cita in `results/`.

**M3. Librerie travestite da script e percorsi duplicati** [V]
- `prepare_reentry_checks.py` è importato come libreria da **15 tool** e `road_surface.py` da 27. Una modifica allo «script» rompe silenziosamente molti audit.
- Il percorso `C:/Program Files/Epic Games/UE_5.8/...` è ripetuto in **22 tool** e 5 launcher (`run_*.py`, `package_road_draft.py:15`, `package_on_foot_candidate.py:26`, …).
- `tools/extract_eagle_route_surfaces.py:22` ha come default un file ZIP nella cartella Download dell'utente (`C:\Users\<nome>\Downloads\…`), un percorso personale finito su una repo **pubblica**.
- **Correzione:** creare un modulo `tools/soffu_common.py` con `ROOT`, `UE_ROOT` (con override tramite variabile d'ambiente `UE_ROOT`) e helper `digest`/JSON. Estrarre le funzioni condivise da `prepare_reentry_checks.py`. Rendere obbligatorio l'argomento `--archive`.

**M4. `LabVehicle.cpp` è una classe tuttofare** [V]
- Lo stesso file contiene pawn veicolo, telemetria CSV, benchmark, smoke test a piedi (`:437-548`), controllo input, scena sintetica del «laboratorio» nel GameMode (`:772-915`), check del terreno e HUD.
- Il controllo dei nomi mappa è duplicato 3 volte (`:168`, `:741`, `:774`). Molte righe sono one-liner illeggibili (es. `:764`).
- **Correzione:** separare in `LabDiagnostics` (smoke, benchmark, telemetria), `LabGameMode` e `LabHUD`, con un helper `IsGeographicMap()`. **Prerequisito:** M5, perché i test attuali vietano lo spostamento del codice.

**M5. Test «contratto» C++ fragili** [V]
- `tests/test_on_foot_unreal_contract.py` verifica stringhe esatte del sorgente, per esempio `assertIn("bInputCheck||CircuitPilot||InputKeys.Num()||BenchmarkSeconds>0", cpp)` e `assertIn("Friend->Destroy()", car)`. Basta uno spazio o una rifattorizzazione per farli fallire, ma non provano il comportamento. Il comportamento reale lo dimostrano solo i report nativi in `results/`.
- **Correzione:** ridurli agli invarianti davvero statici (mappature input, assenza di `SetActorLocation` e `TeleportTo` nei topi). Affidare il resto a un runner nativo ripetibile, come `verify_on_foot_candidate.py`, documentato come collaudo locale.

**M6. Letture JSON non protette nel C++ (crash invece di un errore chiaro)** [V]
- `LabVehicle.cpp:190-195`: `Com[2]` e `Tensor[2]->AsArray()[2]` senza controllo delle dimensioni.
- `LabVehicle.cpp:764`: `Points[Index+1]` senza `IsValidIndex`.
- `CircuitDrivePilot.cpp:39-46`: `Route[I]` fino a `Stop`, e `Poses[1]` presuppone almeno 2 pose.
- `LabVehicle.cpp:698`: `FindConsoleVariable(...)->GetInt()` senza controllo null. `LabVehicle.cpp:666`: `GetFirstPlayerController()->` senza controllo.
- `LabVehicle.cpp:200`: il messaggio invita a eseguire `bootstrap_unreal.py`, che esiste solo nell'archivio.
- I dati provengono dalla pipeline interna, quindi il rischio è un crash poco diagnosticabile nei collaudi, non un problema di sicurezza.
- **Correzione:** aggiungere controlli delle dimensioni con `UE_LOG(Error)` e un fallimento esplicito. Aggiornare il messaggio.

**M7. File in radice orfani o divergenti** [V]
- `presets.json` non è usato da nessuno e contiene ancora chiavi `"godot"`.
- `profiles.json` in radice **differisce** da `Unreal/Content/Data/profiles.json`, che è quello letto da `LabVehicle.cpp:279`. La copia in radice è obsoleta e trae in inganno.
- `launch_windows.ps1` avvia la mappa `Lab` con i soli preset A/B (il codice supporta anche C). È il «laboratorio» di ottobre, ma il README non lo spiega.
- I 3 launcher `Avvia *.cmd` ripetono la stessa riga di argomenti di circa 300 caratteri.
- **Correzione:** rimuovere o spostare `presets.json` e `profiles.json` in radice dopo conferma. Creare un unico `launch.ps1 -Map … -Package …` richiamato dai `.cmd`.

**M8. Ordine su GitHub** [V]
- Le PR #1 (`codex/topolini-models`), #3 (`survey/sector-d-borgo-alto`) e #10 (`feat/valle-3d-0.1`) sono aperte da ottobre e appartengono all'era Godot. Ci sono 19 rami remoti, di cui 13 già fusi.
- **Correzione:** chiudere le PR obsolete con un commento che punti all'archivio. Eliminare i rami fusi, tranne `archive/*`.

**M9. Diritti con repo pubblica** [S]
- Nessuna licenza: è una scelta legittima, già documentata in `NOTICE.md`.
- Il ramo pubblico `archive/pre-unreal-cleanup-2026-11-06` contiene `art/vehicles/yaris_2022/*.glb`, `art/source/yaris_2022/*.blend` e render PNG. Bisogna verificare che siano modelli propri e non derivati da MAH o Toyota.
- I nomi originali dei topolini corrispondevano a personaggi Disney. **Deciso il 18/12/2026:** si chiamano Uaua e Bombi; l'aspetto resta quello attuale.
- **Correzione:** decisione dell'autore. Eventualmente rendere privata la repo finché i diritti non sono chiariti.

**M10. Spazio su disco** [V]
- `build/` occupa **70 GB** in 21 cartelle: copie QA da circa 4 GB ciascuna (`Q1d27…`, `Q65c5…`, `Q8809…`, `Qaeb2…`, `Qe37b…_v2`, `StructureGalleryQA` 13 GB, `ReentryCandidateQA` 7,3 GB, `RoadCandidateWindows` 6,8 GB…).
- In `Unreal/Content` è rimasta la mappa temporanea `TemporaryWorldFoliageProbe_20261024.umap`.
- **Correzione:** produrre un inventario che indichi quali cartelle sono citate dai report di qualifica (`attest_on_foot_candidate`, baseline `4a05593a4282`). Spostare le altre in `C:\Giochi\Archivi` con un manifesto SHA-256. **Nessuna cancellazione**, come previsto da AGENTS.md.

### Gravità BASSA

- **B1.** Copertura dei test: i 12 file di test coprono solo i tool di novembre. Il resto della pipeline di ottobre non ha test, e la CI non può eseguire Unreal (limite noto e dichiarato).
- **B2.** 10 tool `run_*` invocano `subprocess` senza `timeout`: un UnrealEditor bloccato li fa attendere all'infinito. Tra questi `run_world_vegetation_import.py`, `run_pcg_runtime_census.py` e `package_road_draft.py`.
- **B3.** Il codice per adattare la mesh dei topi alla capsula è duplicato tra `SoffumbergoFootMouse.cpp:47-60` e `SoffumbergoCompanionMouse.cpp:30-43`. Le altezze non sono coerenti: mesh scalata a 18 cm, capsula da 22 cm, log `mouse_cm=22`.
- **B4.** `SoffumbergoCompanionMouse.cpp:66-71`: un unico flag `bReportedMissingLeader` serve sia per «troppo distante» sia per «leader perso», quindi il secondo avviso viene soppresso.
- **B5.** `LabVehicle.cpp:899,906`: `ray_expected=9` è fisso nel codice anziché derivato dal numero di campioni letti.
- **B6.** Avviso UBT: impostare `IncludeOrderVersion` in `SoffumbergoLab*.Target.cs`.

## 3. Piano di pulizia per fasi

| Fase | Contenuto | Rischio | Sforzo |
|---|---|---|---|
| **0. Messa in sicurezza** | ZIP con manifesto SHA-256 di `Archivi/…/Viaggio a Soffumbergo` e `Soffumbergo-Unreal-5-8`, solo i sorgenti (esclusi `.venv`, `build`, `experiments/*/Intermediate`). `git fetch --unshallow`. Nessuna cancellazione | Nullo | 30 min |
| **1. GitHub in ordine** | Rilanciare la CI della PR #20 e fare il merge se verde. Riallineare `main` locale. Spostare i 2 tool orfani su un ramo (con `pyshp` nei requisiti). Chiudere le PR #1, #3 e #10 con commento. Eliminare i rami fusi | Basso | 1 h |
| **2. Archivio Godot su GitHub** (opzionale) | Ramo `archive/godot-working-tree-2026-11-06` con sorgenti, test, tool e config non committati, **senza** asset MAH o binari. Correggere `README.md:9` | Basso (va prima rivisto cosa pubblicare) | 1–2 h |
| **3. Documentazione** | README e AGENTS come stato corrente, con la cronologia in `docs/CRONOLOGIA.md`. Aggiornare `SVILUPPO_UNREAL.md`. Marcare i dossier di ottobre con riferimenti a tool rimossi. Creare `tools/README.md` con un indice | Nullo per il codice | 2–3 h |
| **4. Igiene dei tool Python** | Modulo `soffu_common.py` (ROOT, UE_ROOT da variabile d'ambiente, digest). Default ZIP personale rimosso. Timeout sui `subprocess`. Funzioni condivise fuori da `prepare_reentry_checks.py`. Spostare in `tools/legacy/` i tool confermati come storici. Rimuovere `presets.json` e `profiles.json` in radice. Unificare i launcher | Medio-basso (servono la suite di test e i run di prova) | 4–6 h |
| **5. Robustezza C++** | Controlli sulle letture JSON (M6), messaggio `bootstrap`, controlli null, helper `IsGeographicMap()`, B3–B6. Ricompilare e rieseguire i 3 smoke test nativi più un giro breve | Medio | 3–4 h |
| **6. Rifattorizzazione di `LabVehicle`** | Prima riscrivere i test contratto (M5), poi dividere in GameMode, HUD e diagnostica. Ricompilare, rieseguire smoke test e giro completo nativo, confrontare con la baseline | Medio-alto (tocca il gameplay e i collaudi qualificati) | 1–2 giorni |
| **7. Spazio su disco** | Inventario di `build/` e `results/` rispetto ai report referenziati, poi spostamento in `Archivi` con manifesto (stimati circa 40–50 GB recuperabili). La baseline `4a05593a4282` e la candidata on-foot restano intatte | Medio (serve la tua conferma cartella per cartella) | 1–2 h |

Fuori da questo piano, perché sono attività di sviluppo e non di pulizia: benchmark 4K/60, rilievo dei muri di Mont Joanes, pathfinding di Bombi, decisione sui diritti (M9).

## 4. Stato di esecuzione (17 dicembre 2026)

| Fase | Esito |
|---|---|
| 0 | Fatta. ZIP con manifesto SHA-256 in `Archivi/…/Snapshot_audit_20261217/` (CRC verificati); clone completo (non più shallow); `git worktree repair` sull'archivio. |
| 1 | Fatta. PR #20 fusa (CI verde); PR #1, #3 e #10 chiuse con commento, rami conservati; 11 rami remoti già fusi eliminati; i 2 tool orfani sono sul ramo `wip/village-massing-20261111`. |
| 2 | Fatta. Rami `archive/godot-working-tree-2026-11-06` e `archive/unreal-5-8-experiment-working-tree-2026-10-22`, solo testo, senza asset MAH né binari. |
| 3 | Fatta. README come stato corrente, `docs/CRONOLOGIA.md`, AGENTS aggiornato, dossier di ottobre marcati come storici, `tools/README.md` con test di indice. |
| 4 | Fatta in parte. `soffu_common.py` in 20 tool, percorso personale rimosso, `profiles.json` versionato in `parameters/`, `presets.json` rimosso, launcher unificati. **Non fatti:** timeout dei `subprocess` (B2: un timeout fisso ucciderebbe import UE lunghi e legittimi) e spostamento dei tool ∅ in `tools/legacy/` (rompeva import fra tool). |
| 5–6 | Fatte. Vedi [Sviluppo Unreal](docs/SVILUPPO_UNREAL.md#stato-corrente--17-dicembre-2026): build UE 5.8.4 senza avvisi, 3 smoke test a piedi e giro completo Editor superati. La candidata on-foot va riqualificata sui nuovi sorgenti. |
| 7 | Solo inventario (sotto); nessuno spostamento senza conferma cartella per cartella. |

Restano decisioni dell'autore: diritti e licenza (M9) e il percorso personale ancora presente nella cronologia git (non riscritta).

### Inventario di `build/` (fase 7, 17 dicembre 2026)

Nessuna cartella è stata spostata. **Tutte** sono citate da rapporti JSON locali in `results/` o da file tracciati: spostarle renderebbe irrisolvibili i percorsi registrati nei rapporti (che non vanno riscritti). Un eventuale spostamento richiede quindi, per ciascuna, la conferma dell'autore e una nota di ricollocazione accanto ai rapporti.

| Cartella | GB | Rif. file tracciati | Rif. JSON in `results/` | Note |
|---|---:|---:|---:|---|
| StructureGalleryQA | 12,94 | 1 | 89 | QA galleria strutture (ottobre) |
| ReentryCandidateQA | 7,28 | 1 | 9 | QA rientro (ottobre) |
| RoadCandidateWindows | 6,73 | 3 | 68 | candidata strada |
| GuardrailQA | 4,79 | 1 | 8 | |
| Qf4373a62b482 | 4,14 | 0 | 2 | candidata `f4373a62b482` (Mont Joanes): **tenere** |
| Qe37b807b9236_v2 | 4,14 | 0 | 5 | |
| Qe37b807b9236_pcg_census_v1 | 4,14 | 0 | 2 | |
| Qaeb26a81ec49 | 3,84 | 0 | 2 | |
| Qonfoot_20261111_v1 | 3,83 | 2 | 0 | copia tecnica candidata on-foot: **tenere** |
| Q8809be22e2ff, Q65c51252eeea, Q1d27124cb307 | 3,82 ciascuna | 0 | 2 ciascuna | QA del 23 ottobre |
| DrivingWindows | 0,89 | 16 | 90 | **pacchetto stabile `4a05593a4282`: non toccare** |
| OnFootCandidateWindows | 0,83 | 3 | 12 | candidata on-foot: **tenere** |
| ReentryQA, DrivingWindows_v1/v2_1a13bc28041e, CircuitWindows, Windows, SkyStabilityQA, Qe37b807b9236 | 0,35–0,88 | 1–64 | 0–9 | piccole; usate dai launcher (`Windows`, `CircuitWindows`) |

Candidati più capienti per un eventuale archivio (circa 50 GB): StructureGalleryQA, ReentryCandidateQA, GuardrailQA, i tre `Qe37b…`, `Qaeb2…` e i tre Q del 23 ottobre.
