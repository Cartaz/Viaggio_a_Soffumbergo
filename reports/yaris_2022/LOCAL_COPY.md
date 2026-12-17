# Copia locale avviata dal comando Windows

Verifica del 19 ottobre 2026 sulla copia **C:\Giochi\Sviluppo\Viaggio a Soffumbergo**. L'avvio abituale rimane **Avvia laboratorio.cmd**, che usa Godot 4.5.1 dalla cartella adiacente Strumenti e apre il progetto a schermo intero.

## Integrazione

Importati i file della Yaris 0.1 dal commit GitHub `7d47d253d334f8ad13738c73a6104ef343ad5b22`: sorgente Blender, GLB di serie e variante con foro nel tetto, LOD, texture, scene di ispezione, fonti e generatori. Integrati selettivamente gli script locali, mantenendo gli otto esercizi di guida, Bianca/Bernie animati, i comandi V/F11/Esc e le impostazioni grafiche/fisiche. Nessun ripristino forzato del repository o sostituzione integrale del laboratorio locale.

L'esclusione Godot che copriva tutta `art/` impediva l'importazione dei nuovi GLB: l'esclusione è ora limitata ai sorgenti Blender e alle anteprime. L'originale è nel backup, insieme ai file condivisi modificati e allo stato Git precedente.

La Yaris sostituisce la carrozzeria e le ruote primitive. Sterzo, sospensioni e rotolamento sono sincronizzati con il corpo Jolt esistente. Resta un solo corpo da 1.605 kg. Non sono stati cambiati il modello di forze, il baricentro, la taratura o i rig dei personaggi.

## Comandi

- Doppio clic su **Avvia laboratorio.cmd**.
- Frecce/WASD, Spazio, R, 1–8 e F11/Esc conservano le funzioni precedenti.
- **V**: auto, Bernie e Bianca.
- **C**: auto ravvicinata, albero/coffa e abitacolo dal posto passeggero, così Bernie non copre la visuale.
- **O/H**: quattro porte e portellone; apertura sotto 0,2 m/s, chiusura sempre disponibile.

## Prove effettive

Windows x64, Godot 4.5.1 stable/Jolt, GL Compatibility, Radeon RX 6800, driver OpenGL 26.8.1.260806.

| Prova | Risultato |
| --- | --- |
| Importazione nell'editor headless | Completata; quattro GLB e texture importati |
| Avvio tramite il vero `Avvia laboratorio.cmd`, con prova `local_yaris_check.gd` | **38 controlli, zero errori**, sei immagini dal viewport; rapporto `local_integration.json` |
| Banco locale `lab_controls_bench.gd` | Passato: tasti 1–8, pulsanti, un corpo per esercizio, subentro manuale, ripristino con invalidazione |
| `python tools/check_project.py` | 28 test preparatori passati, controlli di integrità e report passati |
| gdformat/gdlint sugli script dell'integrazione | Passati |
| Confronto dei file da preservare e del risolutore fisico | Invariati launcher, impostazioni, configurazione veicolo, esercizi, modelli e controller dei personaggi; risolutore delle forze identico al backup |

La prova del launcher ha caricato `C:/Giochi/Sviluppo/Viaggio a Soffumbergo/`, controllato accelerazione, frenata, sterzo, ruote, sospensioni, camere, aperture e rig a 35 ossa dei due protagonisti. Dopo l'accelerazione iniziale: 1,343 m e 2,525 m/s; frenata da 3,665 a 0,0651 m/s. Sono risultati del laboratorio, non prestazioni Toyota.

Le acquisizioni sono a 1280 × 720 con avanzamento imposto a 60 frame/s e fisica a 120 Hz. Questo non è un nuovo benchmark a 4K: i precedenti risultati prestazionali restano riferiti alla loro versione del laboratorio.

![Yaris ed esercizi locali](local_auto.png)

![Abitacolo e Bernie](local_abitacolo.png)

![Bianca nella coffa](local_bianca.png)

## Limiti

La forma artistica dell'auto resta 0.1, da scolpire sostanzialmente. Gli appoggi e il piccolo volante già adattati alle zampe sono conservati: il loro fitting con sedili, plancia e volante di serie richiede ancora lavoro e può mostrare sovrapposizioni. Questa integrazione non certifica l'ergonomia definitiva, le prestazioni del percorso completo o una build distribuita.
