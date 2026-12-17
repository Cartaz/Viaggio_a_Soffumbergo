# Roadmap verificabile

**Direzione attiva aggiornata:** Bianca affusolata e Bernie compatto con rig a 35 ossa, guida e tenuta della coffa animate dalla fisica. Vedere [Animazioni](ANIMAZIONI.md) e [Personaggi](PERSONAGGI.md). Le descrizioni del precedente modello Emile e i relativi benchmark rimangono documentazione storica, non la specifica attuale dei protagonisti.

Stato al 19 ottobre 2026: primo collaudo PC e laboratorio dinamico eseguiti con Godot/Jolt. Equilibrio e guida passano a 60/120/240 Hz; il nuovo banco supera 39 esecuzioni e 33 confronti su salita, frenate, cerchio, sollevamento, ribaltamento e recupero. Rapporti: `reports/pc_validation.json` e `reports/dynamics_validation.json`. P1 rimane aperta per anatomia, rig, cinematismi e limiti fisici indicati in [Laboratorio dinamico](LABORATORIO_DINAMICO.md). Target grafico concordato: 3840 × 2160, 60 FPS su monitor 60 Hz. Una casella completata richiede una consegna o una prova ispezionabile.

## Consegna preparatoria senza Godot/Blender

- [x] Calcoli di massa, baricentro e tensore con test analitici.
- [x] Modello Python delle regole della gita, proprietà unica della massa e salvataggio atomico.
- [x] Ventotto test numerici/logici/geografici eseguiti.
- [x] Sorgenti del laboratorio Godot, telemetria e prove motore predisposte.
- [x] Sorgenti dei controller di movimento e seguito, da integrare.
- [x] Generatori Blender per ingombri e guide, controllati sintatticamente.
- [x] Copia OSM del borgo, inventario di 91 sagome e mappa planimetrica.
- [x] Pipeline di trasformazione e preparazione di una strada con quote verificate.
- [x] Parsing/lint GDScript e istruzioni di collaudo sul PC.

Queste consegne non chiudono automaticamente le prove P1–P4. Venti cicli logici Python non equivalgono a venti cicli animati in gioco.

## P0 — Fondamenti e riferimenti

- [x] Scrivere progetto e criteri di collaudo.
- [x] Fissare Yaris Trend MY22 senza optional tramite richiesta dell’utente e scheda Toyota.
- [x] Osservare i riferimenti anatomici e degli occhi.
- [x] Esaminare campioni Street View di via Prestento e del nucleo davanti alla chiesa.
- [x] Confrontare quattro fotografie originali con autore e data.
- [ ] Confermare il prato preciso con l’utente.
- [ ] Verificare il collegamento pedonale continuo prato–borgo.
- [ ] Censire gli esterni caratteristici di Valle e indicare le lacune.
- [ ] Ricavare una polilinea stradale riutilizzabile e verificare quota e sistema di riferimento del terreno.
- [ ] Completare il censimento dei tornanti di salita e discesa.

Uscita: dossier del percorso e del borgo con copertura esplicita, riferimenti del veicolo e prova di scala dei protagonisti.

## P1 — Anatomia, abitacolo e laboratorio fisico

- [x] Prima approvazione di Bianca affusolata e Bernie compatto, musetti semplificati e occhi ridimensionati.
- [x] Rig, guida e presa sulla coffa dal movimento fisico, senza allungare gli arti.
- [x] Cappelli ridotti e mantellina che segue le braccia con correzione delle compenetrazioni.
- [ ] Approvare dimensioni e fitting sull’abitacolo definitivo.
- [ ] Progettare seduta e prolunghe dei pedali con arti a lunghezza fissa.
- [x] Preparare banco di posa bipede con guidatore seduto, scala candidata, rig articolato e rinvii a lunghezza fissa; 5.120 verifiche nel motore. Approvazione della sagoma e integrazione restano aperte.
- [ ] Provare sterzata, frenata ed uscita dalla porta sullo stesso rig.
- [x] Implementare telaio, sospensioni, pneumatici e trazione anteriore nel laboratorio rigido provvisorio.
- [x] Calcolare masse, baricentro e tensore dell’insieme; nel motore resta l’approssimazione diagonale documentata.
- [x] Verificare nel laboratorio rigido equilibrio, salita, cerchio di raggio desiderato 20 m, saturazione dell’aderenza e primo sollevamento; il modello pneumatico resta semplificato.
- [x] Ottenere ribaltamento e recupero tramite forze, senza rotazioni imposte: cerchio progressivo e frenata dopo il sollevamento.
- [x] Confrontare questi scenari a 60/120/240 Hz e con ritmi di rendering simulati 30/60/144 FPS; non è un collaudo generale di tutte le manovre.

Uscita: build di laboratorio con telemetria e scenari ripetibili.

## P2 — Percorso e regole provvisorie

- [ ] Rendere l’anello completamente percorribile con geometria semplice.
- [ ] Implementare checkpoint direzionali, incidenti e ripartenze.
- [ ] Gestire la tappa di sosta e distinguere arrivo a Valle da conclusione del giro.
- [ ] Bloccare la partenza di ritorno senza entrambi gli occupanti nelle posizioni previste.

Uscita: giro valido e incidente dimostrati sulla geometria provvisoria.

## P3 — Arrivo a Valle come campione completo

- [ ] Modellare Yaris e protagonisti vicini alla qualità finale.
- [ ] Realizzare albero, coffa, accessi e cinematismi.
- [ ] Costruire prato, tratto stradale e collegamento al borgo.
- [ ] Mostrare parcheggio, portiera, pedana, discesa e risalita dalla coffa.
- [ ] Verificare camera e prestazioni con il carico e i materiali rappresentativi.

Uscita: campione giocabile che dimostri insieme stile, guida e passaggio a piedi.

## P4 — Valle esplorabile

- [ ] Ricostruire chiesa, campanile, piazzetta e facciate adiacenti documentate.
- [ ] Costruire i vicoli e percorsi esterni effettivamente verificati.
- [ ] Implementare camminata bipede, pendenze e gradini; il ciclo sul posto del banco pose non equivale al controller integrato.
- [ ] Implementare seguito della compagna e recupero dai blocchi.
- [ ] Collegare punti panoramici e sosta da picnic.
- [ ] Gestire salvataggi di visita e ritorno alla guida.
- [ ] Superare venti cicli completi di parcheggio, uscita, visita, rientro e ripartenza.

Uscita: visita continua senza blocchi e senza duplicazioni di personaggi o masse.

## P5 — Completamento e consegna

- [ ] Completare l’ambiente del circuito, con località secondarie più generiche.
- [ ] Rifinire audio, UI, tutorial, accessibilità e input.
- [ ] Verificare un giro completo con sosta e ritorno.
- [ ] Collaudare build esportate su Linux e Windows.
- [ ] Misurare prestazioni sull’hardware dichiarato e registrare limiti residui.
- [ ] Confezionare build, sorgenti artistici e documentazione.

Le stime di lavoro sono nel progetto completo e vanno ricalcolate dopo P3. Non assegnare una percentuale di completamento sulla sola quantità di documentazione.

## Yaris 0.1 nella copia locale

Aggiornamento del 19 ottobre 2026: **Avvia laboratorio.cmd** avvia questa copia con la Yaris rossa 0.1, esterni e interni, ruote collegate a sterzo/sospensioni e foro nel tetto per l'albero. Conservati Bianca/Bernie animati, gli otto esercizi, F11/Esc, configurazione grafica e fisica locali. Non sono stati sostituiti i lavori locali con la versione semplificata del laboratorio su GitHub.

**C** alterna auto, albero/coffa e abitacolo; **V** conserva le viste auto/Bernie/Bianca; **O/H** comandano porte e portellone (apertura sotto 0,2 m/s). WASD/frecce, Spazio, R e 1–8 mantengono le funzioni precedenti. Forme e materiali restano una prima base da scolpire; seduta rialzata, volante adattato e pedali dei personaggi sono provvisori e richiedono il fitting definitivo nell'abitacolo. Il modello di serie e la fisica locale non vengono ritarati per questa integrazione.

Asset e riferimenti importati dal commit GitHub `7d47d253d334f8ad13738c73a6104ef343ad5b22`; i file condivisi del laboratorio sono integrati selettivamente per conservare le modifiche locali. Le prove della copia GitHub in `reports/yaris_2022/VERIFICA.md` sono distinte dalle nuove prove locali in `reports/yaris_2022/LOCAL_COPY.md`.


## Valle 3D 0.1 — integrazione del 20 ottobre 2026

Prototipo geografico separato, avviabile con `Avvia Valle 3D.cmd`. 36 settori DTM, 91 sagome OSM, strade provvisorie; rigenerazione e limiti in `docs/VALLE_3D.md`. Auto, personaggi, scena iniziale e lavori precedenti conservati.


DTM circuito ricevuti il 20/10/2026: 41 tessere e 9.966 campioni dell’asse candidato coperti; differenze nelle sovrapposizioni registrate senza fusione implicita. Catalogo e limiti in `docs/DTM_CIRCUITO_COMPLETO.md`.


## Circuito 3D 0.1 — corridoio del terreno

352 settori con dettaglio/collisioni a caricamento progressivo, fonti per vertice e asse OSM provvisorio. Avvio con `Avvia circuito 3D.cmd`; procedura e limiti in `docs/CIRCUITO_3D.md`. Auto, personaggi e F5 conservati.
