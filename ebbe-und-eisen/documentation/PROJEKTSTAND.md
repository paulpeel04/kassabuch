# Projektstand „Ebbe & Eisen“

Stand: 26. Dezember 2026. ✅ fertig · 🟡 teilweise · ⬜ offen

„Fertig“ heißt: im laufenden Spiel, mit Prüfung oder Bild belegt. Die neue Grafik gibt es bisher nur in der Testszene **Rotfels**. Feldzug, Sturmflut und die übrigen Landschaften laufen mit denselben Regeln noch im alten Zeichenstil.

## 1. Truppen in der neuen Grafik

| Truppe | Stand | Aussehen je Seite | Bilder je Aussehen | Animationen |
| --- | --- | --- | --- | --- |
| Katapult | ✅ | 1 | 68 | Fahren (Räder eigene Ebene), Schuss, Spannen, Laden, Zerstörung |
| Bogenschütze | ✅ | 3 | 70 | Stehen, Gehen, Schuss, Treffer, Tod |
| Reiter | ✅ | 3 | 62 | Stehen, Galopp, Lanzenstoß, Treffer, Sturz |
| Axtkämpfer | ✅ | 3 | 66 | Stehen, Gehen, Hieb, Treffer, Tod |
| Schwertkämpfer | ✅ | 3 | 62 | Stehen, Gehen, Hieb, Treffer, Tod |
| Drachenreiter | 🟡 | – | – | vollständig spielbar, aber nur im alten Zeichenstil; in Rotfels nicht wählbar |

Noch nicht vorhanden: ⬜ Heißluftballon, ⬜ Luftschiff, ⬜ rollende Armbrust mit Schütze.

Qualitätskontrolle der fünf Truppen (Darstellung, keine Regeländerung):

| Schwäche | Lösung |
| --- | --- |
| Pferde verdecken Fußtruppen | Fußtruppen gehen in den vorderen Reihen am Pferd vorbei, das Pferd tritt etwas zurück |
| Lebensbalken vor Köpfen | Balken weichen allen Köpfen und einander aus und gleiten auf ihren Platz |
| Uneinheitliche Größen | Unterschied zwischen vorderster und hinterster Reihe von 11 % auf etwa 2 % gesenkt |
| Ruckartige Übergänge | jede Bewegung blendet in die nächste über; kurze Stopper lösen keinen Bewegungswechsel mehr aus |
| Hintere Figuren schwebten über der Brückenkante | Fahrbahn der Brücke im Modell tiefer, alle Reihen stehen auf dem Pflaster |

## 2. Knopfleiste und Fähigkeiten in Rotfels

Aufbau nach der Bildvorlage des Auftraggebers: 13 gleich große Knöpfe in gleichem Abstand über die ganze Breite, zwischen Fähigkeiten und Truppen zwei Plätze frei. Ringe und Sinnbilder sind eigene Zeichnungen (`tools/knoepfe.py`). Das gewählte Geschoss ist golden, beim Nachladen wächst der goldene Ring im Uhrzeigersinn. Die kleine Zahl an den Truppen ist der Preis; Name und Preis einer Fähigkeit erscheinen beim Antippen.

| Platz | Name im Spiel | Name in den Regeln | Werte |
| --- | --- | --- | --- |
| 1 | Bolzen | Bolzen | unverändert |
| 2 | Speer | Harpune | unverändert |
| 3 | Brandpfeil | **neu** | eigene Festlegung: Schaden 14, Burg 6, Feuer 9 je Sekunde, 3 Sekunden, Nachladen 2,4, Preis 14 |
| 4 | Federfächer | Federfächer | unverändert (fünf Pfeile) |
| 5 | Glutampel | Glutampel | unverändert, im Flug drei Töpfe mit einem gemeinsamen Aufprall |
| 6 | Felsbrocken | Mühlstein | unverändert, rollt weiter |
| 7 | Bombe | Donnerfass | unverändert |
| 8 | Maurer (Reparatur) | Maurer | unverändert, 18 % |
| 10–14 | Katapult, Bogen, Reiter, Axt, Schwert | | unverändert |

Der Computergegner benutzt weiter nur Bolzen, Federfächer und Glutampel. Fangnetz und Sturmglocke gibt es unverändert in den anderen Spielarten; in Rotfels steht das Wasser still, die Glocke hätte dort keine Wirkung.

## 3. Szene

| Element | Stand |
| --- | --- |
| Burgen Rot und Blau mit je drei Schadenszuständen, auf die Trefferflächen gezeichnet | ✅ |
| Einsturz am Ende: Gerüst, Palas, Tor und Bergfried fallen nacheinander, Ruine bleibt | ✅ |
| Einzeln abbrechende Burgteile während des Gefechts | ⬜ |
| Feuerspur am Brandpfeil | ✅ |
| Feuerspuren an weiteren Geschossen | ⬜ |
| Brücke, Felsen, Berge, stehender Himmel, stilles Wasser | ✅ |
| Hängende Banner | ⬜ |
| Lebensanzeigen ohne Überdeckung | ✅ |
| Weitere Landschaften in neuer Grafik | ⬜ (sechs im alten Stil) |

## 4. Spielmechanik (unverändert erhalten)

| Mechanik | Stand |
| --- | --- |
| Zielen, Wind, Flugbahnen, Abklingzeiten, Taler | ✅ |
| Ebbe und Flut, Sturmlaterne, Sturmglocke | ✅ |
| Feldzug (12 Gefechte), Sturmflut, Freies Gefecht | ✅ |
| Werkstatt mit Verbesserungen, Speicherstand, drei Schwierigkeitsgrade | ✅ |
| Truppenwerte und Preise | ✅ seit Beginn der Grafikarbeit nicht geändert |

### Regelvergleich alt gegen neu

„Alt“ ist die erste spielbare Fassung dieses Projekts (Stand `f14dc7d`), nicht das Spiel Medieval HD; dessen Rechenwerte sind nicht zugänglich. Beide Fassungen spielen dieselben Gefechte, verglichen wird der vollständige Zustand nach jedem Rechenschritt.

| Vergleich | Gefechte | Abweichungen |
| --- | --- | --- |
| Alle fünf Truppen in Gruppen zu 1, 2, 3, 5 und 8, gegen Schwertkämpfer, Bogenschützen und Burg | 75 | 0 |
| Explosionen und Geschosse, sieben Waffen | 175 | 0 |
| Ganze Gefechte mit Computergegner, Wind, Ebbe und Flut | 5 | 0 |

Wiederholen: `tools/regelvergleich.sh <godot>` (knapp eine Minute). Regeln stehen in `scripts/battle/unit.gd`, die Darstellung allein in `scripts/battle/unit_view.gd`.

Frühere, inzwischen zurückgenommene Abweichungen der neuen Grafik: weniger gleichzeitig kämpfende Truppen, verzögerter erster Schlag, zu Ende geführter Hieb, weniger Treffer durch Explosionen, anderer Abschusspunkt von Pfeilen und Katapultsteinen, andere Trefferflächen der Burgen.

### Was nur die Darstellung betrifft

- Dicht stehende Truppen werden mit Abstand gezeichnet: Fußtruppen bis 75, Reiter bis 100, Katapulte bis 150 Einheiten hinter der Stelle, an der sie gerechnet werden. Ein Schuss auf eine weit hinten gezeichnete Figur kann deshalb danebengehen, obwohl er im Bild trifft.
- Reiter und Katapulte stehen in den hinteren Reihen, damit sie Fußkämpfer nicht verdecken.
- Pfeile und Steine werden ab Bogenhand und Schale gezeichnet, gerechnet ab dem ursprünglichen Punkt.

### Burgen und Trefferflächen (Entscheidung A, umgesetzt)

Trefferflächen und Schadensberechnung sind unverändert, die Burgen wurden neu auf die Flächen gezeichnet. Beide Seiten haben dieselbe Geometrie, nur Stein, Dach und Wappen unterscheiden sich.

| Messung | Alte Burgen | Neue Burgen |
| --- | --- | --- |
| Anteil des Burgbildes, der als Treffer zählt (neu: Mauerwerk ohne Holzgerüst) | rot 46 %, blau 54 % | über 99 % |
| Trefferfläche vom Bild gefüllt | nicht gemessen | 99,0–99,3 % |
| Schüsse sichtbar durch Mauerwerk (29.214 je Bauzustand) | 9.677 (33 %) | 0 |

Unter der Geschützplattform liegt keine Trefferfläche. Dort steht deshalb ein offenes Holzgerüst, durch das Geschosse sichtbar hindurchfliegen können. Prüfansicht im Spiel: Pause → „Trefferflächen zeigen“ oder F3 (`bilder/burg_trefferflaeche.png`).

### Offene Entscheidung: Sturmflut

Der automatische Spieler hat einen Fehler in den ursprünglichen Regeln gefunden: In der Sturmflut gibt es keine gegnerische Burg, siegreiche eigene Truppen laufen deshalb rechts aus dem Feld und kommen nicht zurück (115 Truppen in fünf Probegefechten zu je fünf Minuten). Vorschlag: Sie halten am rechten Rand. Das wäre eine Regeländerung und ist nicht umgesetzt.

### Automatischer Spieler

`tests/spiel.tscn` spielt 37 ganze Gefechte in allen Spielarten (20 in Rotfels, 12 im Feldzug, 5 Sturmfluten), kauft Truppen, wechselt Waffen und zielt mit Streuung. Geprüft werden bei jedem Rechenschritt Regeln und Bild. Zuletzt: kein Programmfehler, kein Balken vor einem Kopf, keine übereinanderliegenden Balken, sieben einzelne sehr kurze Bewegungswechsel. Eine zweite Art spielt ein Gefecht vom Menü bis zum Ergebnis nur über Tippen und Ziehen.

Dabei gefunden und behoben: Einsturz lag vor der Klippe, Truppen schwebten hinter der Brückenkante, „Rabenklippe“ statt „Rotfels“ im Siegfenster, übereinanderliegende Zahlen bei schnellen Treffern.

## 5. Menüs, Ton, Plattformen

| Element | Stand |
| --- | --- |
| Menüs und Werkstatt | 🟡 spielbar, noch im alten Stil |
| Klänge und Musik | 🟡 vorhanden, noch nicht auf die neuen Animationen abgestimmt |
| Browserfassung | ✅ gebaut und mit Berührungssteuerung im Prüfrechner gespielt |
| Windows-Fassung | 🟡 gebaut, noch nie auf einem Windows-Rechner gestartet |
| iPhone | ⬜ nicht auf einem echten Gerät geprüft, keine App |
| Spielbalance nach der Grafikumstellung | ⬜ nicht neu ausgewertet |

## 6. Reihenfolge

1. Abnahme von Burgen, Truppen und Knopfleiste durch den Auftraggeber
2. Heißluftballon, Luftschiff, rollende Armbrust mit Schütze (Werte sind noch festzulegen)
3. Weitere Feuerspuren und hängende Banner
4. Danach zu besprechen: abbrechende Burgteile, weitere Landschaften, Menüs, Feldzug in neuer Grafik, Balance, Ton
