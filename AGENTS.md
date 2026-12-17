# Indicazioni per lavorare su Coffa e tornanti

Leggere README.md, docs/DECISIONI.md e la fase attiva di docs/ROADMAP.md prima di modificare il progetto. Il documento completo è docs/PROGETTO.md.

## Vincoli del prodotto

- Direzione aggiornata dall’utente il 19 ottobre 2026: adattare anche corporatura, volti e costumi agli studi di Bianca e Bernie. Bianca più affusolata, Bernie più compatto; postura e locomozione bipedi autorizzate. Conservare zampe, coda sottile, carattere da topo e arti a lunghezza fissa. Consultare `references/bianca_bernie/` e `docs/PERSONAGGI.md`.
- Non allungare le ossa o stirare il rig tramite IK. Adattare seduta, prolunghe meccaniche e appoggi.
- Ultima direzione dell’utente, 19 ottobre 2026: sostituire la GR con la Yaris Hybrid 2021 dalla mod BUSSID locale “2021Toyota Yaris Hybird MAH Channel.bussidmod”, mantenendo il rosso. Quattro portiere. GR e Trend procedurale sono conservate come versioni storiche.
- Valle è la meta e ha priorità di fedeltà; le località secondarie possono essere generiche.
- La visita a piedi fa parte del perimetro principale. Preservare parcheggio, discesa dalla coffa e ritorno alla guida.
- Conservare il giro completo, distinguendo la sosta a Valle dal completamento dell’anello.
- Direzione approvata dall’utente: albero e coffa a sezione circolare, decorati in stile nave pirata; preservare la Yaris Hybrid approvata e il fitting di Bianca.

## Metodo e prove

- Non presentare come implementati elementi soltanto pianificati.
- Distinguere osservazioni dirette, stime e lacune del sopralluogo; citare fonti e date.
- Non inventare dimensioni metriche da una prospettiva Street View.
- La dinamica deve derivare da forze, masse, inerzie e contatti; niente ribaltamenti attivati da soglie arbitrarie di velocità.
- Evitare duplicazioni delle masse durante ingresso/uscita dei personaggi.
- Ogni fase richiede le verifiche previste nella roadmap prima di essere segnata completa.
- Non introdurre una licenza di pubblicazione per gli asset di terzi o per i riferimenti dell’utente.
- Non creare una build fittizia per far apparire il progetto più avanti di quanto sia.

L’utente ha autorizzato tutto lo sviluppo utile. Blender 4.5.9 LTS e Godot 4.5.1 sono stati eseguiti per rig, reazioni alle accelerazioni, prese IK e mantellina. Distinguere i test del laboratorio da percorso, locomozione e collaudo del viaggio completo. Vedere docs/ANIMAZIONI.md. Non presentare controlli statici come esecuzioni nel motore. Queste indicazioni non estendono l’autorizzazione a pubblicare una release o cambiare la visibilità della repository. Non richiedono lavoro con più agenti.


Questa copia locale conserva anche gli otto esercizi di guida, i controlli F11/Esc e le impostazioni 4K precedenti. Il banco Emile è storico e usa mouse_rig_legacy.json; la direzione attiva è Bianca/Bernie. Non eliminare i precedenti lavori locali.


## Modello obbligatorio per i collaudi — 21 ottobre 2026

Richiesta esplicita dell’utente: da ora tutte le prove devono usare il modello finale con Yaris approvata, pennone/coffa pirata e i due topolini ispirati a Bianca e Bernie. Non usare GR, Trend procedurale o proxy pubblici per i nuovi collaudi. Il controllo final_vehicle_guard.gd deve confermare tutti e quattro gli asset caricati e visibili. Conservare asset privati e impostazioni locali.
