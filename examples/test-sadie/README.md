# Test-Shooting Sadies Puppenhaus (3.12.2026)

- `sadie-original.png`: Bildschirmfoto der Produktseite (Smyths, Artikel 219082), von der Auftraggeberin geliefert. Nur für interne Tests. Zwei weitere Bilder mit einem echten Kind hat das Upload-Gate wegen der Gesichter abgelehnt; sie sind nicht gespeichert.
- `sadie.png`: mit OpenCV-GrabCut freigestellt, Balkon von Hand nachgebessert (Wand zwischen den Geländerstäben entfernt), Kante 0,8 px weich. 362 × 535 px.
- `brief-kinderzimmer-1/2.json`: normale Pipeline; das Modell malt fast immer ein zweites Haus dahinter.
- `brief-kinderzimmer-3.json`: Grundlage für den Versuch mit festem Wandstreifen (`scripts/experiment_halo.py`).

Versuch wiederholen (Motiv 0, Streifen 48 px, Streifen bis 65 % der Haushöhe):
`.venv/bin/python scripts/experiment_halo.py <ausgabeordner> examples/test-sadie/brief-kinderzimmer-3.json 48 v3m0 0 0.65`
