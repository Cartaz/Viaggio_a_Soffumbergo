# Decisioni e vincoli

**Direzione attiva aggiornata:** Bianca affusolata e Bernie compatto con rig a 35 ossa, guida e tenuta della coffa animate dalla fisica. Vedere [Animazioni](ANIMAZIONI.md) e [Personaggi](PERSONAGGI.md). Le descrizioni del precedente modello Emile e i relativi benchmark rimangono documentazione storica, non la specifica attuale dei protagonisti.

Aggiornato il 19 ottobre 2026. Il progetto completo rimane il riferimento per i dettagli; questo elenco permette di controllare le richieste senza confonderle con ipotesi tecniche.

## Richieste confermate dall’utente

| Tema | Decisione |
| --- | --- |
| Distribuzione | Nativa per Linux e Windows |
| Schermo di riferimento | Monitor 4K, 3840 × 2160 a 60 Hz; obiettivo 60 FPS, confermato il 19 ottobre 2026 sul PC |
| Percorso | Anello degli allegati, riconoscibile e adattabile |
| Meta | Valle di Soffumbergo |
| Fedeltà | Massima nel borgo; località secondarie più generiche |
| Sosta | Una zona verde sulla strada subito sotto il paese |
| Esplorazione | Scendere dall’auto e visitare il borgo |
| Auto | Ultima revisione esplicita del 19 ottobre 2026: Yaris Hybrid 2021 dalla mod BUSSID MAH Channel fornita dall’utente, rossa e con quattro portiere. Sostituisce la GR, giudicata troppo diversa. |
| Modifica | Foro nel tetto, albero tondo e coffa circolare in stile nave pirata, con legno, corde e decorazioni. |
| Protagonisti | Lui guida; lei viaggia sulla coffa in abiti da picnic |
| Anatomia e posa | Revisione esplicita del 19 ottobre 2026: corpo cartoonesco tondo e verticale, posa e locomozione bipedi, guidatore seduto; i nuovi due riferimenti illustrati sostituiscono la precedente direzione quadrupede |
| Espressività | Occhi scuri grandi, orecchie tonde grandi, muso corto, zampe e coda sottile; proporzioni cartoonesche come nei nuovi riferimenti |
| Revisione del modello | Emile di Ratatouille come riferimento principale delle proporzioni; ventre ampio, spalle strette, musetto a punta carino, niente denti visibili; singoli peli non necessari |
| Comandi | Prolunghe meccaniche e appoggi adatti alle zampe |
| Obiettivo originario | Completare l’anello senza ribaltarsi |
| Repository | Repository creata dall’utente: Cartaz/Viaggio_a_Soffumbergo, pubblica; nessuna modifica alla visibilità |

## Scelte progettuali proposte

- La visita è una tappa obbligatoria della gita completa; il ritorno conserva l’obiettivo iniziale.
- Il giocatore controlla il guidatore a piedi e la compagna lo segue.
- Il banco dei personaggi contiene il nuovo modello Blender con skinning su 18 ossa, scala uniforme candidata 1,10 e rinvii a parallelogramma con corsa 4/2 cm; 5.120 verifiche di portata e lunghezze, più 182 controlli sull’importazione e sui pesi. Topologia di produzione e visita integrata restano aperte.
- La passeggera scende e risale con una scaletta e appoggi compatibili con l’anatomia; non viene teletrasportata.
- Visita senza limite di tempo, con salvataggio alla sosta; i record riguardano i settori di guida.
- I due personaggi mantengono una scala complessiva grande rispetto a topi reali; dimensioni metriche definitive da provare sul sedile con scala uniforme.
- PV-01 è il prato candidato osservato lungo via Prestento, non il punto già confermato dall’utente.
- Godot 4.5.1/Jolt e Blender 4.5.1 LTS installati in versione portabile sul PC. Import, banco statico e prova di guida eseguiti; risultati in `reports/pc_validation.json`. QGIS resta utile per dati geografici e datum.

## Questioni aperte che non bloccano il laboratorio

- Punto preciso e confini della zona verde scelta.
- Collegamento continuo e documentato fra prato e borgo.
- Scala metrica, massa e baricentro definitivi dei topolini.
- Aspetto finale degli abiti e colori del pelo; i riferimenti anatomici e gli occhi sono già fissati.
- Portata dei vincoli elastici della struttura e parametri di aderenza.

## Cose che non risultano completate

Nessuna build finale esportata, modello 3D definitivo, terreno importato, censimento completo del borgo o rilievo integrale del circuito. Il laboratorio è ora eseguito nel motore, con 28 test Python, 1.014 verifiche Godot, banchi di base e 39 prove dinamiche con 33 confronti. Cerchio, salita, frenate, ribaltamento e recupero riguardano il modello rigido sperimentale. Le sagome Blender sono state generate, ma non approvate come asset finali. Le regole della visita sono un modello Python da collegare al 3D. Le misure del piazzale sintetico non sono prestazioni del gioco completo.

