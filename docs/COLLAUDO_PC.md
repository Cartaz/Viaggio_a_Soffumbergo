# Collaudo sul PC

**Direzione attiva aggiornata:** Bianca affusolata e Bernie compatto con rig a 35 ossa, guida e tenuta della coffa animate dalla fisica. Vedere [Animazioni](ANIMAZIONI.md) e [Personaggi](PERSONAGGI.md). Le descrizioni del precedente modello Emile e i relativi benchmark rimangono documentazione storica, non la specifica attuale dei protagonisti.

Primo collaudo eseguito il **19 ottobre 2026** nella copia `C:\Giochi\Sviluppo\Viaggio a Soffumbergo`, seguito dal [laboratorio dinamico ripetibile](LABORATORIO_DINAMICO.md). È una verifica del laboratorio sintetico, non dell’anello reale o del gioco completo. P1 resta aperta per i personaggi, i cinematismi e i limiti fisici documentati.

## Ambiente e avvio rapido

| Componente | Configurazione osservata |
| --- | --- |
| Sistema | Windows 11 Pro, 10.0.26200 |
| CPU | AMD Ryzen 7 5700X3D |
| GPU | AMD Radeon RX 6800; driver Windows 32.0.21045.5002, OpenGL 26.8.1.260806 |
| Motore | Godot 4.5.1 stable ufficiale, `f62fdbde1`, Jolt, fisica a 120 Hz |
| Modellazione | Blender 4.5.1 LTS, `b0a72b245dcf`; archivio verificato con SHA-256 ufficiale |
| Target confermato | Monitor 3840 × 2160 a 60 Hz, obiettivo 60 FPS |
| Strumenti | Installazioni portabili in `C:\Giochi\Sviluppo\Strumenti`, senza cambiare il PATH globale |

Fare doppio clic su `Avvia laboratorio.cmd` per avviare a schermo intero o `Apri editor.cmd` per aprire Godot. I due avvii cercano la cartella adiacente `Strumenti\Godot-4.5.1`; la variabile `GODOT_BIN` può indicare un eseguibile diverso. Frecce/WASD: guida; spazio: freno; R: ripristino e invalidazione; F11: finestra/schermo intero; Esc: uscita. I testi usano coordinate base 1920 × 1080 e si adattano alla finestra; il 3D viene renderizzato alla risoluzione della finestra.

## Risultati effettivi

- 28 test Python passati; parsing, formato e lint GDScript passati.
- Primo import nell’editor senza errori di script; 1.014 controlli Godot sui riferimenti e sull’aderenza passati.
- Equilibrio dopo 60 secondi simulati, con campionamento dei due secondi successivi: superato a 60, 120 e 240 Hz. Il runner controlla ora anche i massimi di velocità e velocità angolare della finestra, oltre al sostegno medio e all’orientamento.
- Prova di guida nel vero motore Jolt: assestamento, accelerazione, frenata, sterzata a destra e ripristino con invalidazione; passata alle tre frequenze.
- Blender ha generato `art/source/generated/fit_blockout.blend`, `fit_blockout.glb` e `valle_guides.blend` (91 guide planimetriche). Non è ancora approvata l’anatomia; non ci sono modelli finali, rig o quote del terreno.
- Nuovo banco dinamico: 39 esecuzioni e 33 confronti superati; sette esercizi automatici più guida libera, condivisi fra interfaccia e test. Selezione, passaggio al manuale e riavvio sono verificati anche nella finestra nativa. Dettagli in `docs/LABORATORIO_DINAMICO.md` e `reports/dynamics_validation.json`.
- Ultima misura GPU, con cerchio in movimento e pannello degli esercizi: **3840 × 2160 nativi, scala 3D 1.0, circa 60 FPS**, VSync attivo, 600 fotogrammi dopo 120 di riscaldamento. Frame time p95 **16,817 ms**, p99 **16,883 ms**, massimo **16,961 ms**. Il cambio finestra/schermo intero tramite F11 è verificato dal runner. Questo campione di circa dieci secondi non convalida le prestazioni di borgo, percorso, modelli finali o build esportate.

| Passo fisico | Massima velocità a riposo (m/s) | Velocità dopo accelerazione (m/s) | Deriva laterale sul rettilineo (m) |
| --- | ---: | ---: | ---: |
| 60 Hz | 0,00003775 | 4,69163 | 0,00895 |
| 120 Hz | 0,00004163 | 4,70073 | 0,00721 |
| 240 Hz | 0,00002800 | 4,70524 | 0,00632 |

Le prove fisiche usano un orologio simulato fisso a 240 fotogrammi/s, senza rendering: non sono misure di FPS. Sono conservati i comandi, gli esiti e i valori in `reports/pc_validation.json`; i log sono in `captures/pc_validation/`. La prova grafica usa il tempo reale e produce `reports/render_smoke.json`, `captures/render-smoke.log` e `captures/lab_4k.png`. Il rapporto indica commit di partenza e presenza di modifiche locali; non attribuisce le modifiche a un commit già pubblicato.

### Correzione emersa nel motore

Prima della correzione, il banco a 60 Hz falliva con velocità residua di circa 0,0677 m/s, pur sostenendo correttamente il peso. La rigidezza laterale esplicita del pneumatico alimentava un’oscillazione d’imbardata a bassa velocità. Ora lo smorzamento laterale locale usa un passo implicito e la massa efficace del punto di contatto, comprensiva della mobilità angolare. Le soglie di accettazione non sono state allargate; non è stato introdotto un blocco artificiale dell’auto ferma. La discretizzazione resta un’approssimazione da confrontare negli scenari limite.

I file di telemetria includono identificativo del processo e tempo ad alta risoluzione per evitare sovrascritture fra test simultanei. Le cartelle di report, sorgenti artistici e ambiente Python sono escluse dall’import del motore; in particolare l’inventario CSV non viene più scambiato per un elenco di traduzioni.

### Ripetere i collaudi

Da PowerShell nella radice, con l’ambiente di sviluppo già preparato:

```powershell
.\.venv\Scripts\python.exe tools/check_project.py
.\.venv\Scripts\python.exe tools/validate_pc.py --godot '..\Strumenti\Godot-4.5.1\Godot_v4.5.1-stable_win64_console.exe'
& '..\Strumenti\Godot-4.5.1\Godot_v4.5.1-stable_win64_console.exe' --path . --fullscreen --script res://godot/tests/render_bench.gd --log-file captures/render-smoke.log
```

Per riprodurre l’ultima misura del cerchio aggiungere `-- --exercise=2` al comando grafico. Il banco dinamico completo si esegue con `tools/validate_dynamics.py --godot <eseguibile>` usando lo stesso Python; comandi completi e condizioni in [Laboratorio dinamico](LABORATORIO_DINAMICO.md).

Il benchmark grafico richiede un display attivo a 4K; termina con errore se l’immagine effettiva non è 3840 × 2160 o F11 non cambia modalità. La risoluzione viene letta dai pixel dell’immagine GPU, non dalla dimensione logica della texture, che con lo stretch può differire. Per ricreare l’ambiente Python usare Python 3.12 e `python -m venv .venv`, poi `.venv\Scripts\python.exe -m pip install -r requirements-dev.txt`. I controlli originali senza motore restano separati.

## Prove ancora da completare

Inclinazione lenta, confronto con/senza carico, struttura elastica, slittamento con ruote dotate di inerzia, proprietà della massa durante le transizioni, rig e confronto con gli allegati. Salita, frenate, cerchio, ribaltamento e recupero sono ora verificati per i soli scenari del laboratorio rigido. Servono ancora replay dinamici più completi, confronto con gli assi principali d’inerzia, visita integrata, venti cicli reali e collaudi delle build esportate su Windows e Linux. Il sopralluogo e la geometria reale del circuito rimangono parziali.

Le istruzioni operative seguenti restano disponibili per estendere il collaudo.

## Importazione

Registrare sistema operativo, GPU/driver e versioni installate. Base API: Godot 4.5.1/Jolt integrato; generatori preparati per Blender 4.5 LTS. Se sul PC sono presenti versioni successive, controllare la compatibilità prima di cambiare installazione o sorgenti.

Aprire `project.godot` nella radice, attendere il primo import e controllare gli errori. Verificare classi globali, motore Jolt e 120 tick fisici. Il parser esterno non intercetta tutti gli errori di tipo/API.

## Prove motore predisposte

Usare il percorso reale dell’eseguibile; su Windows preferire l’eseguibile con console. Dalla repository:

```bash
godot --headless --editor --path . --quit
godot --headless --path . --script res://godot/tests/reference_checks.gd
godot --headless --path . --script res://godot/tests/static_bench.gd -- --hz=60
godot --headless --path . --script res://godot/tests/static_bench.gd -- --hz=120
godot --headless --path . --script res://godot/tests/static_bench.gd -- --hz=240
```

Il primo runner confronta calcoli Godot/report Python e budget di aderenza. Il secondo lascia assestare il corpo otto secondi per impostazione predefinita e campiona due secondi: richiede sostegno medio entro il 2% del peso, velocità inferiore a 0,02 m/s, velocità angolare inferiore a 0,02 rad/s e orientamento quasi verticale. Il runner `validate_pc.py` esegue invece 60 secondi di assestamento; risultati ottenuti nella sezione iniziale e nel rapporto JSON.

Conservare output, commit, impostazioni e CSV. Una prova statica non convalida la dinamica in curva.

## Prova visiva

Avviare il progetto. Frecce/WASD per guida, spazio per freno, R per ripristino con invalidazione. La camera comprende il carico alto. I CSV vengono scritti in `user://telemetry`.

| Prova | Controllo |
| --- | --- |
| Fermo per 60 s | Niente deriva/vibrazione, carichi e assestamento ragionevoli |
| Accelerazione e frenata | Niente spinte laterali spurie o inversione da fermo |
| Cerchio a velocità crescente | Evoluzione continua di carichi, deriva e alleggerimento ruote |
| Destra–sinistra | Oscillazione smorzata senza crescita numerica |
| Rampa e urti | Collisioni di telaio, albero e coffa |
| Due ruote | Possibile recupero generato dalle forze, nessun trigger |
| 30/60/144 FPS, 60/120/240 tick | Confronto controllato delle stesse prove |

Non confrontare prove con input diversi come replay equivalenti. Replay degli input e confronto dinamico automatizzato sono ancora da aggiungere.

## Blender

Questi comandi usano un nuovo processo con scena iniziale e creano raccolte dedicate. Gli output esistenti richiedono `--overwrite` esplicito.

```bash
blender --background --factory-startup --python tools/blender/build_blockout.py -- --output art/source/generated
blender --background --factory-startup --python tools/blender/build_site_guides.py -- --output art/source/generated/valle_guides.blend
```

Aprire i risultati: verificare scala, foro reale nel tetto, sagoma naturale e meccanismi. Il GLB è una prova d’ingombri, non un asset finale. Le guide di Valle sono piatte e non devono essere trattate come terreno.

Confrontare i topolini con gli allegati originali. Correggere l’anatomia e scegliere una scala uniforme; adattare seduta, volante e prolunghe. Provare sterzo, corsa pedali, portiera, appoggi e scaletta prima di approvare il rig. Mai allungare un osso per risolvere una distanza.

## Collegamento della visita

Portare le regole Python nel gestore Godot con test equivalenti. Collegare checkpoint misurati, zona di parcheggio, freno di stazionamento e presenza degli occupanti. Il freno del laboratorio è solo frenata, non l’intero interblocco della sosta.

Implementare portiera/pedana e scaletta con animazioni e conferme di contatto. La proprietà della massa deve corrispondere ai corpi fisici: mantenere posa e quantità di moto al cambio di rappresentazione e continuare a trasmettere le reazioni all’auto. Attivare poi locomozione, seguito e rientro.

Ripetere venti cicli **nella scena reale**: quelli Python verificano solo le regole. Esportare Linux e Windows e misurare FPS dopo un campione grafico rappresentativo. Il target concordato è ora **4K/60 FPS**: la misura del piazzale sopra riportata non convalida il gioco completo.

## Yaris 0.1 nella copia locale

Aggiornamento del 19 ottobre 2026: **Avvia laboratorio.cmd** avvia questa copia con la Yaris rossa 0.1, esterni e interni, ruote collegate a sterzo/sospensioni e foro nel tetto per l'albero. Conservati Bianca/Bernie animati, gli otto esercizi, F11/Esc, configurazione grafica e fisica locali. Non sono stati sostituiti i lavori locali con la versione semplificata del laboratorio su GitHub.

**C** alterna auto, albero/coffa e abitacolo; **V** conserva le viste auto/Bernie/Bianca; **O/H** comandano porte e portellone (apertura sotto 0,2 m/s). WASD/frecce, Spazio, R e 1–8 mantengono le funzioni precedenti. Forme e materiali restano una prima base da scolpire; seduta rialzata, volante adattato e pedali dei personaggi sono provvisori e richiedono il fitting definitivo nell'abitacolo. Il modello di serie e la fisica locale non vengono ritarati per questa integrazione.

Asset e riferimenti importati dal commit GitHub `7d47d253d334f8ad13738c73a6104ef343ad5b22`; i file condivisi del laboratorio sono integrati selettivamente per conservare le modifiche locali. Le prove della copia GitHub in `reports/yaris_2022/VERIFICA.md` sono distinte dalle nuove prove locali in `reports/yaris_2022/LOCAL_COPY.md`.
