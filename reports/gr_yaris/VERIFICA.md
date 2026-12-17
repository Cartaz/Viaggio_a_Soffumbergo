# Verifica locale — GR Yaris rossa

19 ottobre 2026. Avvio effettivo tramite il file originale **Avvia laboratorio.cmd**, con Godot 4.5.1 e rendering Windows a 1280 × 720. **40 controlli superati, 0 errori.** Il rapporto è `gr_integration.json`; le sei immagini acquisite nel motore sono nella stessa cartella.

Provati quattro contatti ruota, singola massa, accelerazione e spostamento in avanti, rotolamento, sterzo e risposta di imbardata, frenata, ripristino, portiere da fermo, blocco dell'apertura in marcia, viste di auto/abitacolo/Bernie/Bianca e presenza dei rig a 35 ossa. Verificata l'assenza delle porte posteriori e dell'articolazione del portellone nel modello GR fornito. La prova di accelerazione campiona dopo 1,5 secondi simulati.

Passano anche i 28 test generali Python e formato/lint dei tre script modificati. Il controllo strutturale dei due GLB verifica immagini incorporate, assenza di dipendenze esterne, pivot, passo e assenza del rig GTA nell'esportazione. Il foro del tetto è verificato sulla geometria con raggi.

Archivio `gcmyarisgr/dlc.rpf`, personaggi, controller delle forze e comando di avvio verificati invariati tramite SHA-256. Backup dei file sostituiti indicato in `install_manifest.json`. Questa verifica non è un benchmark 4K del percorso completo né una calibrazione della dinamica della GR.
