# Laboratorio sperimentale Unreal 5.8.4 / Godot 4.5.1

Questo ramo isola il confronto dal gioco corrente. La richiesta aggiornata del 21 ottobre
seleziona **l'ultima Yaris Hybrid MAH rossa locale, coffa pirata, Bernie e Bianca**.
La Trend procedurale MY22 non è la base visiva di queste prove.

La relazione con gli esiti e i limiti è `../../reports/UNREAL_VS_GODOT_2026.md`.
Il target aggiornato dall'utente è **3840×2160 a 60 FPS**. La direzione artistica
del gioco resta il realismo fiabesco: la scenografia semplice di questo banco non
è una prova approvata della qualità finale.
La piattaforma richiesta è **solo Windows**; Linux è escluso dall'aggiornamento
dell'utente del 22 ottobre 2026.
I soli sorgenti e l'importazione non certificano un laboratorio collaudato:
usare esclusivamente i risultati effettivi elencati nella relazione.

## Struttura e riservatezza

- `Unreal/`: progetto C++, quattro ruote Chaos, tre camere, piazzale generato all'avvio.
- `profiles.json`: profili aperti nel tempo T1–T5; T6 ripete le due configurazioni; T7 cambia il passo.
- `parameters/`: configurazioni sperimentali e proprietà della massa ricavate dai sorgenti locali.
- `godot_bench.gd`: osservatore esterno; carica il vero `vehicle_lab.gd`, senza sostituirne le forze.
- `results/`: campioni CSV, metadati JSON, comandi ed esiti; tentativi non validi separati.
- `private/`, `local_snapshot/`, `Unreal/Content/Imported/`: esclusi da Git.

La geometria MAH e i riferimenti privati non hanno qui un'autorizzazione alla
redistribuzione pubblica. FBX, Blender convertiti, personaggi, raster e immagini
dei relativi asset rimangono sul PC. Nessun eseguibile, cache o SDK viene versionato.
Una clonazione pubblica richiede quindi gli asset privati già in possesso dell'utente.

## Riproduzione sullo stesso PC

Python, Godot e Blender sono eseguibili reali; sostituire i percorsi dove necessario.
Dalla cartella dell'esperimento, in una nuova copia:

```powershell
python prepare_snapshot.py --source 'C:\Giochi\Sviluppo\Viaggio a Soffumbergo'
godot --headless --path local_snapshot --editor --import --quit
python run_bench.py --godot <Godot_console.exe>
python run_bench.py --godot <Godot_console.exe> --render
python analyze.py
python validate_results.py
```

Il runner grafico esegue finestre reali 1920×1080, VSync disattivato e limiti
30/60/144 FPS, in sequenza. Non usa `--fixed-fps`. I test senza grafica usano
invece un orologio simulato `--fixed-fps 240`: quei tempi non sono FPS o benchmark CPU.
`--resume` è ammesso solo con la stessa impronta dei sorgenti/configurazioni.

Per il rig, non usare il GLB come Skeletal Mesh Chaos senza conversione:

```text
blender --background --factory-startup --python rig_vehicle.py -- --source <YarisHybridGame.glb> --mast <pirate_mast_coffa.glb> --output private/rig
blender --background --factory-startup --python verify_rig.py -- private/rig
blender --background --factory-startup --python export_occupants.py -- <cartella_personaggi> private/characters
```

Il rig ha cinque ossa e pesi rigidi: radice e FL/FR/RL/RR. I due occupanti mantengono
i propri scheletri separati. La scena Blender usa centimetri (`scale_length=0.01`),
geometria e ossa scalate coerentemente, radice da verificare a scala 1 nel motore.
Un'esportazione a metri ha prodotto una radice ×100 e una prova fisica non valida:
quel tentativo è conservato; il roundtrip Blender da solo non l'aveva rilevato.

Per Unreal:

```powershell
.\build_unreal.ps1
& <UnrealEditor-Cmd.exe> Unreal/SoffumbergoLab.uproject -unattended -nullrhi -ExecutePythonScript=<percorso_assoluto/bootstrap_unreal.py>
& <UnrealEditor-Cmd.exe> Unreal/SoffumbergoLab.uproject -unattended -nullrhi -ExecutePythonScript=<percorso_assoluto/import_more.py>
python run_unreal.py --tests T1 --loads full
python run_unreal.py
& <UnrealEditor-Cmd.exe> Unreal/SoffumbergoLab.uproject -unattended -nullrhi '-ExecCmds=Interchange.FeatureFlags.Import.FBX 0' -ExecutePythonScript=<percorso_assoluto/reimport_car.py>
& <UnrealEditor-Cmd.exe> Unreal/SoffumbergoLab.uproject -unattended -nullrhi '-ExecCmds=Interchange.FeatureFlags.Import.FBX 0' -ExecutePythonScript=<percorso_assoluto/import_scenery.py>
& <UnrealEditor-Cmd.exe> Unreal/SoffumbergoLab.uproject -unattended -nullrhi -ExecutePythonScript=<percorso_assoluto/terrain_lod.py>
```

Nel gioco W/freccia su accelera, spazio frena, A/D sterzano, C cambia camera.
Lanciare il progetto con `/Game/Maps/Lab -game` per il gioco autonomo dall'editor.
Sul PC già preparato, `./launch_windows.ps1` apre il laboratorio interattivo a
3840×2160 con profilo A; `-Preset B` seleziona il candidato avanzato. Richiede
l'installazione Unreal esistente e gli asset privati: non è un pacchetto standalone.
I CSV Unreal sono prima salvati in `Unreal/Saved/Telemetry`, poi copiati dal runner.
I casi automatici usano `-UseFixedTimeStep -FPS=60/120/240`, fisica sincrona senza
substepping: i metadati conservano il `world_dt_s` effettivo.

## Differenze da tenere esplicite

La molla Chaos di questa build moltiplica l'API `SpringRate` per 100 prima di
usare spostamenti in centimetri. Si usa 320 per ottenere la costante interna SI
di 32.000 N/m; il codice motore è stato controllato, senza fidarsi della sola etichetta.
`CorneringStiffness` è moltiplicata per 10.000: 420 corrisponde al fattore interno
di 4.200.000 kg·cm/s² per radiante. Questo non rende uguali i modelli pneumatici.

Entrambi gli aggregati ricevono la stessa massa, COM e diagonale del tensore.
Il tensore completo resta nei parametri: i termini fuori diagonale non sono applicati
in nessuno dei due motori, in coerenza con il laboratorio Godot reale.
La collisione mast/coffa Unreal usa prismi convessi a 32 lati anziché cilindri Jolt.

Chaos usa la sospensione nativa a vincoli `p.Vehicle.DisableConstraintSuspension=0`.
Il tentativo a sole forze mostrava autoaccelerazione da fermo e rimane negli
esiti falliti. Il travel, il bump progressivo e gli arresti di corsa non sono
equivalenti al solver Godot. Il CSV Unreal espone `spring_proxy_N`: non è la
reazione verticale dei vincoli, che qui non viene misurata.
Sterzo parallelo, curva di riduzione dello sterzo disabilitata, rollbar/downforce/ABS/TC
disabilitati, trazione anteriore con coppie esterne dalla stessa busta 6500 N / 60 kW.
Non viene simulata la trasmissione Toyota proprietaria.

Il cerchio usa sterzo aperto previsto per R20: non è un controllo del raggio effettivo.
La perdita di sostegno Godot indica due campioni consecutivi a carico nullo,
non una misura geometrica certificata del sollevamento del pneumatico.
Le nove prove brevi con fisica e limiti 30/60/144 FPS sono diagnostiche T4 a 1080p.
La misura del renderer a 4K è distinta: auto congelata, stessa geometria sintetica,
camera fissa, 60 s di riscaldamento e tre finestre consecutive da 120 s per profilo.
Non contiene visita, pelo/tessuti o borgo finale e non chiude P3.

## Microbenchmark grafico 4K

Installare `psutil` e le librerie dei grafici in `private/plotdeps` (cartella ignorata).
Copiare `scenery/CartoonScenery.glb` in `local_snapshot/benchmark_scenery.glb` e
completare l'importazione Godot prima delle misure. `run_graphics.py` ripete la
copia per mantenere il manifesto corrente. Dopo aver chiuso altri motori/video:

```powershell
python run_graphics.py
python analyze_graphics.py
```

Il default è 3840×2160, scala 3D 100%, VSync/risoluzione dinamica disattivati,
nessuna generazione di fotogrammi. I metadati e i PNG controllano la risoluzione
effettiva. A usa Godot GL Compatibility / UE raster, B Godot Forward+ con
SSAO/SSIL/SSR / UE con Lumen software richiesto. Illuminazione e materiali non
sono approvati come equivalenti. Esecuzioni Windows in modalità gioco dei motori,
senza rivendicare build esportate. Le allocazioni texture del motore non sono
misure della VRAM residente complessiva.

Per la geografia, `terrain_crop.py` converte la tessera originale in una mesh
privata; `import_more.py`, `terrain_lod.py`, `repair_terrain_collision.py` e
`-LabTerrainCheck` documentano importazione, LOD e query nel motore. Consultare
`results/unreal_terrain_check.json`: un import visibile non implica collisioni
funzionanti o strada ricostruita. I log completi dei servizi Unreal non sono
pubblicati; i dati JSON e gli estratti operativi restano verificabili.
