# Viaggio a Soffumbergo — Unreal 5.8.4 contro Godot 4.5.1

Prove sul PC dell'utente, 21–22 ottobre 2026. Ramo `experiment/unreal-5-8`.

**Raccomandazione: PROSEGUIRE I TEST.** Il prototipo Chaos è compilato ed esegue
le cinque manovre con due carichi e tre passi fisici. Le due simulazioni, però,
producono traiettorie e frenate sensibilmente diverse; manca la misura della
reazione verticale dei vincoli Chaos. Queste prove non dimostrano un vantaggio
sufficiente a giustificare la migrazione del gioco.

Il target aggiornato dall'utente è **3840×2160 a 60 FPS sulla RX 6800**. Supera
il precedente obiettivo 1080p nei documenti di progetto. Lo scenario sintetico
serve a diagnosticare i costi del renderer: non certifica il realismo fiabesco,
il borgo, il pelo, i tessuti o la sequenza completa di guida e visita di P3.
**Piattaforma richiesta: solo Windows**, secondo l'aggiornamento dell'utente
del 22 ottobre; la build Linux è esclusa dal perimetro corrente.

## Base effettivamente usata e tutela del lavoro corrente

La richiesta successiva dell'utente seleziona l'**ultima Yaris Hybrid MAH rossa
testata localmente, con albero/coffa pirata e i due occupanti**. Questo aggiornamento
prevale sul riferimento alla precedente Trend procedurale nell'allegato iniziale.
Non si certifica qui la conformità definitiva del modello MAH alle specifiche Toyota.

La copia originale `C:\Giochi\Sviluppo\Viaggio a Soffumbergo` è rimasta al commit
`0f87a46d022cee42d933fd0d98a9b49881a85022`, con le modifiche locali dell'utente
conservate. Dopo il fetch risultava arretrata di 37 commit rispetto a `origin/main`.
Il laboratorio separato è basato sul remoto verificato
`004b23744472476f935f63b3a4338c01dd0d1d38`, nella cartella
`C:\Giochi\Sviluppo\Soffumbergo-Unreal-5-8`. **Non è avvenuto un merge o reset
della copia Godot originale**: sincronizzato il riferimento remoto e il ramo
sperimentale, non sostituito il lavoro locale.

Per confrontare il gioco realmente testato sul PC, il banco carica una copia privata
dei suoi script e delle configurazioni aggiornate. Sono verificati 53 file tramite
SHA-256, senza differenze rispetto agli originali. Provenienza e controlli:
[provenance.json](../experiments/unreal_5_8/results/provenance.json),
[snapshot_hashes.json](../experiments/unreal_5_8/results/snapshot_hashes.json).
Il solver Godot non è stato modificato per favorire il confronto.

Gli asset privati, le geometrie MAH e dei personaggi, i raster, le conversioni FBX,
gli screenshot derivati e le cache restano sul PC, esclusi da Git. Il ramo pubblico
contiene sorgenti, parametri sperimentali, dati numerici, grafici e scenografia
sintetica originale. Una clonazione pubblica richiede gli asset privati già in
possesso dell'utente; non è un pacchetto redistribuibile del gioco.

## Ambiente e prototipo

| Voce | Valore verificato |
| --- | --- |
| CPU / GPU / memoria | Ryzen 7 5700X3D / Radeon RX 6800 / 34.275.729.408 byte di RAM fisica |
| Sistema di prova e piattaforma richiesta | Windows; Linux escluso dall'utente |
| Driver GPU rilevato da Windows | 32.0.21045.5002 |
| Godot | 4.5.1 stable official `f62fdbde1`, Jolt, solver personalizzato su RigidBody3D |
| Unreal | 5.8.4, changelist 58902052, Chaos Vehicles |
| Blender | 4.5.1 LTS `b0a72b245dcf` |
| Compilatore | Visual Studio Build Tools 2022 17.14.42, MSVC 14.44, SDK Windows 10.0.26100 |

Il progetto [SoffumbergoLab.uproject](../experiments/unreal_5_8/Unreal/SoffumbergoLab.uproject)
si apre nell'installazione UE 5.8.4 presente sul PC. La mappa `/Game/Maps/Lab` genera
piazzale, cerchio R20, corsia di ostacoli, rampa parametrica e una zona a basso attrito.
Comandi: W/freccia su accelera, spazio frena, A/D sterzano, C alterna camera esterna,
abitacolo e coffa. Le esecuzioni automatiche attraversano i medesimi controlli di forza.
La zona a basso attrito è presente in Unreal per il collaudo manuale; non è una prova
di aderenza spaziale equivalente già validata in entrambi i motori.

Sono implementati quattro pneumatici, trazione anteriore, frenata progressiva,
sospensioni, collisioni di carrozzeria/albero/coffa e massa aggregata. Il ribaltamento
deriva dalla dinamica: nessun trigger impone una velocità di caduta.

Il rig minimo ha cinque ossa e pesi rigidi, 88 oggetti mesh e 436.028 vertici. Il
roundtrip FBX misura interasse 2,5600007 m e carreggiata anteriore circa 1,518 m.
Il primo export in metri aveva una radice a scala 100 in Unreal e provocava una
prova non valida; l'export corretto usa centimetri e radice a scala 1. Il roundtrip
Blender da solo non aveva scoperto quel problema. I due occupanti conservano
scheletri separati, ma qui sono in posa di riferimento: locomozione, visita,
seguito e ritorno in coffa non sono stati convertiti.

## Metodo fisico e limiti di equivalenza

I [profili temporali T1–T5](../experiments/unreal_5_8/profiles.json) sono condivisi:
stessi istanti, interpolazione lineare di acceleratore, freno e sterzo, partenza
da fermo su piano con radice a 0,20 m. T6 ripete tutte le manovre con i due carichi;
T7 ripete a 60/120/240 Hz. Si raccolgono campioni di stato a circa 20 Hz.

| Configurazione | Massa | COM verticale nominale | Componenti |
| --- | ---: | ---: | --- |
| Completa (`full`) | 1605 kg | 1,47436137 m | Auto, guidatore, albero, coffa, passeggera, picnic |
| Bassa (`low`) | 1235 kg | 0,56101215 m | Auto e guidatore; rimossi massa e collider della struttura alta |

Il valore storico di circa 1,482 m non è stato copiato come verità attuale: il
calcolo aggiornato usa la configurazione locale, compresa la posizione corrente
del guidatore. Il [tensore completo e gli aggregati](../experiments/unreal_5_8/parameters/mass_properties.json)
sono conservati. Entrambi i banchi applicano la diagonale, senza termini incrociati;
per il completo, in assi Godot, è circa [7338,22; 1841,26; 6134,25] kg·m².
Questi sono parametri sperimentali, non misure definitive Toyota.

La telemetria comune usa metri, secondi e un riferimento destrorso **X avanti,
Y sinistra, Z alto**, quaternioni wxyz ed Euler ZYX. I vettori polari Godot vengono
mappati come (-z,-x,y); quelli Unreal come (x,-y,z)/100. Per le velocità angolari
Unreal la riflessione richiede anche il segno assiale: (-wx,wy,-wz).

Godot usa le forze personalizzate originali su Jolt; Chaos ha modello pneumatico
e sospensioni propri. Sono comuni busta motrice 6500 N/60 kW, freno totale nominale
16000 N, raggio 0,31045 m, sterzo massimo 0,52 rad, massa, COM e inerzia diagonale.
Non si simula la trasmissione proprietaria Toyota. ABS, controllo trazione,
downforce e barra antirollio sono disattivati nel candidato.

Controllato il sorgente del motore: Chaos converte `SpringRate` API ×100 e
`CorneringStiffness` ×10000; i valori inseriti 320 e 420 corrispondono alle
costanti interne nominali 32000 N/m e 42000 N/rad. Questo non rende equivalenti
la saturazione delle gomme, lo smorzamento, il bump e gli arresti di corsa.
La versione finale usa la **sospensione nativa a vincoli**
`p.Vehicle.DisableConstraintSuspension=0`. Il tentativo a sole forze produceva
autoaccelerazione da fermo ed è archiviato come fallito, non incluso nei confronti.

Il CSV Godot misura il sostegno normale positivo applicato. `FWheelStatus.SpringForce`
di Chaos, convertito in N, è conservato come **spring_proxy_N**, non chiamato
reazione verticale: a riposo la sua somma è circa il 48% del peso. Manca la misura
delle reazioni dei vincoli; non è corretto dedurre da questo contatore che manchi
metà del sostegno reale. Analogamente, contatto del raggio Chaos e carico positivo
Godot sono osservabili diversi, non una misura identica del distacco geometrico.

I test senza grafica usano orologio simulato: Godot `--fixed-fps 240` con tick
fisici separati, Unreal `-UseFixedTimeStep -FPS=60/120/240`, fisica sincrona senza
substepping. Il `world_dt_s` registrato da Unreal verifica il passo richiesto.
Il tempo di processo di queste esecuzioni **non è un benchmark FPS o CPU**.

## Risultati fisici effettivi

Eseguite 30 prove Godot e 30 prove Chaos: 5 manovre × 2 carichi × 3 frequenze.
Completare l'esecuzione significa avere uscita regolare e dati, non superare
automaticamente i criteri fisici. Ulteriori 9 prove Godot in finestra reale
controllano l'influenza di 30/60/144 FPS. I tentativi falliti rimangono separati
in [results/attempts](../experiments/unreal_5_8/results/attempts).

Tabella a **120 Hz**, configurazione completa, salvo indicazione diversa:

| Grandezza misurata | Godot/Jolt corrente | Chaos 5.8.4 | Interpretazione |
| --- | ---: | ---: | --- |
| T1 velocità residua massima fra 60 e 62 s | 0,00006354 m/s | 0,00000000954 m/s | Criterio di moto statico superato in entrambi |
| T1 somma sostegni normali | 15745,05 N | Non disponibile | Proxy molle Chaos 7622,90 N, non confrontabile come reazione |
| T2 velocità all'inizio freno | 22,9365 m/s | 17,6924 m/s | Stessi input, accelerazioni differenti |
| T2 percorso fino all'arresto | 52,335 m | 36,250 m | Godot si ribalta; velocità iniziali diverse |
| T2 arresto mantenendo assetto | No | Sì | Non certifica la frenata alla stessa velocità |
| T3 primo evento di perdita sostegno/contatto | 8,4122 m/s | 6,9847 m/s | Definizioni diverse, non soglie fisiche equivalenti |
| T3 raggio cinematico mediano prima dell'evento | 20,728 m | 86,022 m | R20 è solo riferimento; sterzo aperto non tiene lo stesso raggio |
| T3 ribaltamento osservato | Sì | Sì | Nessuna soglia imposta |
| T4 rollio assoluto massimo | 95,795° | 93,717° | Entrambi si ribaltano a 120 Hz |
| T4 rollio massimo con carico basso | 5,645° | 1,332° | Il carico alto peggiora la stabilità in entrambi |
| T5 ribaltamento, completo / basso | Sì / No | Sì / Sì | Recupero sulle irregolarità non equivalente |

La frenata Chaos più corta non prova freni migliori: parte circa il 23% più piano.
L'arresto è definito come velocità ≤0,1 m/s mantenuta per almeno un secondo; la
distanza è il percorso planimetrico dall'inizio del comando freno, anche se l'auto
si ribalta. Lo stato `upright_stop` evita di chiamare normale una frenata sulla fiancata.

Il cerchio Chaos di circa 86 m prima della perdita di contatto indica una risposta
di sterzo molto diversa. Non è stato modificato uno dei modelli per far coincidere
artificialmente il risultato. Una soglia di ribaltamento comparabile richiede
prima lo stesso raggio e velocità, oltre a osservabili di contatto comuni.

### Passo fisico e risultato storico

| Completo, 60 / 120 / 240 Hz | Godot | Chaos |
| --- | --- | --- |
| T1 velocità residua massima, m/s | 0,00003503 / 0,00006354 / 0,00009232 | 1,907e-8 / 9,537e-9 / 4,768e-9 |
| T2 distanza di arresto, m | 49,344 / 52,335 / 52,684 | 34,729 / 36,250 / 36,986 |
| T2 assetto conservato | Sì / No / No | Sì / Sì / Sì |
| T3 primo evento, m/s | 8,4028 / 8,4122 / 8,3895 | 6,9540 / 6,9847 / 7,5179 |
| T4 ribaltamento | Sì / Sì / Sì | Sì / Sì / No |

Chaos cambia esito T4 a 240 Hz: il rollio massimo scende a circa 12,998°.
In T3 lo scarto del primo evento Chaos fra 120 e 240 Hz è circa 7,6%, superiore
al riferimento indicativo del 5%. Anche Godot cambia esito T2 fra 60 e 120 Hz.
Non è dimostrata la robustezza numerica completa di nessuno dei due candidati.

Il precedente [VERIFICA.md](yaris_2022/VERIFICA.md) conserva il fallimento Godot a
60 Hz con velocità residua **0,06772 m/s**. Non è stato cancellato o corretto
retroattivamente. Il laboratorio locale aggiornato include già modifiche successive
alle gomme; la nuova verifica statica passa. Questo esperimento non attribuisce
la differenza a una modifica introdotta qui nel solver originale.

Nella matrice T4 Godot, a 120 Hz il rollio massimo è 95,7999° con ciascun limite
30/60/144 FPS; anche a 60 e 240 Hz l'esito si conserva cambiando il rendering.
Gli FPS medi osservati sono circa 29,73–29,96 / 59,80–59,81 / 143,35–143,38.
Questo verifica l'indipendenza per questa manovra e configurazione del banco.
La matrice è a 1080p, non misura il margine grafico al nuovo target 4K. Non è stata
eseguita una corrispondente matrice Chaos con rendering e fisica indipendenti:
la modalità sincrona a passo fisso non dimostra quel requisito da sola.

Dati completi: [comparison.csv](../experiments/unreal_5_8/results/comparison.csv),
[summary.json](../experiments/unreal_5_8/results/summary.json),
[Godot grezzo](../experiments/unreal_5_8/results/godot),
[Unreal grezzo](../experiments/unreal_5_8/results/unreal),
[log operativi](../experiments/unreal_5_8/results/logs).

![T2: velocità e rollio](../experiments/unreal_5_8/results/plots/T2.png)
![T3: velocità e rollio](../experiments/unreal_5_8/results/plots/T3.png)
![T4: velocità e rollio](../experiments/unreal_5_8/results/plots/T4.png)

## Rendering e target 4K/60

Misure lunghe in preparazione: questa sezione sarà completata solo con i dati
effettivamente acquisiti. Le immagini preliminari a 4K e i tentativi non validi
non sono un risultato finale di prestazioni.

## Importazione geografica limitata

Usata la tessera originale accessibile `Ell_DTM_06701210.asc`, impronta SHA-256
`087ac4f775ab56597b56afcbd714c2932f1cba3b22c4679adae6c398cbce5cce`, coerente con
la provenienza già documentata. Ritaglio reale 257×257 campioni a 0,5 m, estensione
128×128 m, 66.049 vertici e 131.072 triangoli. Origine E/N/H:
(375690,25; 5112864,75; 689,739990) m, EPSG:6708 planimetrico e quote ellissoidiche
conservate, senza trasformazione verticale. Quote 686,700012–711,460022 m;
pendenza raster mediana 9,6635°, massima 70,0953°.

L'OBJ in centimetri è stato realmente importato come Static Mesh. L'importatore
riflette Y: il riferimento finale Unreal è **X est, Y sud, Z alto**. Bounds importati
circa 128 m per lato e dislivello 24,7600 m. Generati e salvati tre LOD render
(frazioni richieste 1 / 0,5 / 0,25); la generazione non certifica l'assenza di
artefatti nei passaggi LOD. **La verifica delle collisioni non è superata: 0/9
raggi**, anche dopo configurazione a triangoli, collisione a due facce,
ricostruzione del dato fisico e query nel frame successivo. Il motore conferma
un collider triangolare preparato e il canale Visibility bloccante, ma neppure
le query dirette sul componente trovano i campioni. Non è misurabile un errore
di quota valido senza intersezioni: lo zero numerico nel campo di errore non
significa corrispondenza perfetta. Il terreno non viene dichiarato percorribile.

Non è stato importato un Landscape completo: i 257 campioni R16 richiedono una
scelta esplicita di suddivisione o ricampionamento supportato. La scenografia
sintetica dimostra generazione automatica tramite script, non un workflow PCG
collaudato. Il circuito OSM candidato di circa 18,87 km rimane planimetria;
non è stato drappeggiato e validato come strada percorribile. Il DTM rappresenta
suolo, non una ricostruzione certificata della carreggiata, dei ponti o dei muri.

Evidenze: [terrain_report.json](../experiments/unreal_5_8/results/terrain_report.json),
[import effettivo](../experiments/unreal_5_8/results/unreal_additional_import.json),
[LOD](../experiments/unreal_5_8/results/terrain_lods.json),
[raggi nel motore](../experiments/unreal_5_8/results/unreal_terrain_check.json).

## Costo di migrazione e lavoro dell'agente

Le stime seguenti esprimono complessità relativa e lavoro residuo; **non sono
giornate misurate o preventivi**. I tempi automatici non rappresentano il costo
umano totale di diagnosi, validazione e direzione artistica.

| Componente | Conversione osservata | Lavoro residuo / costo relativo |
| --- | --- | --- |
| 1. Veicolo e fisica | Rig, collider, Chaos e 30 esecuzioni reali | Alto: calibrare gomme/sospensioni, reazioni normali e robustezza al passo |
| 2. Blender e materiali | Export/reimport con errore di scala corretto | Medio–alto: PBR, vetri, texture e reimportazione artistica da approvare |
| 3. Scene, camere e HUD | Laboratorio e tre camere C++; nessun HUD di gioco portato | Medio: ricreare scene e interfacce, provare leggibilità con coffa |
| 4. Gita e salvataggi | Nessuna conversione funzionale | Alto: trasporre e collegare stati, visita, ritorno e persistenza |
| 5. Animazione quadrupede | Importati gli scheletri separati | Alto: animazioni, retarget, appoggi, transizioni e anatomia non collaudati |
| 6. Comportamento compagna | Sola posa sulla coffa | Alto: follower, navigazione e rientro ancora da implementare |
| 7. Dati geografici | Ritaglio reale importato, tre LOD | Medio–alto: collisioni, datum operativo, Landscape e strada completa |
| 8. Territorio e borgo | Scenografia sintetica automatizzata | Alto: PCG non provato, fedeltà di Valle e dettagli ancora da produrre |
| 9. Esportazione Windows | Gioco eseguito tramite Windows Editor in modalità game | Packaging Windows da collaudare; Linux escluso dal perimetro |
| 10. Test e manutenzione | Harness C++/Python, CSV/JSON e analisi automatiche | Medio–alto: mantenere due integrazioni e collaudare pipeline di packaging |

L'agente è riuscito a installare strumenti, produrre il rig, compilare il C++,
lanciare veri processi motore, diagnosticare errori e ripetere prove. Il login
Epic è stato effettuato dall'utente; le credenziali non sono state richieste.
La prima compilazione riuscita richiedeva circa 60,61 s; le ricompilazioni
incrementali osservate sono circa 10–15 s. L'export corretto del rig impiegava
2,92 s di processo Blender, escluso sviluppo e import UE. La diagnosi della
scala ×100, del pacchetto .NET SDK mancante, delle API e dei contatori Chaos
è costo reale di migrazione, non eliminato dall'automazione.

I 66 test preparatori del repository passano. Verificano logica Python e integrità;
le prove nel motore sono quelle numeriche conservate separatamente. Non è stato
prodotto un pacchetto Windows esportato né collaudato l'intero anello. Linux
non è un requisito di consegna dopo l'aggiornamento dell'utente.

## Problemi aperti e criterio per la decisione

1. Misurare le reazioni verticali Chaos e rendere comparabili sostegno e distacco.
2. Confrontare frenata alla stessa velocità e curva allo stesso raggio; spiegare
   la risposta di sterzo e le divergenze al timestep senza tarature opportunistiche.
3. Verificare compenetrazioni con distanze fra le superfici dei collider e il
   terreno: contatti e compressioni registrati da soli non certificano assenza
   di compenetrazioni, soprattutto dopo i ribaltamenti T5.
4. Eseguire matrice rendering/fisica indipendenti anche in Chaos, con modalità
   esplicita e dati del clock realmente impiegato.
5. Completare collisioni/geografia, prova di strada, animazioni e visita.
6. Preparare una scena di realismo fiabesco approvabile e due build esportate;
   misurare **4K/60** con borgo, bosco, vista lunga e primi piani, mantenendo
   separati eventuali risultati con upscaling. Verificare la build Windows.

La presenza di strumenti avanzati in Unreal non risolve automaticamente questi
punti. Godot conserva l'integrazione esistente; Chaos offre un candidato
funzionante, ma richiede una nuova validazione della dinamica e del contenuto.
Le evidenze attuali giustificano ulteriori prove mirate prima di impegnare il
progetto in una migrazione.

Riferimenti tecnici primari: [Chaos Vehicles](https://dev.epicgames.com/documentation/en-us/unreal-engine/chaos-vehicles),
[requisiti del modello veicolo](https://dev.epicgames.com/documentation/en-us/unreal-engine/vehicle-art-setup-in-unreal-engine),
[LOD tramite script](https://dev.epicgames.com/documentation/en-us/unreal-engine/creating-levels-of-detail-in-blueprints-and-python-in-unreal-engine),
[Godot 4.5, dimensioni del viewport](https://docs.godotengine.org/en/4.5/classes/class_window.html).
Le semantiche delle API Chaos sono state inoltre controllate nei sorgenti della
build 5.8 installata; il codice proprietario del motore non viene redistribuito.

**PROSEGUIRE I TEST:** equivalenza fisica, qualità P3 e tenuta del gioco completo
al target 4K/60 non sono ancora dimostrate.
