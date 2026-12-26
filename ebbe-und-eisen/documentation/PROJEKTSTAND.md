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

## 2. Waffen und Knöpfe

| Element | Regeln | Neue Grafik |
| --- | --- | --- |
| Bolzen, Federfächer, Glutampel, Mühlstein | ✅ | ✅ in Rotfels |
| Harpune, Fangnetz, Donnerfass | ✅ | ⬜ nur alter Zeichenstil |
| Sturmglocke, Maurer (Reparatur) | ✅ | ⬜ nur alter Zeichenstil |
| Fünf Truppenknöpfe: Katapult, Bogen, Reiter, Axt, Schwert | ✅ | ✅ in Rotfels |
| Acht Knöpfe links | – | 🟡 vier von acht |
| Feuerspuren an Pfeilen | ⬜ | ⬜ |

## 3. Szene

| Element | Stand |
| --- | --- |
| Burgen Rot und Blau mit je drei Schadenszuständen | 🟡 fertig gezeichnet, Umriss passt nicht zur Trefferfläche (Abschnitt 4) |
| Einzeln abbrechende Burgteile | ⬜ |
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

- Dicht stehende Truppen werden mit Abstand gezeichnet: Fußtruppen bis 75, Reiter bis 120, Katapulte bis 150 Einheiten hinter der Stelle, an der sie gerechnet werden. Ein Schuss auf eine weit hinten gezeichnete Figur kann deshalb danebengehen, obwohl er im Bild trifft.
- Reiter und Katapulte stehen in den hinteren Reihen, damit sie Fußkämpfer nicht verdecken.
- Pfeile und Steine werden ab Bogenhand und Schale gezeichnet, gerechnet ab dem ursprünglichen Punkt.

### Offene Entscheidung: Burgen

Die ursprünglichen Trefferflächen passen nicht zum Umriss der neuen Burgen: Nur 46 % der roten und 54 % der blauen Burg zählen als Treffer, und ein Teil der Fläche liegt in der Luft (`bilder/burg_trefferflaeche.png`). Möglich sind: Burgen neu zeichnen, sodass sie zur Fläche passen (keine Regeländerung), Flächen an das Bild anpassen (Regeländerung) oder so lassen.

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

1. Prüfung der fünf Truppen und Entscheidung zu den Burgen durch den Auftraggeber. **Vorher beginnt nichts Neues.**
2. Heißluftballon, Luftschiff, rollende Armbrust mit Schütze
3. Fehlende Waffen und Bedienelemente
4. Feuerspuren und Banner
5. Danach zu besprechen: Burgteile, weitere Landschaften, Menüs, Feldzug in neuer Grafik, Balance, Ton
