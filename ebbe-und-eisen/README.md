# Ebbe & Eisen

Mittelalterliches Festungsduell für Windows, Browser und Handy im Querformat. Godot 4.5, GDScript.

Zwei Burgen, eine Holzbrücke, dazwischen das Meer: Geschütz spannen, Truppen rufen, die gegnerische Burg brechen oder ihre Sturmlaterne stehlen.

Was fertig, teilweise fertig und offen ist, steht in [documentation/PROJEKTSTAND.md](documentation/PROJEKTSTAND.md).

## Spielen

- **Zielen:** irgendwo im Bild ziehen und loslassen. Ziehen in Gegenrichtung des Ziels, weiter ziehen heißt stärker schießen. In den Einstellungen gibt es auch „Freihand“ (ohne Vorschau, +15 % Beute) und „Tippen“.
- **Waffen:** Karten unten links oder Tasten 1–9.
- **Truppen:** Karten unten rechts oder Q W E R T Z. Sie kosten Taler; Taler kommen von selbst und durch Abschüsse.
- **Flut:** Die Uhr oben zeigt, wann sie wechselt. Bei Flut waten Fußtruppen langsam, Reiter nicht, und Feuer erlischt.
- **Laterne:** Ist eine Burg auf höchstens die Hälfte beschädigt, können Schwert- und Axtkämpfer die Laterne rauben. Bringst du sie heim, hast du gewonnen.
- **Bernstein** aus gewonnenen Gefechten bezahlt Verbesserungen in der Werkstatt.

Spielarten: Feldzug (12 Gefechte), Sturmflut (endlose Wellen), Freies Gefecht. Drei Schwierigkeitsgrade.

## Bearbeiten und bauen

1. Godot 4.5.1 (Standard) laden, `project.godot` importieren, F5 drücken.
2. Exportvorlagen über *Editor → Exportvorlagen verwalten* laden.
3. *Projekt → Exportieren*: „Windows“ oder „Web“.
4. Für die Browser-Fassung mit eigener Ladeseite danach `python3 tools/web_paket.py`; das Ergebnis liegt in `build/paket`.

Eine echte iPhone-App ist noch nicht eingerichtet. Dafür braucht es einen Mac mit Xcode und einen Apple-Entwicklerzugang.

## Aufbau

| Ordner | Inhalt |
| --- | --- |
| `data/` | Truppen, Waffen, Verbesserungen, Gefechte, Schwierigkeit als JSON |
| `scripts/core/` | Daten, Speicherstand, Ton, Fortschritt |
| `scripts/battle/` | Gefecht, Gegner, Flut, Wellen, Anzeige |
| `scripts/art/` | alle Zeichnungen (im Code gezeichnet, keine Bilddateien) |
| `scripts/ui/` | Menüs |
| `tests/` | Prüfungen, Probegefechte, Bildschirmfotos |

## Prüfen

```
godot --headless --path . res://tests/tests.tscn
godot --headless --path . res://tests/tests.tscn -- balance rau
tools/regelvergleich.sh godot   # Kampfregeln gegen die erste Fassung, jeder Rechenschritt
godot --headless --path . res://tests/spiel.tscn -- masse 0 4   # automatischer Spieler, Teil 0 von 4
godot --headless --path . res://tests/leistung.tscn -- katapult   # ohne Zusatz: Bilder je Sekunde, Teil für Teil
godot --fixed-fps 60 --path . res://tests/bild.tscn -- <datei.png>   # ruhiges Standbild für Bildvergleiche
godot --headless --path . res://tests/trefferflaechen.tscn -- 0   # Schüsse gegen das Burgbild, Bauzustand 0
godot --fixed-fps 60 --path . res://tests/trefferflaechen.tscn -- bilder <ordner>
godot --fixed-fps 60 --path . res://tests/spiel.tscn -- waffen <ordner>   # jede Fähigkeit im Bild; ende: Burgeinsturz
godot --fixed-fps 30 --write-movie film.avi --path . res://tests/spiel.tscn -- film 3
godot --path . res://tests/photos.tscn -- <zielordner>
```

## Rechte

Name, Welt, Figuren, Gefechte, Klänge und Musik sind eigens für dieses Spiel entstanden. Die Schriften stehen unter der SIL Open Font License (`assets/fonts/`).

## Neue Grafik (Testszene „Rotfels“)

Im Hauptmenü „Neue Grafik testen“. Die Umgebung `rotfels` in `data/environments.json` hat `"hd": true`; alle anderen Gefechte zeigen noch den alten Zeichenstil.

- Bilder: `assets/hd/`, jedes Element ist eine eigene Datei (Burg je Seite und Schadenszustand, Klippe, Brücke, Berge, Himmel, Wolke, Truppenbögen, Geschosse, Knopfringe). Eine Datei gleicher Größe ersetzen genügt zum Austauschen.
- **Aktueller Stand:** Truppen `tools/figuren_paket.py`, Hintergrund, Burgen, Balliste und Knöpfe `tools/szene_paket.py assets/hd`, Werkstatt `tools/werkstatt.py assets/hd`; Vorlagen in `tools/vorlagen/paket`. Braucht numpy, opencv und pillow. Die folgenden Blender-Skripte gehören zur vorigen Fassung, aus ihr stammen noch Geschosse, Holzgerüst, Ruine und Wasser.
- Erzeugung: `tools/blender/` (Python-Modul `bpy`): `burg.py`, `landschaft.py`, `himmel.py`, `geraet.py`, `krieger.py`, `pferd.py`, `katapult.py`; `bogen.py` packt Truppenbilder, `packen.py` übernimmt Geräte. Die Knopfleiste zeichnet `tools/knoepfe.py`, die Deckung von Burgbild und Trefferfläche misst `tools/burg_messen.py`.
- Darstellung: `scripts/art/hd_art.gd`, `scripts/art/hd_backdrop.gd`, `scripts/battle/hd_hud.gd`.
- Vergleichsbilder: `godot --fixed-fps 60 --path . res://tests/szene.tscn -- <ordner>`
- Der dritte runde Knopf oben links schaltet nur zum Testen die Schadenszustände durch.
- Schrift Cinzel: SIL Open Font License, siehe `assets/fonts/LIZENZ_Cinzel_OFL.txt`.
- Fußtruppen: `tools/blender/krieger.py <schwert|bogen|axt|reiter> <team> <variante> <ordner>` rendert die Einzelbilder, `tools/blender/bogen.py` packt sie dicht und schreibt die Lage nach `data/figuren.json`, danach verkleinert `tools/verkleinern.py` die Bögen. Jede Seite hat drei Aussehen je Truppe.
- Schwertkämpfer: 62 Bilder je Aussehen (Stehen 10, Laufen 16, Angriff 16, Treffer 6, Tod 14). Aufteilung: `ANIM` in `scripts/art/hd_art.gd`; der Schaden fällt auf die Mitte des Angriffs.
- Bogenschütze (70 Bilder), Axtkämpfer (66) und Reiter (62, Pferd in `tools/blender/pferd.py`) nutzen denselben Aufbau. Knopfreihenfolge: `UNITS`; Truppen ohne fertige Bilder blendet `HdArt.units()` aus.
- Katapult: `tools/blender/katapult.py`, 68 Bilder je Seite, Räder als eigene Ebene (`catapult_frame` in `scripts/art/hd_art.gd`). Reiter und Katapult werden mit 90 statt 105 Bildpunkten je Meter gerendert (`ZOOM`).
- Reihenordnung (nur Szenen mit `"hd": true`): drei Reihen in der Tiefe mit festem Mindestabstand. Reine Darstellung: `lead` in `scripts/battle/unit.gd` hält die Stelle nach den Regeln fest, mit ihr rechnen Reichweite und Angriff.
- Kontrollbilder einer Truppe: `godot --fixed-fps 60 --path . res://tests/kontrolle.tscn -- <ordner> schwert`; mit `schlacht` statt der Truppe laufen echte Gefechte mit Kauf über die Knöpfe (`schlacht 6 7`: Bilder aus Gefecht 6), mit `alle` treten beide Armeen vollständig an.
