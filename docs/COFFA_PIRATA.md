# Albero e coffa circolari in stile piratesco

Modello originale creato per la richiesta dell’utente: albero in quercia rastremato e a sezione circolare, coffa tonda con ponte di tavole, parapetto a doghe, corrimano circolare, cerchiature in ferro e rivetti di ottone. Corde, legature, mensole sottostanti, scaletta a funi, placca con teschio e ossa e piccolo pennone nero con Jolly Roger completano lo stile.

Il modello è in `art/rig/pirate/pirate_mast_coffa.glb`; il sorgente con materiali è in `art/source/pirate_rig/pirate_mast_coffa.blend`. Non richiede texture esterne. Sostituisce i due blocchi e il parapetto quadrato del laboratorio; la Yaris approvata resta identica.

Il ponte resta a 5,75 m e gli appigli a 6,226 m, alle posizioni del rig di Bianca. Nessun allungamento degli arti. Raggio del ponte 0,62 m, esterno del corrimano 0,732 m; il fusto varia da 0,108 a circa 0,074 m ed entra nel foro esistente. I proxy di contatto dell’albero e della piattaforma diventano cilindrici. Forze, masse, baricentro e inerzia del laboratorio restano quelli sperimentali precedenti; l’aspetto nuovo non è una calibrazione strutturale. La scaletta è un dettaglio visivo: la salita giocabile resta nella roadmap.

## Verifiche eseguite

Godot 4.5.1 su Windows: 42 controlli di guida e 24 controlli del nuovo insieme superati, con cinque viste native ispezionate. Il banco occupanti ha verificato 1.260 campioni di prese, lunghezze costanti degli arti e mantellina a 60/120/240 Hz. Tre prove mirate a 120 Hz superano i criteri esistenti: recupero da due ruote, ribaltamento per gravità e cerchio progressivo. Masse e codice delle forze conservati; cambiano i proxy di contatto circolari e i modelli visivi. Sono prove del laboratorio, non del viaggio completo.
