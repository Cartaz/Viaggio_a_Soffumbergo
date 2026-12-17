# Modello auto attivo: Yaris Hybrid rossa

La Yaris Hybrid 2021 fornita dall’utente nella mod BUSSID MAH Channel sostituisce la GR, giudicata troppo diversa. **Avvia laboratorio.cmd** carica il nuovo modello rosso con interni e quattro portiere. **O** apre le quattro portiere da fermo. Gli otto esercizi, Bianca/Bernie e i controlli di guida restano nel laboratorio.

Documentazione della conversione: [Yaris Hybrid MAH](docs/YARIS_HYBRID_MAH.md). Il modello è adattato al telaio sperimentale esistente. Il portellone resta statico. La GR e il modello Trend procedurale sono conservati come versioni storiche.

**Albero e coffa aggiornati:** forme circolari, quercia, cerchiature, corde, scaletta e decorazioni da nave pirata. [Modello e verifiche](docs/COFFA_PIRATA.md).

---

# Viaggio a Soffumbergo

**Correzione animazioni/prestazioni:** Bernie ora sposta il peso sul sedile in curva; mantellina deformata sulla GPU. Laboratorio verificato sulla RX 6800 a 4K/60 FPS nelle tre viste. [Prove e limiti](docs/ANIMAZIONI.md).
**Aggiornamento locale del 19 ottobre 2026:** integrati i modelli e le animazioni della PR #1, mantenendo i lavori locali sul laboratorio. I risultati prestazionali riportati sotto riguardano le scene precedenti e non misurano i nuovi personaggi.

## Coffa e tornanti

Una gita 3D cartoonesca a Valle di Soffumbergo: una Toyota Yaris Hybrid Trend MY 2022 rossa, un albero maestro con coffa e Bianca affusolata e Bernie compatto, vestiti secondo gli studi Disney e animati dalle accelerazioni effettive dell’auto.

**Stato: laboratorio dinamico eseguito sul PC Windows il 19 ottobre 2026 con Godot 4.5.1/Jolt e Blender 4.5.1 LTS.** Passano 28 test Python, 1.014 controlli nel motore, i banchi di base e 39 prove dinamiche con 33 confronti. Sono selezionabili salita, frenate, cerchio, ribaltamento e recupero; P1 rimane aperta per personaggi e cinematismi. Il laboratorio usa ancora segnaposto: non è il gioco completo né una build esportata. Risultati e limiti in [Laboratorio dinamico](docs/LABORATORIO_DINAMICO.md) e [Collaudo sul PC](docs/COLLAUDO_PC.md).

## Avvio sul PC

La copia di lavoro è in `C:\Giochi\Sviluppo\Viaggio a Soffumbergo`. Fare doppio clic su **Avvia laboratorio.cmd** per avviare a schermo intero, oppure su **Apri editor.cmd** per modificare il progetto. Gli strumenti portabili sono nella cartella adiacente `Strumenti`; `GODOT_BIN` permette di scegliere un altro eseguibile.

Frecce/WASD: guida; spazio: freno; R: ripristino con invalidazione della prova; F11: finestra/schermo intero; Esc: esci. **Target concordato: monitor 4K, 3840 × 2160 a 60 Hz, obiettivo 60 FPS.** La fisica resta a 120 Hz. Il testo si adatta alla finestra; il rendering 3D segue la risoluzione effettiva dello schermo.

I pulsanti o i tasti **1–8** scelgono gli esercizi. Le dimostrazioni automatiche passano al manuale appena si preme un comando di guida; R ripete l’esercizio selezionato. Le pose inclinate iniziali delle prove 6–7 e l’impulso iniziale delle frenate sono dichiarati nell’interfaccia.

**Avvia personaggi.cmd** apre ora Bernie al volante nella scena con la macchina; **V** alterna auto, Bernie e Bianca. Le mani rimangono sui comandi/appigli mentre busto, testa e mantellina reagiscono al movimento fisico. Cappelli ridotti e liberati dalle orecchie. Dettagli in [Animazioni](docs/ANIMAZIONI.md).

Il precedente banco delle pose resta disponibile con **Avvia banco precedente.cmd** e usa il proprio modello e la propria configurazione storica. Gli esercizi di guida 1–8 e i comandi F11/Esc sono conservati.

## Base tecnica disponibile

| Parte | Consegna | Limite della verifica |
| --- | --- | --- |
| Godot | Laboratorio con sospensioni, pneumatici, trazione anteriore, carico alto e otto modalità selezionabili | Salita, frenate, cerchio, ribaltamento e recupero provati; fisica ancora sperimentale e rigida |
| Calcoli | Masse, baricentro, tensore completo, aderenza combinata | Test Python e confronto Godot passati; tensore completo ancora da applicare al corpo dinamico |
| Regole | Checkpoint ordinati, sosta, visita, ritorno e salvataggio atomico | Modello Python, da collegare alla scena 3D |
| Valle | 91 sagome OSM, inventario e mappa del sopralluogo | Dati mappati; quote, facciate e copertura da verificare |
| Blender | Generatori delle sagome di prova e delle guide del borgo | Eseguiti: `.blend`, GLB e 91 guide piatte; anatomia e modelli finali da approvare |
| Esplorazione | Controller di movimento e seguito della compagna | Richiedono rig, navmesh e integrazione nella scena |
| Percorso | Pipeline WGS84 → coordinate locali e superficie provvisoria | L’anello completo e il terreno non sono ancora acquisiti |

Il laboratorio è un piazzale sintetico con rampa e cerchio di riferimento: **non rappresenta Faedis o Valle**. La Yaris 0.2 usa superfici riviste da fotografie e video Toyota; albero e coffa restano segnaposto, mentre Bianca e Bernie conservano i rig locali. La fedeltà artistica finale dell’auto è ancora da approvare.

## Verifiche senza editor

Con Python 3.12, senza dipendenze per calcoli e regole:

```bash
python tools/check_project.py
```

Per GDScript installare `requirements-dev.txt` e lanciare `gdparse`, `gdformat --check` e `gdlint` sui file in `godot/scripts` e `godot/tests`. Il workflow GitHub replica i controlli; non pubblica release.

## Esperienza prevista

Partire da Faedis, salire verso Valle, parcheggiare in un prato lungo la strada sotto il paese, scendere e visitare il borgo a piedi; poi tornare all’auto e completare l’anello senza ribaltarsi. La passeggera deve risalire sulla coffa prima del ritorno.

Il territorio segue l’anello di circa 20 km mostrato dall’utente. Valle è la meta e riceve la maggiore fedeltà: disposizione degli esterni, chiesa, campanile, piazzetta, accessi e viste. Faedis e le località secondarie possono essere più generiche, con la stessa coerenza artistica.

## Vincoli confermati

- PC Linux e Windows, gioco nativo offline e singolo giocatore.
- Stile cartoonesco curato e fisica coerente per guida, carico alto e occupanti.
- Yaris Hybrid MY 2022 Trend italiana senza optional aggiuntivi; rosso mantenuto come richiesto.
- Bianca più affusolata, Bernie compatto; musetti semplici, occhi ridimensionati, costumi e corporature dagli studi di animazione. Bipedia autorizzata.
- Mai allungare zampe o arti per raggiungere i comandi: seduta, appoggi e prolunghe meccaniche devono adattarsi ai personaggi.
- Locomozione su due zampe nella visita; la compagna segue il giocatore.
- Parcheggio candidato PV-01 osservato in via Prestento; punto esatto ancora da confermare.

## Documentazione

| Documento | Contenuto |
| --- | --- |
| [Preparazione tecnica](docs/PREPARAZIONE_TECNICA.md) | Risultati verificati, approssimazioni e lacune |
| [Collaudo sul PC](docs/COLLAUDO_PC.md) | Primo import Godot, prove e generatori Blender |
| [Architettura](docs/ARCHITETTURA.md) | Responsabilità, coordinate e interfacce |
| [Mappa del sopralluogo](reports/valle_survey_map.svg) | Base OSM planimetrica, senza quote |
| [Progetto completo](docs/PROGETTO.md) | Direzione artistica, dinamica, animazioni, esplorazione, sviluppo e collaudi |
| [Roadmap](docs/ROADMAP.md) | Fasi, criteri di accettazione e attività ancora aperte |
| [Decisioni](docs/DECISIONI.md) | Richieste vincolanti e scelte progettuali da verificare |
| [Riferimenti e sopralluogo](docs/RIFERIMENTI_E_SOPRALLUOGO.md) | Riscontri del borgo, fonti, date e lacune |
| [Riferimenti dei topolini](references/README.md) | Anatomia e occhi, con provenienza dei due allegati |

## Stack proposto

Il progetto usa **Godot 4.5.1 con Jolt integrato** e **Blender 4.5.1 LTS**, installati e avviati sul PC. Non sono presentati come le versioni più recenti. QGIS rimane utile per terreno e trasformazioni di datum.

## Primo risultato da costruire

Il prossimo passaggio è verificare silhouette, scala uniforme e rig dei personaggi nell’abitacolo, adattando seduta, comandi e appoggi alle zampe. Il laboratorio rigido ha ora i primi riscontri di salita, aderenza, sollevamento, ribaltamento e recupero. Il primo campione artistico completo rimane l’arrivo a Valle con prato, parcheggio e passaggio all’esplorazione. Fonti e attribuzioni della cartografia sono in [NOTICE.md](NOTICE.md).

## Provenienza e distribuzione

Le fotografie esterne sono collegate nella documentazione, non incluse come texture o asset del gioco. Gli allegati dell’utente restano riferimenti esterni alla repository pubblica; nella documentazione sono descritti i vincoli che fissano. Non è stata scelta una licenza di pubblicazione per il progetto.

## Yaris 0.1 nella copia locale

Aggiornamento del 19 ottobre 2026: **Avvia laboratorio.cmd** avvia questa copia con la Yaris rossa 0.1, esterni e interni, ruote collegate a sterzo/sospensioni e foro nel tetto per l'albero. Conservati Bianca/Bernie animati, gli otto esercizi, F11/Esc, configurazione grafica e fisica locali. Non sono stati sostituiti i lavori locali con la versione semplificata del laboratorio su GitHub.

**C** alterna auto, albero/coffa e abitacolo; **V** conserva le viste auto/Bernie/Bianca; **O/H** comandano porte e portellone (apertura sotto 0,2 m/s). WASD/frecce, Spazio, R e 1–8 mantengono le funzioni precedenti. Forme e materiali restano una prima base da scolpire; seduta rialzata, volante adattato e pedali dei personaggi sono provvisori e richiedono il fitting definitivo nell'abitacolo. Il modello di serie e la fisica locale non vengono ritarati per questa integrazione.

Asset e riferimenti importati dal commit GitHub `7d47d253d334f8ad13738c73a6104ef343ad5b22`; i file condivisi del laboratorio sono integrati selettivamente per conservare le modifiche locali. Le prove della copia GitHub in `reports/yaris_2022/VERIFICA.md` sono distinte dalle nuove prove locali in `reports/yaris_2022/LOCAL_COPY.md`.


## Valle 3D 0.1 — integrazione del 20 ottobre 2026

Prototipo geografico separato, avviabile con `Avvia Valle 3D.cmd`. 36 settori DTM, 91 sagome OSM, strade provvisorie; rigenerazione e limiti in `docs/VALLE_3D.md`. Auto, personaggi, scena iniziale e lavori precedenti conservati.


DTM circuito ricevuti il 20/10/2026: 41 tessere e 9.966 campioni dell’asse candidato coperti; differenze nelle sovrapposizioni registrate senza fusione implicita. Catalogo e limiti in `docs/DTM_CIRCUITO_COMPLETO.md`.


## Circuito 3D 0.1 — corridoio del terreno

352 settori con dettaglio/collisioni a caricamento progressivo, fonti per vertice e asse OSM provvisorio. Avvio con `Avvia circuito 3D.cmd`; procedura e limiti in `docs/CIRCUITO_3D.md`. Auto, personaggi e F5 conservati.
