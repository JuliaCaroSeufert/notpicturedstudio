# Prozess-Anforderungen (Stand 11.11.2026)

Antworten der Auftraggeberin auf die Prozessfragen. Ergänzt den Originalbrief in `HANDOFF.md`; bei Widerspruch gilt dieses Dokument.

## Rollen

- Das Briefing erstellt das eigene Team, nicht der Markenkunde. Grundlage ist ein Gespräch oder ein ausführliches schriftliches Briefing mit vordefinierten Regeln und Fragen.
- Zwei bis fünf Personen, getrennt in „erstellt" und „gibt frei". Vier-Augen-Freigabe ist machbar.
- Der Kunde sieht keine Zwischenstände, aber abgestimmte Fassungen (V1, V2, …).
- Finale Freigabe: erst intern (Sicherheit und Qualität), dann Kunde (Geschmack).

## Briefing

- Der Auftrag kommt unstrukturiert an und wird intern ins System übertragen.
- Das Formular wird in v1 von Hand ausgefüllt; kein Sprachmodell zum Übertragen von Gesprächsnotizen.
- Eingabe über ein Formular mit festen Feldern, dazu Bild- und Video-Input: Moodboards, Produktbilder, Referenzbilder.
- Ein Briefing beschreibt ein Shooting mit mehreren Motiven **oder** ein einzelnes Bild. Einzelne Motive können beschrieben werden, müssen aber nicht.
- Den Detailgrad der Szenenvorgabe wählt der Kunde frei.
- Referenzbilder ohne Menschen sind erlaubt. Moodboards und Videos mit Menschen werden abgelehnt; Bilder, die nur das Produkt und keine Gesichter zeigen, sind in Ordnung. Fotos mit Händen, aber ohne Gesicht, sind erlaubt (Entscheidung vom 11.11.2026). Regel im Upload-Gate: Gesicht → abgelehnt; kleiner Personenbereich ohne Gesicht → angenommen; größerer Personenbereich ohne Gesicht → ein Mensch entscheidet. Offen für den Anwalt: Eine Kinderhand ist ein Foto eines echten Kindes; ob das mit der Regel „keine echten Kinderfotos" vereinbar ist, sollte er bestätigen.
- Gesichter von KI-Personen sind erlaubt, aber nur mit Herkunftsnachweis (Entscheidung vom 7.12.2026, beide Stufen). Stufe 1: Bild stammt nachweisbar aus unserer Pipeline (Datei oder Pixel stehen in der Audit-Kette) und ein Mensch hat es freigegeben → angenommen; noch nicht freigegeben → ein Mensch entscheidet; gesperrt oder abgelehnt → abgelehnt. Stufe 2: Bild anderer KI-Anbieter mit C2PA-Signatur, die auf einer anerkannten Vertrauensliste steht und das Bild als rein KI-generiert ausweist → ein Mensch entscheidet, nie automatisch. Alles andere mit Gesicht bleibt abgelehnt; die bloße Erklärung „das ist KI" zählt nicht. Offen für den Anwalt.

## Personen im Bild

- Marken-Kinder (entschieden am 11.11.2026): Mischform. Ein interner, nicht öffentlicher Vorrat geprüfter Kinder; der Kunde bekommt daraus eine Vorauswahl, das gewählte Kind wird exklusiv für die Marke gesperrt. Passt keines, wird neu erzeugt. Start mit Auswahl pro Kunde, weil ein Vorrat erst mit GPU entstehen kann.
- Ein für eine Marke gesperrtes Kind soll mitwachsen: neue Versionen mit höherem Alter, abgeleitet aus der vorherigen.
- Altersspanne insgesamt: etwa 3 Monate bis 17 Jahre. **v1: nur 2 bis 10 Jahre**; Säuglinge und 11 bis 17 Jahre in v2.
- MVP: ein Kind pro Bild, keine Erwachsenen. Später sind Erwachsene und mehrere Personen notwendig.

## Produkt und Marke

- v1: Produkte, die neben dem Kind stehen oder liegen. Gehaltene Produkte in v2, getragene Kleidung später.
- Produktbilder liegen nur als Freisteller aus mehreren Winkeln vor, im Zweifel in Handyqualität. Keine 3D-Daten. Handyqualität muss funktionieren; der Kunde wird über die Grenzen informiert.
- **Produkttreue (Entscheidung vom 3.12.2026, ersetzt die frühere Regel „Pixel für Pixel"):** Das Produkt muss für Kundinnen und Kunden mit bloßem Auge dasselbe Produkt in einer anderen Umgebung sein. Es muss nicht pixelgleich sein. Verändern darf sich nur, was die neue Szene zwingend mit sich bringt: Licht, Schatten, Spiegelungen, Blickwinkel, Größe im Bild, Verdeckung. Alles andere bleibt: Form, Proportionen, Farben, Materialien, Muster, Aufdrucke, Teile und Zubehör. Keine neuen Merkmale, keine fehlenden, keine „Verschönerung". Im Zweifel wird das Bild aussortiert, nicht durchgelassen.
- Frühere Regel, gilt weiter für den Fall, dass das Foto eingeklebt wird: Ein Produktfoto darf als Ganzes angeglichen werden (Helligkeit, Farbstich), wenn das im Dossier steht.
- Markenidentität: Farbwelt, Bildstil, Logo-Regeln. Schriften und Textelemente kommen erst im Layout dazu, nicht ins Bild.
- Windel-, Bade-, Schwimm- und Unterwäsche-Kontexte sind in v1 ausgeschlossen.

## Auswahl und Korrektur

- Mindestens sechs Varianten pro Motiv.
- Korrekturen per Textkommentar. Änderungen müssen granular sein: Es ändert sich nur, was angefordert wurde.
- Beliebig viele Korrekturschleifen.

## Auslieferung

- Mehrere Seitenverhältnisse pro Motiv für Social Media und Web. Print in v2.
- Sichtbares KI-Label vorerst klein links unten.
- Compliance-Dossier als PDF pro Kampagne, mit den Nachweisen pro Bild.

## Umfang

- Start mit wenigen Kampagnen zu je 10 bis 30 finalen Bildern; muss skalierbar sein.
- Durchlaufzeit pro Shooting: 5 bis 7 Werktage.
