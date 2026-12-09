# Handoff: Stand am 26.11.2026 (nach der ersten GPU-Sitzung)

Dieses Dokument überträgt den Stand in eine neue Session, die direkt auf dem GPU-Rechner läuft. Die frühere Fassung (Stand nach der Recherche) liegt in der Git-Historie.

**Sprache:** Die Auftraggeberin schreibt Deutsch und wird geduzt. Sie ist keine Entwicklerin: Ergebnisse in Alltagssprache erklären, Entscheidungen als konkrete Fragen vorlegen.

**Arbeitsweise (von ihr so gewollt):** Modul für Modul, mit Tests und einem Checkpoint-Bericht nach jedem Schritt. Vor jedem neuen Schritt ihr OK abwarten. Vor jeder Modellfestlegung die Lizenz an der Quelle lesen und jedes Gating nennen. Bei Unsicherheit blockieren statt durchlassen.

**Branch:** `claude/hopeful-clarke-eyxge1`.

## 0d. Große GPU in London seit 9.12.2026 (zuerst lesen)

- Für den Vergleich mit Qwen-Image-Edit-2511 in bf16 gibt es eine zweite Instanz `nps-gpu-gross`: **g7e.2xlarge in eu-west-2 (London)**, NVIDIA RTX PRO 6000 (Blackwell) mit **96 GB**, 8 vCPUs, 64 GB RAM, 300 GiB, Deep-Learning-Base-AMI Ubuntu 24.04, Benutzer `ubuntu`. In Frankfurt war g6e trotz Kontingent nicht startbar; Azure (A100) wurde parallel beantragt.
- Frisch aufgesetzt: Umgebung wie in Abschnitt 4, Punkt 1 einrichten. Der cuDNN-Stolperstein aus 0b gilt vermutlich auch hier; `unset LD_LIBRARY_PATH` steht in `~/.bashrc`, wenn die Einrichtung nach `docs/GPU_EINRICHTUNG.md` erfolgte. Blackwell braucht ein torch mit CUDA 12.8 oder neuer (cu130 passt).
- Aufgabe: `scripts/experiment_qwen.py` ohne Quantisierung, Vergleich mit FLUX.2 klein 4B an der Babywippe (siehe 0c). Die Irland-Instanz (A10G) bleibt für FLUX-Arbeiten.
- London ist UK, nicht EU (Angemessenheitsbeschluss); für den Test ohne Kundendaten unkritisch, aber in die Anwaltsliste aufgenommen.
- **Eingerichtet am 9.12.2026:** Treiber 595.91.07 / CUDA 13.2, Python 3.14.4, torch 2.14.1+cu130 (findet die RTX PRO 6000), diffusers 0.43.0, transformers 5.27.0; `LD_LIBRARY_PATH` war schon leer. Erkennungsmodelle bestehen die Prüfsummen, alle 201 Tests laufen durch.
- Produktfoto: `wippe.png` liegt nur in Irland; hier dient `examples/test-wippe/wippe-galerie.jpg` (aus der Galerie, dieselbe Freistellung auf Weiß, 763 × 1016, JPEG), nicht im Repository.
- Qwen-Image-Edit-2511 in bf16 (`experiment_qwen.py`, jetzt ohne Quantisierung als Standard; 4 Bit nur mit `NPS_QWEN_NF4=1`): Download 54 GB in 446 s ohne Token, Laden 141 s, 53,8 GiB; 60 s pro Bild (40 Schritte, CFG 4, 1024 × 1024), Spitze 58,0 GiB. Probebild sauber, Wippe glaubwürdig im Raum; Etikett unleserlich, Gestell zur anderen Seite. Vergleichslauf mit `prompts-v2.txt` (3 × 8, Seeds wie bei FLUX) in `out/wippe-qwen-v2`.
- **Ergebnis Vergleich (9.12.):** FLUX zum Vergleich mit derselben Vorlage, denselben Prompts und Seeds auf derselben Karte nachgerechnet (`out/wippe-flux-v2`, 1,5 s pro Bild); Qwen im Schnitt 53 s pro Bild (Laden aus dem Cache 23 s). Qwen: Form, Stoff, Netz und Gurt sehr treu, Bilder ruhig und glaubwürdig, kein zweites Kind (0 von 16); aber die Wippe ist durchweg **zu groß** (Lehne über dem Kopf des Kindes, trotz Größenangabe), Gestell immer gespiegelt, einzelne neue Merkmale (A3 schwarzer Einsatz, C3 blaue Gurtteile). FLUX: Größe meist stimmig, Gestell oft verbogen, in B4 sitzt ein zweites Mädchen in der Wippe. **Etikett bei beiden unleserlich.** Galerie: https://claude.ai/artifact/Ev2z1f67GU69x8Bxcda8my. **Urteil der Auftraggeberin: Qwen ist die bessere Richtung.** Sie hat dazu ihre Recherche „KI-Produkt- und Werbefotos mit Personen" (7.12.2026) geschickt. Kern: In der Praxis bleibt das echte Produkt der Anker (Maske, Produktkanten als Zwangsbedingung, danach Relighting); ein abweichend gezeichnetes Produkt (Logo, Form) ist nach § 5 UWG irreführend. Mein Vorschlag an sie: Qwen nicht mehr das Produkt zeichnen lassen, sondern eine Montage (echtes Produkt in richtiger Größe) mit Qwen um Kind, Licht und Schatten ergänzen, danach Produktpixel zurücksetzen. Wartet auf ihr OK.

## 0b. Umzug nach Irland am 7.12.2026 (zuerst lesen, ersetzt die Rechnerangaben in 0a)

- In Stockholm gab es tagelang keine freie GPU („Insufficient capacity" auch für g6.4xlarge, g6e). Neue Instanz `nps-gpu` in **eu-west-1 (Irland)**, Typ **g5.2xlarge**: eine **NVIDIA A10G mit 24 GB**, 8 vCPUs, 32 GB RAM, Image „Deep Learning Base OSS Nvidia Driver GPU AMI (Ubuntu 24.04) 20260717" (Treiber vorinstalliert), Benutzer `ubuntu`, 200 GiB Speicher, Schlüssel `nps-key-irland`. GPU-Kontingent in Irland: 8 vCPUs (also genau eine solche Instanz).
- Die Instanz wurde frisch aufgesetzt: Projekt, `.venv` und Modelle müssen neu eingerichtet werden (Punkt 1 in Abschnitt 4; torch-Index passend zum vorinstallierten Treiber wählen).
- A10G (Ampere) statt L4 (Ada): gleicher Speicher, ältere Architektur. Bilder sind nicht bitgleich zu früheren Läufen; bf16 wird unterstützt.
- Die alte Instanz in Stockholm liegt laut Konsolenangaben in einem **anderen AWS-Konto** und muss dort separat gelöscht werden.
- **Eingerichtet am 7.12.2026:** Python 3.12.3 (System), Treiber 595.71.05 / CUDA 13.2, torch 2.14.1+cu130 aus dem cu130-Index, diffusers 0.43.0, transformers 5.26.0. Die vier Erkennungsmodelle bestehen die Prüfsummen, alle 186 Tests laufen durch. `gpu_smoke.py`: Download plus Laden plus erstes Bild 23,5 s, jedes weitere Bild 3,3 s (L4: 4 s); gleicher Seed gibt dasselbe Bild.
- **Stolperstein:** Das AMI setzt in `/etc/profile.d/dlami.sh` `LD_LIBRARY_PATH` auf `/usr/local/cuda-13.2/lib` mit eigenem cuDNN 9.20. torch bringt cuDNN 9.24 mit; die Mischung bricht jede Faltung ab (`CUDNN_STATUS_SUBLIBRARY_LOADING_FAILED`). Abhilfe: `unset LD_LIBRARY_PATH` steht jetzt am Ende von `~/.bashrc`; in einer Session, die vorher gestartet wurde, Befehle mit `env -u LD_LIBRARY_PATH` aufrufen.
- Qwen-Image-Edit-2511 (rund 48 GB in bf16) passt nicht auf die A10G und nicht in die 32 GB Arbeitsspeicher; der Vergleich aus dem nächsten Abschnitt braucht eine größere Instanz oder eine quantisierte Fassung (dann deren Lizenz und Herkunft gesondert prüfen).

## 0c. Sitzung vom 7.12.2026: Babywippe, Zeichnen nach Vorlage

- Entscheidung der Auftraggeberin: Option (a), also mit FLUX.2 klein 4B auf der A10G weiter; **wenn es nicht vorangeht, zügig eine größere Instanz testen**. g6e (L40S 48 GB) gibt es laut AWS nicht in Irland, aber in Frankfurt (eu-central-1); g6e.2xlarge hat 8 vCPUs und passt damit in ein Kontingent von 8, sofern dort beantragt.
- Neues Testprodukt von ihr: eine Babywippe (Herstellerfotos, AVIF). Upload-Gate: 2 Fotos mit echten Babys abgelehnt und gelöscht, 1 Foto mit Erwachsenem steht auf „Mensch entscheidet", 2 angenommen. Details in `examples/test-wippe/README.md`.
- **Konflikt mit v1:** Babywippe ist ein Säuglingsprodukt, v1 kennt nur Kinder von 2 bis 10 Jahren neben dem Produkt. Im Test sitzt daher ein Kuscheltier in der Wippe und ein älteres Kind daneben. Bei ihr nachgefragt.
- Ergebnis Zeichnen nach Vorlage (24 Bilder, 6,2 s pro Bild auf der A10G): Wippe wirkt eingebettet, Licht und Schatten stimmen, Form und Farbe sehr treu. Fehler: **Markenetikett wird zu Buchstabensalat**, Gestell oft seitenverkehrt oder anders geformt.
- Ganzes Original zurücksetzen (SIFT + Homographie) scheitert bei dieser Wippe völlig (0 von 24), auch mit Kontrastverstärkung: dunkler Stoff hat zu wenig wiedererkennbare Punkte.
- Neu: `scripts/experiment_label.py` setzt nur das Etikett zurück (Gurt suchen, darin Etikett mit Maßstab und Drehung, Helligkeit angleichen, weicher Rand; unter Trefferwert 0,55 bleibt das Bild unverändert). Ergebnis sauber lesbar „BabyBjörn", aber nur bei 3 von 24 gefunden (große, frontale Wippe). Robuster wäre ein gelernter Merkmalsabgleich (etwa DINOv2, ohnehin für Schritt 6 geplant; Lizenz vorher prüfen).
- Galerie: https://claude.ai/artifact/RCkpbjaqGBRarN1MXb1Ytr. 
- **Urteil der Auftraggeberin: reicht alle nicht.** Teddy oft zerstört oder zerstückelt, Logo nicht leserlich, Wippe wirkt komisch, vor allem die Größe im Verhältnis zum Kind. Damit gilt ihre Vorgabe: zügig größere Instanz testen (g6e in Frankfurt, Qwen-Image-Edit-2511). Revision am 7.12. an der Quelle geprüft: weiter `6f3ccc0b…`, Apache 2.0, kein Gating.
- **Neuer Wunsch:** Das Upload-Gate soll Fotos mit Gesichtern annehmen, wenn die Personen KI-generiert sind. Vorschlag an sie: nur Bilder aus der eigenen Pipeline (Pixel-Hash in der Audit-Kette und eigene C2PA-Signatur; `AllowListUploadGate` gibt es schon), fremde KI-Bilder nur mit gültiger C2PA-Angabe „KI-generiert" plus menschlicher Prüfung; KI-Erkenner und bloße Erklärung reichen nicht. Wartet auf ihre Entscheidung.
- Sie will beide Stufen: gebaut in `src/nps/intake/synthetic.py`, angebunden in `Pipeline.register_upload`, 15 Tests. Stufe 2 greift erst, wenn `NPS_C2PA_TRUST_ANCHORS` auf die C2PA-Vertrauensliste (PEM) zeigt; bis dahin bleibt jedes fremde Bild mit Gesicht abgelehnt.
- FLUX mit `prompts-v2.txt` (ohne Teddy, mit Größenangabe): Größe besser, aber in 3 von 8 Bildern mit Mädchen ein zweites Kind hinter der Wippe.
- **Qwen-Image-Edit-2511 in 4 Bit (NF4, bitsandbytes) auf der A10G: unbrauchbar.** Laden 448 s (kalte Platte), 16,8 GiB, Spitze 20,4 GiB, 288 s pro Bild (40 Schritte, CFG 4), Bild völlig verrauscht. Abgebrochen. Nicht weiter verfolgt, weil auch ein repariertes Bild bei rund 5 min pro Bild zum Iterieren zu langsam wäre. Empfehlung: g6e.2xlarge oder g7e in Frankfurt mit Qwen in bf16 (`scripts/experiment_qwen.py` ohne Quantisierung).

## 0a. Neuer Rechner seit 3.12.2026: AWS (zuerst lesen)

- Die Auftraggeberin ist von IONOS zu **AWS** gewechselt: EC2-Instanz `nps-gpu`, Typ **g6.2xlarge** in **eu-north-1 (Stockholm)**: eine **NVIDIA L4 mit 24 GB** (23 034 MiB nutzbar), 8 vCPUs, 32 GB RAM, Ubuntu, Benutzer `ubuntu` (Befehle mit `sudo`). Treiber 595.112.07 mit CUDA 13.2 war vorinstalliert; torch aus dem cu130- oder cu132-Index sollte beide laufen. g6e (L40S, 48 GB) und g6.xlarge waren bei der Einrichtung ausgebucht.
- Zugang von außen regelt die AWS-Sicherheitsgruppe; prüfen, dass nur SSH (Port 22) offen ist. `ufw` ist hier nicht nötig.
- Die Instanz wird zwischen den Sitzungen **gestoppt, nicht gelöscht**: Projektordner, `.venv` und Modelle bleiben erhalten. Die öffentliche IP ändert sich bei jedem Start.
- Folgen der kleineren GPU: Bilderzeugung brauchte auf der H200 rund 17 GiB, passt also; die Bilder sind wegen anderer Hardware nicht bitgleich zu denen vom 26.11. Für das LoRA-Training wird es knapp (Text-Encoder-Ausgaben vorab berechnen, Gradient Checkpointing); reicht es nicht, der Auftraggeberin eine g6e-Instanz vorschlagen.
- AWS ist ein US-Unternehmen; als offener Punkt für den Anwalt geführt (Abschnitt 5, Punkt 4).
- **Eingerichtet am 3.12.2026:** Python 3.14.4, torch 2.14.1+cu130 (findet die L4 mit dem 595er-Treiber), diffusers 0.43.0, transformers 5.25.1. Die vier Erkennungsmodelle bestehen die Prüfsummen, alle 186 Tests laufen durch. `gpu_smoke.py`: Download plus Laden plus erstes Bild 148 s, jedes weitere Bild rund 4 s (H200: 0,5 s); gleicher Seed gibt dasselbe Bild.

## 0b. Sitzung vom 3.12.2026 (zuerst lesen)

**Wunsch der Auftraggeberin für die nächste Sitzung:** Den Ansatz „nach Vorlage zeichnen, dann Original zurücksetzen" erneut testen, und zwar (1) mit **besseren Produktfotos** (hohe Auflösung, mehrere Winkel, möglichst freigestellt; bei ihr anfragen, falls sie keine mitbringt) und (2) auf der **größeren Grafikkarte** (g6e, L40S 48 GB) mit Qwen-Image-Edit-2511 im Vergleich zu FLUX.2 klein 4B. Vorher Revision und Lizenz von Qwen-Image-Edit-2511 an der Quelle prüfen (Stand 11.11. in `docs/LIZENZPRUEFUNG.md`). Offen von ihr zu bestätigen: ob Verdeckung des Produkts durch das Kind erlaubt ist.

- Korrektur: `Flux2KleinInpaintPipeline.from_pipe` wandelte ohne `dtype` die geteilten Gewichte in float32 um (OOM auf der L4; auf der H200 liefen die Inpainting-Bilder vom 26.11. daher in float32, obwohl das Manifest bfloat16 sagte). Jetzt mit `dtype=torch.bfloat16`. Ein Shooting mit 6 Varianten dauert rund 1 Minute.
- Urteil der Auftraggeberin zum alten Puppenhaus: wirkt aufgeklebt, Haus sieht billig aus, keine Interaktion mit der Umgebung. Neues Testprodukt: Sadies Puppenhaus (Smyths), siehe `examples/test-sadie/README.md`. Entscheidung von mir (sie hat „mach die Verbesserungen" gesagt): Kind berührt das Produkt nicht (keine Überdeckung); die Variante „Hand darf kleinen Teil verdecken" ist noch nicht entschieden.
- Ergebnis: Licht und Perspektive aus dem Produktfoto in die Szenenbeschreibung übernehmen hilft deutlich. Neues Problem: Das Modell malt in 9 von 10 Bildern ein zweites Haus hinter das echte; Beschreibung und `image_reference` helfen nicht. **Fester Wandstreifen** hilft (6 von 6 ohne zweites Haus): erst leerer Raum per Text-zu-Bild, davon ein Streifen von 48 px um die oberen 65 % des Produkts fest, Rest wie bisher malen (`scripts/experiment_halo.py`). Kosten: ein zweiter Modelllauf pro Bild.
- Galerie für die Auftraggeberin: https://claude.ai/artifact/SwERm4H6e2gktCgcepxCt8. Wartet auf ihr Urteil, bevor der Wandstreifen in die Pipeline eingebaut wird (dann mit Tests, Manifest-Eintrag und Platte als eigenem Seed).
- **Urteil der Auftraggeberin zu den Wandstreifen-Bildern: nichts verbessert**, Haus weiter aufgeklebt, Kind mit Fehlern (Zähne); andere Anbieter haben deutlich bessere Qualität. Sie hat gebeten, den Ansatz grundsätzlich zu prüfen.
- **Grundsatzprüfung (3.12.):** (1) Basismodell (50 Schritte) statt destilliert: Kind natürlicher, Haus bleibt aufgeklebt; rund 6 min pro Bild auf der L4. (2) Angleichungsdurchgang über das ganze Bild (Inpainting mit voller Maske, Stärke 0,3 bis 0,35) plus Rückkopie der Feindetails: kaum sichtbare Wirkung (`scripts/experiment_harmonize.py`). (3) **Haus nach Vorlage zeichnen lassen** (Flux2KleinPipeline mit `image=[Produktfoto]`, destilliert, rund 5 s): Haus steht im Raum, gemeinsames Licht, glaubwürdige Interaktion; Aufbau, Dach, Balkon, Treppe, Möbel stimmen, kleine Details weichen ab, in 2 von 8 Bildern deutlicher (`scripts/experiment_reference.py`, Prompts in `examples/test-sadie/prompts-reference.txt`). Ein Bild sperrte Marqo (0,62) bei Freepik 99,92 % neutral; Fehlalarme bei sitzenden Kindern in weißer Strumpfhose für die Kalibrierung (Punkt 4) merken.
- Schluss: Pixelgenaues Einkleben eines Fotos aus anderem Blickwinkel wirkt grundsätzlich aufgeklebt. Der Wechsel zum Zeichnen nach Vorlage verlangt eine Änderung der Anforderung „Produkt bleibt Pixel für Pixel" → Entscheidung der Auftraggeberin. Recherche: Qwen-Image-Edit-2511 (Apache 2.0, schon geprüft) gilt als stärkstes offenes Modell für Licht und Produkttreue, braucht aber rund 48 GB (g6e); ReCoEdit-RL (LoRA für Produkttreue) noch nicht lizenzgeprüft.
- **Entscheidung der Auftraggeberin (3.12.):** Produkt muss nur für das Auge gleich sein, nicht pixelgleich; nur szenebedingte Änderungen erlaubt, keine neuen Merkmale. Eingetragen in `docs/ANFORDERUNGEN.md`. „Verdeckung" habe ich in die Liste der erlaubten Änderungen geschrieben; von ihr noch zu bestätigen.
- **Prototyp „Original zurücksetzen"** (`scripts/experiment_fidelity.py`, `scripts/experiment_restore.py`): SIFT + Homographie richten das Original auf das gezeichnete Haus aus; Abweichungskarte findet echte Änderungen (Sessel, Dachmuster, Bad). Zurücksetzen: Original × großflächiges Licht aus dem gezeichneten Bild (Unschärfe 18 px), Verdeckung durch das Kind (große Abweichung innerhalb der RT-DETR-Personenbox) bleibt gezeichnet. Ergebnis bei Bild p0_2 gut, leichter Doppelrand an der Hand. **Einschränkung:** Ausrichten klappte nur bei 1 von 7 Bildern, weil das Modell das Haus meist dreht. Nächste Versuche: Blickwinkel im Prompt festhalten, mehr Varianten, mehrere Produktwinkel; Prüfung, ob außerhalb des Original-Umrisses neue Teile gezeichnet wurden.
- Noch offen: Kamera wirkt weiter leicht von oben; Raum oft groß und leer; Motiv B (Teddy) schaut nach oben statt ins Haus; Angleichung von Helligkeit und Farbstich ist weiter nicht gebaut.

## 0. Stand am Ende der Sitzung vom 26.11.2026

- Erledigt: Punkt 1 (Umgebung), Punkt 2 (erster FLUX-Lauf, deterministisch gemacht), aus Punkt 5 vorgezogen: Szene um das Produkt malen (Inpainting). Punkt 3 (Wasserzeichen) und 4 (Kalibrierung) sind noch offen; Reihenfolge jetzt: Rest von Punkt 5 bzw. Produktqualität, dann 3, dann 4.
- Der GPU-Rechner wurde danach gelöscht. Neu einrichten nach `docs/GPU_EINRICHTUNG.md`, dann Umgebung wie in Punkt 1 beschrieben (torch zuerst aus dem cu130-Index).
- **Wunsch der Auftraggeberin für den Start der nächsten Sitzung:** Sie will sich die Bilder des Test-Shootings noch einmal ansehen. Ihr Urteil: **Das Puppenhaus sieht immer noch schlecht aus.** Erst mit ihr klären, was genau stört, bevor weitergebaut wird.
- Galerie mit beiden Durchgängen (privat, bleibt erhalten): https://claude.ai/artifact/HtBa7Et68PpEDzWHgq62Uz. Eine erste Galerie mit acht Stillleben ohne Menschen: https://claude.ai/artifact/4ZF7mA7csWKey7hRbVwPeu.
- Eingaben zum Wiederholen liegen in `examples/test-puppenhaus/` (Briefings, freigestelltes Demo-Puppenhaus, Original vor dem Freistellen). Das Puppenhaus ist selbst mit FLUX erzeugt (Seed 33, Studiofoto auf Weiß) und mit OpenCV-GrabCut freigestellt. `wohnzimmer-1` lief noch mit einer älteren Freistellung (kleine Kerbe links). Aufruf: `.venv/bin/nps run --out out/test-julia --brief examples/test-puppenhaus/brief-wohnzimmer-2.json --product examples/test-puppenhaus/puppenhaus.png --engine flux2-klein-4b --safety-gate provisional --upload-gate detectors`. Wegen der deterministischen Einstellungen sollten auf einer H200 mit denselben Versionen dieselben Bilder entstehen.
- Audit-Kette und Bilder des Test-Shootings sind mit dem Rechner gelöscht. Keine Variante wurde freigegeben oder abgelehnt. Freigaben trägt die Auftraggeberin unter dem Namen „Julia" ein.
- Vermutungen, warum das Haus noch schlecht wirkt (nicht geprüft): Das Produktfoto ist frontal und von vorn ausgeleuchtet, die Szene aber leicht von oben mit Fensterlicht von der Seite; Licht und Perspektive passen daher nicht. Die vereinbarte Angleichung des Produktfotos (Helligkeit, Farbstich) ist noch nicht gebaut. Der Rand von 2 px ist schmal. Ein echtes Produktfoto in passender Perspektive würde vermutlich mehr helfen als jede Technik.

## 1. Dokumente

| Datei | Inhalt |
|---|---|
| `README.md` | Einrichtung, Befehle, Stand je Baustein |
| `docs/ANFORDERUNGEN.md` | Prozess-Entscheidungen der Auftraggeberin (gilt bei Widerspruch) |
| `docs/ARCHITEKTUR.md` | Module, Engine-Schnittstelle, Reihenfolge; Abschnitt 8 enthält alle späteren Anpassungen |
| `docs/LIZENZPRUEFUNG.md` | Bildmodelle und BFL-Bedingungen, an den Originaltexten gelesen |
| `docs/LIZENZPRUEFUNG_SCHRITT3.md` | Erkennungsmodelle, Messwerte, offene Kalibrierung |
| `docs/GPU_EINRICHTUNG.md` | Anleitung, nach der dieser Rechner eingerichtet wurde |

## 2. Was gebaut ist (177 Tests, alle ohne GPU)

- **Schritt 0/0b:** Kampagne → Shooting → Motiv → Variante (mind. 6) → Fassung (V1, V2 …); Audit-Hash-Kette; Zustand wird nur aus der Kette gelesen; Dossier als JSON.
- **Schritt 1:** FLUX.2-[klein]-4B-Adapter, nur Text-zu-Bild, Revisionen gepinnt. **Noch nie auf einer GPU gelaufen.**
- **Schritt 2:** Versiegeln mit sichtbarem Label (links unten), Wasserzeichen-Schnittstelle, C2PA-Signatur (Testzertifikat). TrustMark ist angebunden, aber **nie mit dem echten Modell gelaufen**.
- **Schritt 3:** Upload-Gate (YuNet, RT-DETR v2) und vorläufiges Safety-Gate (Freepik, Marqo), mit echten Modellen auf CPU getestet. Schwellen **nicht kalibriert**.
- **Schritt 4:** Register der Marken-Kinder (Kandidat → Vier-Augen → Trainingssatz → Training → Einfrieren → Vorrat/Marke → Mitwachsen). Training ist ein **Platzhalter**.

## 3. Geltende Entscheidungen für v1

- Nur ein Kind pro Bild, 2 bis 10 Jahre. Säuglinge, 11 bis 17 Jahre, Erwachsene, mehrere Personen: v2.
- Produkte stehen oder liegen neben dem Kind. Gehalten: v2. Getragene Kleidung: später.
- Windel-, Bade-, Schwimm- und Unterwäsche-Kontexte ausgeschlossen.
- Nur FLUX.2 [klein] 4B. Die zweite Engine (Qwen) und die Posen-Bibliothek werden in v1 nicht gebraucht. RefControl-LoRA ist gestrichen.
- Kein Sprachmodell für das Briefing; Formular von Hand.
- Marken-Kinder: Mischform aus internem Vorrat und exklusiver Sperre; Start mit Auswahl pro Kunde.
- Produktfoto darf als Ganzes angeglichen werden (Helligkeit, Farbstich), Farbe und Form des Produkts bleiben. Noch nicht gebaut.
- Upload-Gate: Gesicht → abgelehnt; größerer Personenbereich ohne Gesicht (ab 15 %) → Mensch entscheidet; kleiner Personenbereich → angenommen.
- Kein BFL-Konto, keine BFL-API. Abgleich gegen reale Personen bleibt abgeschaltet.

## 4. Aufgaben für die GPU-Session (in dieser Reihenfolge, jeweils mit Checkpoint)

1. **Umgebung:** Der Rechner ist eine IONOS Cloud GPU VM in Frankfurt (H200-S: eine H200 mit rund 141 GB Grafikspeicher, Ubuntu, Benutzer vermutlich `root`), 3,00 € pro Stunde. Scaleway und OVHcloud hat die Auftraggeberin nach schlechten Erfahrungen verworfen; später ist ein Monatsserver bei Hetzner geplant (GEX44 mit 20 GB, dann Speicherbedarf beachten). Stand bei der Einrichtung (26.11.2026): GPU ist eine **H200 NVL mit 141 GB**, Treiber `nvidia-driver-580-server-open` (580.178.04, CUDA 13.0) ist installiert, Systemupdates sind eingespielt, die Firewall `ufw` ist aktiv und lässt nur SSH durch. Achtung: Die zuletzt installierten torch-Pakete waren für CUDA 13.2 gebaut; falls torch die GPU mit dem 580er-Treiber nicht findet, das torch-Paket für CUDA 13.0 nehmen statt den Treiber zu wechseln. Dann `python3 -m venv .venv`, dann `.venv/bin/pip install -e ".[dev,gpu,detectors]"`, `nvidia-smi` prüfen, `.venv/bin/python scripts/fetch_models.py`, Tests laufen lassen. Die Hugging-Face-Bibliothek lädt hier normal; in der alten Umgebung war ein Download-Server gesperrt.
   **Erledigt am 26.11.2026:** torch zuerst aus dem CUDA-13.0-Index installieren (`.venv/bin/pip install torch --index-url https://download.pytorch.org/whl/cu130`), danach das Projekt; so findet torch 2.14.1+cu130 die H200 mit dem 580er-Treiber. pip hat diffusers 0.43.0 und transformers 5.24.1 gezogen (nicht 0.42.1). Die vier Erkennungsmodelle laden und bestehen die Prüfsummen, alle 177 Tests laufen durch.
2. **Erster echter FLUX-Lauf:** `.venv/bin/python scripts/gpu_smoke.py --out smoke`. Erzeugt ein Stillleben ohne Menschen und prüft, ob derselbe Seed dasselbe Bild gibt. Ladezeit, Zeit pro Bild und Speicherbedarf festhalten. Falls der Adapter nicht läuft: korrigieren (er ist nur gegen einen Ersatz getestet).
   **Erledigt am 26.11.2026:** Der Adapter lief ohne Korrektur. Messwerte auf der H200 (distilled, 4 Schritte, 1024 × 1024): Download der gepinnten Revision rund 32 s, ohne Token (kein Gating); Laden plus erstes Bild rund 16 s; jedes weitere Bild 0,5 s; Spitze im Grafikspeicher 17,3 GiB belegt bzw. 19,6 GiB reserviert. Das ist für die 20 GB des Hetzner-Servers knapp; dort wird man Teile (etwa den Text-Encoder) auslagern müssen. **Befund:** Ohne weitere Einstellungen lieferte derselbe Seed in neuen Prozessen eines von zwei leicht verschiedenen Bildern (rund 0,3 % der Pixel sichtbar anders). Der Adapter schaltet jetzt den deterministischen Modus von torch ein (`CUBLAS_WORKSPACE_CONFIG=:4096:8`, kein TF32, kein cuDNN-Benchmark) und vermerkt das im Manifest; danach war das Bild in sieben neuen Prozessen bitgleich, ohne Zeitverlust. Bitgleichheit gilt nur für dieselbe Grafikkarte und dieselben Bibliotheksversionen; auf anderer Hardware (z. B. später Hetzner) ist mit leicht anderen Bildern zu rechnen.
3. **Wasserzeichen:** `pip install -e ".[watermark]"`, TrustMark mit echtem Modell prüfen. Kernfrage: Bleibt das Wasserzeichen lesbar, nachdem die Produktpixel zurückkopiert wurden, auch bei großem Produkt? Wenn nicht: der Auftraggeberin die Wahl zwischen kleiner Toleranz im Produktbereich und Verzicht dort vorlegen.
4. **Schwellen des Safety-Gates** an echten erzeugten Bildern einstellen. Bis dahin gilt für jedes echte Bild: provisorisches Gate plus menschliche Prüfung. Keine problematischen Bilder beschaffen oder erzeugen, um die Erkenner zu testen.
5. **Vorgezogen (26.11.2026), teilweise erledigt: Szene um das Produkt.** Ein erstes Test-Shooting mit Kind (Kampagne `test-puppenhaus`, Shooting `wohnzimmer-1`) sah aus wie aufgeklebt; die Auftraggeberin hat nichts freigegeben, die sechs Varianten stehen noch auf „in Prüfung" (sie wurde gefragt, ob sie als abgelehnt eingetragen werden sollen). Verglichen wurden drei Wege: Montage nachträglich überarbeiten, nur Rand und Schatten einpassen, und die ganze Szene um das feststehende Produkt malen lassen. Der dritte ist klar am besten und jetzt eingebaut: Ist die Engine `INPAINT`-fähig, baut die Pipeline eine Leinwand mit dem Produkt am Zielort und eine Maske (Produktkern bleibt, 2 px Rand und alles andere wird gemalt), FLUX malt mit `Flux2KleinInpaintPipeline` (strength 1.0) Raum, Kind, Licht und Schatten darum, danach werden die echten Produktpixel wieder eingesetzt (geprüft: 0 abweichende Kernpixel). Neues optionales Briefing-Feld `product_description` (läuft durch den Wortfilter). Speicher unverändert rund 17 GiB, rund 0,5 s pro Bild. **Bekannte Schwäche:** In etwa 2 von 6 Varianten malt das Modell über dem Produkt ein zusätzliches Dach oder Stockwerk weiter; die menschliche Prüfung fängt das ab, eine automatische Prüfung fehlt. Marqo lag bei diesen Bildern bis 0,14 (Schwelle 0,3). Offen in Punkt 5: Referenzbilder (`image=`) und LoRA-Laden.
   Ursprünglicher Punkt: **Referenzbilder und LoRA im FLUX-Adapter** (diffusers 0.42.1 hat `Flux2KleinPipeline` mit `image=`-Referenzen, `Flux2KleinInpaintPipeline` und LoRA-Laden). Danach die Capabilities des Adapters erweitern; das Register lehnt diese Schritte mit FLUX bisher ab.
6. **Echter LoRA-Trainer** hinter der `Trainer`-Schnittstelle auf FLUX.2 [klein] Base 4B. Den Speicherbedarf messen und festhalten: Für den späteren Hetzner-Server ist wichtig, ob Training und Bilderzeugung mit 20 GB auskommen.
7. Vor dem Ende jeder Sitzung immer committen und pushen und den Stand in Abschnitt 0 notieren. (Auf AWS wird die Instanz nur gestoppt; Modelle bleiben erhalten.)
8. Erst danach und nur mit ihrem OK: erstes Marken-Kind mit dem echten Modell. **Vorher** muss die BFL-Frage angestoßen sein (Abschnitt 5, Punkt 1).
9. Danach Schritt 6 der Architektur (Ähnlichkeitsprüfung mit DINOv2, Markenfarben-Check), dann Review-Oberfläche, Dossier als PDF, Regressionssuite, Betrieb.

## 5. Offene Punkte bei der Auftraggeberin

1. **BFL-Klärung** (vor dem ersten echten Kind): Gelten für selbst betriebenes klein 4B nur Apache 2.0 und die Usage Policy? Erfasst das Upload-Verbot unter 18 auch vollsynthetische Kinder? Sie wollte die E-Mail noch nicht; bei Punkt 8 erneut anbieten.
2. **Thorn** (vor dem ersten Kundenbild): Anfrage beim Vertrieb für die selbst betriebene Variante. Angebot aus externem Review, nicht geprüft.
3. **C2PA:** anerkanntes Zertifikat und Zeitstempel-Dienst vor der ersten Auslieferung.
4. **Anwalt:** Hosting bei AWS (US-Unternehmen, Rechenzentrum in Schweden) vor dem ersten Kundenprojekt bewerten; Hände in Referenzfotos (Kinderhand = Foto eines echten Kindes), § 184b StGB und Risikostufen, Anbieter- oder Betreiberrolle nach EU AI Act, Umgang mit blockierten Bildern (löschen oder aufbewahren).
5. Bria als Alternative nur, falls Kunden Nachweise zur Datenherkunft verlangen.

## 6. Bekannte Schwächen

- Der Wortfilter im Briefing ist grob und lehnt lieber zu viel ab.
- Marqo schlägt bei flächigen Grafiken fälschlich an (bis etwa 0,5), bei Fotos nicht.
- Die Audit-Kette ist eine Datei und wird bei jedem Schreiben ganz geprüft; für den Betrieb ist Postgres mit qualifizierten Zeitstempeln geplant.
- Die 15-%-Grenze im Upload-Gate ist ein Vorschlag ohne Messung; ein kleines Kind von hinten im Hintergrund würde angenommen.
- Korrekturen sind bisher nur durch Wahl einer anderen Variante möglich; das gezielte Ändern eines Bildbereichs fehlt noch.
