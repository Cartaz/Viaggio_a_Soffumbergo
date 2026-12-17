# Settore A — Faedis, SR356, Campeglio (ricognizione documentata)

> **Documento storico (ottobre 2026).** I tool e i test citati qui (per esempio `tools/check_project.py`, `tools/prepare_route.py`, `tests/test_sector_*.py`) non sono più nel ramo `main` dal 6/11/2026: si trovano nel ramo [`archive/pre-unreal-cleanup-2026-11-06`](https://github.com/Cartaz/Viaggio_a_Soffumbergo/tree/archive/pre-unreal-cleanup-2026-11-06). I dati geografici descritti restano validi e sono in `data/geography/`.

**Data del dossier:** 20 ottobre 2026. **Fonte primaria:** `CIRCUITO_SOPRALLUOGO.md` fornito nei file del progetto ChatGPT, sessione di ricognizione 19 ottobre 2026. **Stato:** inventario dei passaggi completo rispetto al dossier; rilievo visivo e planimetrico continuo **non completo**.

## Confini, verso e precedenze

Partenza: **Bar Al Telefono, Piazza I Maggio 23, Faedis**, punto di itinerario Google Maps (46.1527301 N, 13.3465502 E). Arrivo settore A: **bivio SR356 / via Monte San Lorenzo** (campione panoramico CIR-06, 46.1271692 N, 13.3666683 E). La svolta a sinistra in via Monte San Lorenzo è il **passaggio 7 e appartiene al settore B**, non al settore A.

Il percorso di riferimento è il [link Google Maps trasmesso dall'utente](https://www.google.com/maps/dir/Bar+Al+Telefono,+Piazza+I+Maggio,+23,+33040+Faedis+UD/Campeglio,+33040+UD/Festa+delle+Castagne+e+del+Miele+di+Castagno,+Piazza+A.Clementig,+1,+33040+Valle+UD/Canal+di+Griv%C3%B2,+33040+UD/Bar+Al+Telefono,+Piazza+I+Maggio,+23,+33040+Faedis+UD/). Nella sessione del 19 ottobre l'app riportava **18,7 km, 36 min e 24 passaggi per l'intero anello**; tali valori non sono misure metriche né tempi di gioco. Nel tratto A, la somma delle **sei distanze arrotondate** dell'app è **4.009 m circa** (9 + 44 + 3.400 + 78 + 78 + 400). Questa somma non è una misura della polilinea.

## Manovre del settore A (sequenza originale conservata)

| ID | Passaggio Google Maps | Manovra dell'itinerario | Distanza dell'app | Evidenza collegata |
|---|---:|---|---:|---|
| A-01 | 1 | Esci dal parcheggio verso SR356 | 9 m | Solo waypoint del bar; uscita non osservata continuativamente |
| A-02 | 2 | Sinistra su SR356 | 44 m | CIR-02 nel contesto urbano; raccordo da verificare |
| A-03 | 3 | Sinistra su via Divisione Julia/SR356 | 3,4 km | CIR-02 presso Faedis e CIR-03 a Campeglio; **tratto intermedio non percorso** |
| A-04 | 4 | Sinistra in via Paolo Diacono | 78 m | CIR-03, CIR-04: incrocio e campione sulla via |
| A-05 | 5 | Riparti da Campeglio verso via Soffumbergo/SR356 | 78 m | CIR-04 e CIR-05; breve andata/ritorno da **mantenere** |
| A-06 | 6 | Sinistra su via Soffumbergo/SR356 | 400 m | CIR-05 al nodo iniziale, CIR-06 come confine A/B |

**Nota sui 78 + 78 m:** la deviazione nasce dal segnaposto intermedio dell'itinerario originale. Non equivale a un tornante di montagna e non è stata eliminata unilateralmente. Prima di renderla giocabile è necessario confermare la posizione e la sicurezza della manovra in una geometria topograficamente ricostruita.

## Registro fotografico: campioni, non copertura continua

| ID | Posizione del panorama (lat, lon) | Data immagini nel dossier | Descrizione osservata | Stato |
|---|---|---|---|---|
| [CIR-02](https://www.google.com/maps/@?api=1&map_action=pano&pano=4sUygydoDPHoH_dbPJvPwA&viewpoint=46.1524578%2C13.3456331&heading=107.07&pitch=0) | 46.1524578, 13.3456331 | luglio 2022 | Uscita Faedis: asfaltato, edifici porticati, marciapiedi, segnaletica orizzontale e imbocco tra case | Solo nodo |
| [CIR-03](https://www.google.com/maps/@?api=1&map_action=pano&pano=N239lPyW-lj2m9dKP8b4KQ&viewpoint=46.1285473%2C13.3621382&heading=90.96&pitch=0) | 46.1285473, 13.3621382 | aprile 2026 | Campeglio: intersezione, parapetti gialli presso gradini, edifici e piccola edicola | Solo nodo |
| [CIR-04](https://www.google.com/maps/@?api=1&map_action=pano&pano=Aqp-T-SmFdMBgTUmA18V7w&viewpoint=46.1294583%2C13.3624209&heading=185.3&pitch=0) | 46.1294583, 13.3624209 | marzo 2026 | Via Paolo Diacono: residenziale senza mezzeria, marciapiedi stretti, muro in pietra e recinzioni | Solo campione |
| [CIR-05](https://www.google.com/maps/@?api=1&map_action=pano&pano=b60bpfSwNiN1Bt-U7ulaBw&viewpoint=46.1287162%2C13.3623277&heading=185.99&pitch=0) | 46.1287162, 13.3623277 | marzo 2026 | Innesto a T con STOP, parapetti gialli, edifici vicini alla carreggiata | Solo nodo |
| [CIR-06](https://www.google.com/maps/@?api=1&map_action=pano&pano=apdNekWQ0-mRaBBCzONB1A&viewpoint=46.1271692%2C13.3666683&heading=110.04&pitch=0) | 46.1271692, 13.3666683 | aprile 2026 | SR356 / via Monte San Lorenzo: casa chiara con balcone, mezzeria e marciapiedi | Confine A/B |

Le date sopra sono **date delle immagini riportate nel dossier**, non nuove osservazioni effettuate oggi. Le coordinate rappresentano punti di panorama/waypoint, non assi stradali verificati o misure catastali.

**Riscontro amministrativo indipendente:** [FVG Strade, scheda ufficiale SR356](https://www.fvgstrade.it/it/21735/s-r-356-di-cividale) include Faedis e Campeglio tra i centri abitati attraversati. Non fornisce in questo rapporto larghezza, quota o raggio di ogni curva del settore.

## Lacune bloccanti per una mappa guidabile e fedele

1. **A-GAP-01 — Partenza/uscita:** posizione reale d'immissione dal bar, accessibilità, parcheggio, raccordo verso CIR-02, passaggi 1–2.
2. **A-GAP-02 — SR356 Faedis–Campeglio:** continuità dei 3,4 km di passaggio 3; ogni curva, incrocio, segnale rilevante, ponte, muro, banchina e ingombro per la coffa.
3. **A-GAP-03 — Deviazione di Campeglio:** seguire senza salti CIR-03 → CIR-04 → CIR-05, chiarendo l'andata/ritorno dei passaggi 4–5.
4. **A-GAP-04 — Campeglio–Monte San Lorenzo:** continuità dei circa 400 m (passaggio 6) fra CIR-05 e CIR-06.

**Dati attualmente assenti:** polilinea stradale utilizzabile; coordinate di vertici dell'asse; quote con datum verticale; profilo, pendenze, raggio delle curve, sezione stradale, inclinazione trasversale, altezza libera da rami/cavi, collisioni e modelli di edifici verificati. Un tratto con due campioni agli estremi **non** diventa «osservato in continuità». Non esiste una percentuale di copertura in chilometri dimostrabile.

## Traduzione in sviluppo senza inventare dettagli

- **Geografia:** acquisire un asse stradale da fonte riutilizzabile (per esempio OSM, verificando connessioni e orientamento), conservare i dati originari e la provenienza; controllare rispetto alla sequenza A-01…A-06. Non disegnare il tracciato attraversando in linea retta le coordinate dei panorami.
- **Altimetria:** caricare DTM/quote con datum verticale esplicito, risolvere eventuale conversione al sistema richiesto da `tools/prepare_route.py`, poi generare la strada provvisoria. Finché questo non è possibile, `route_polyline` resta `null`.
- **Street View:** avanzare realmente dal bar al bivio di Monte San Lorenzo, annotando ciascuna interruzione; per le svolte e le curve documentare ingresso, centro e uscita, vista nel verso di marcia, margini e occlusioni. Non riutilizzare immagini Google come texture o geometria derivata.
- **Gioco:** tutorial di partenza/frenata progressiva sul tratto sicuro **da individuare**, seguito dalle normali manovre di Campeglio. Il volume del mast/coffa necessita di verifica di ingombro, senza dichiarare oggi un'altezza libera. Faedis/Campeglio possono essere più generici di Valle, ma non va presentata una facciata inventata come osservata.
- **Consegna al B:** CIR-06 è riferimento al confine; il settore successivo inizia solo con la manovra 7 verso Monte San Lorenzo.

## Artefatti verificabili

- `data/geography/sector_a_survey.json`: tutti e sei i passaggi originali con progressiva ottenuta da distanze arrotondate, lacune, fonti e confine.
- `data/geography/sector_a_observations.geojson`: punto della tappa iniziale e cinque panorami, in EPSG:4326 e **senza quote**.
- `tests/test_sector_a_survey.py`: integrità dello schema, sequenza, distanza aritmetica, riferimenti ai panorami e obbligo di non inventare una polilinea.

**Risultato consegnato:** inventario documentale/geografico coerente con il dossier. **Non consegnato:** sopralluogo continuo, percorso metrico 3D o collaudo fisico in Godot/Blender. L'assenza di quei risultati non deve essere nascosta chiamando «completo» il rilievo.
