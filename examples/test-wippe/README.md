# Test-Shooting Babywippe (7.12.2026)

Fotos von der Auftraggeberin (Herstellerfotos einer Babywippe, nur für interne Tests). Die Bilddateien liegen nur auf dem GPU-Rechner (`.gitignore`), nicht im Repository.

- Upload-Gate: zwei Fotos mit echten Babys (Gesichter) abgelehnt und gelöscht; ein Foto mit Erwachsenem ohne Gesicht (51 % Personenfläche) steht auf „Mensch entscheidet" und wird nicht benutzt; zwei angenommen.
- `original-freigestellt.avif` (angenommen, mit Alphakanal) → `wippe.png`: auf den Umriss zugeschnitten, 763 × 1016 px.
- `original-raum.avif` (angenommen): Wippe im Raum, leicht seitlich, als möglicher zweiter Winkel.
- `prompts-reference.txt`: A Wippe allein, B Mädchen 3 J. daneben (Kuscheltier in der Wippe), C Junge 4 J. liest daneben.

Wiederholen:
`.venv/bin/python scripts/experiment_reference.py out/wippe-ref examples/test-wippe/wippe.png distilled 8 examples/test-wippe/prompts-reference.txt`
Etikett zurücksetzen (Kasten um das Etikett im Produktfoto):
`.venv/bin/python scripts/experiment_label.py examples/test-wippe/wippe.png 345 376 432 408 <bild> <ausgabe>`
