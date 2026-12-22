# Welches Verfahren wann? Mehrere Regeln bauen, ausrechnen, die beste nehmen

Man sieht den Zustand der Welt nicht, sondern bekommt nur unzuverlässige Meldungen. Dafür gibt es viele Verfahren: auf den **Belief** (die Wahrscheinlichkeit jedes Zustands) rechnen, nur die letzten Meldungen ansehen, Abkürzungen nehmen, lernen. Welches nimmt man?

**[→ Demo live ausprobieren](https://sebastianhanisch-pomdp-verfahrenswahl-demo.streamlit.app/)** · [GitHub](https://github.com/sebastianhanisch-net/pomdp-verfahrenswahl-demo)

*Die Live-Adresse gilt erst nach dem Deploy der App; bis dahin führt sie ins Leere.*

Teil der Reihe „Teilbeobachtbare Entscheidungen“: [Reicht die letzte Meldung?](https://github.com/sebastianhanisch-net/verdeckter-zustand-demo), [Wie sicher muss man sein?](https://github.com/sebastianhanisch-net/belief-demo), [Was ist ein Belief wert?](https://github.com/sebastianhanisch-net/belief-wertfunktion-demo), [Abkürzungen beim Entscheiden unter Unsicherheit](https://github.com/sebastianhanisch-net/punktbasiert-demo), [Wie weit zurück?](https://github.com/sebastianhanisch-net/gedaechtnis-fenster-demo) und [Lernen, ohne alles zu sehen](https://github.com/sebastianhanisch-net/pomdp-lernen-demo).

## Was man sieht

1. **Der Wegweiser:** zwei Fragen (Kennst du das Modell? Darf die Regel sich mehr merken als die letzten Schritte?) führen durch einen Entscheidungsbaum; an jedem Ende steht der Beleg mit seiner Voraussetzung und der Verweis auf die passende Demo der Reihe.
2. **Jede Regel ausgerechnet:** sechs vorbereitete Aufgaben, ein Balken je Regel, dazu die Linien „ohne Beobachtung“, „höchstens erreichbar“ und, wo bekannt, „Optimum“.
3. **Wann geht es exakt?** Eine gespeicherte Messung, bei welchen Größen der exakte Löser innerhalb einer Zeit- und Größengrenze fertig wurde.

## Kernaussage

**Mit bekanntem Modell muss man die Regel nicht raten, solange sich die Regeln ausrechnen lassen: mehrere billige Regeln bauen, jede ausrechnen, die beste nehmen.** Eine punktbasierte obere Schranke zeigt dann auf kleinen Aufgaben oft, dass wenig fehlt. Auf den großen Aufgaben hier tut sie das nicht.

Voraussetzungen:

* „Verfehlter Anteil“ g ist der Abstand einer Regel zum Optimum, geteilt durch den Abstand zwischen Optimum und bester Regel ohne jede Beobachtung. 0 ist optimal, 1 so schlecht wie ohne Beobachtung.
* Gegen das Optimum ist die Auswahl nur auf 104 exakt lösbaren kleinen Aufgaben geprüft (48 davon Tiger). Die bessere von QMDP und PBVI 50 erreicht dort g ≤ 0,01 in 103 Aufgaben mit Punktmenge 1 und in 104 mit Punktmenge 101.
* „Oft“ heißt: Die Klammer zwischen bester Regel und Punktschranke ist in 80 von 104 kleinen Aufgaben höchstens 0,1 breit, auf den 13 großen in keiner.
* Die Regeln müssen sich ausrechnen lassen. Auf den großen Aufgaben gelingt das nicht immer: beim Gang mit 8 Zellen und Ziel in der Mitte für keine Regel auf dem Belief, beim Gang mit 20 Zellen und Sensor 0,7 für PBVI 100 nur mit Punktmenge 101 (bei 0,9 nicht für Most-likely-State).

## Zahlen

Dauerbetrieb, jeder spätere Schritt zählt 0,95-mal so viel, Start ohne Vorwissen. „Beste gebaute Regel“ unter den exakt ausgerechneten Regeln; Schwellenregeln wie in der [zweiten Demo der Reihe](https://github.com/sebastianhanisch-net/belief-demo) sind nicht dabei.

### Die sechs Aufgaben der App

| Aufgabe | ohne Beobachtung | beste gebaute Regel | wer | Optimum | Punktschranke | Klammerbreite | FIB | QMDP-Schranke |
|---|---|---|---|---|---|---|---|---|
| Tiger, Hörgüte 0,85, Hören kostet 1 | −20,00 | 19,37 | 7 Regeln gleichauf, darunter QMDP und PBVI 50 (Menge 1) | 19,37 | 19,37 | 0,00 | 87,18 | 189,00 |
| Tiger, Hörgüte 0,85, Hören kostet 10 | −200,00 | −114,48 | PBVI 50 (alle drei Punktmengen) | −114,48 | −114,48 | 0,00 | −5,13 | 180,00 |
| Gang mit 4 Zellen, Ziel an der Wand, Sensor 0,9 | 17,73 | 34,06 | PBVI 50 (alle drei Punktmengen) | 34,06 | 36,19 | 0,12 | 48,86 | 59,32 |
| Gang mit 4 Zellen, Sensor 0,7, Fehlablieferung −100 | 14,11 | 16,89 | PBVI 50 (Menge 101) | 16,89 | 21,54 | 0,63 | 36,70 | 59,32 |
| Gang mit 12 Zellen, Ziel an der Wand, Sensor 0,7 | −9,54 | −6,47 | QMDP und PBVI 100 (Menge 101) | nicht bekannt | −0,84 | 0,65 | 4,18 | 7,98 |
| Gang mit 8 Zellen, Ziel in der Mitte, Sensor 0,9 | −19,86 | −19,86 | ohne Beobachtung | nicht bekannt | 7,49 | 1,00 | 14,18 | 42,69 |

* **Ein Belief-Verfahren braucht mehr als eine Punktmenge.** Beim Gang mit 4 Zellen und Fehlablieferung −100 bringt PBVI 50 je nach Punktmenge 15,77, 16,89 oder 9,62 (QMDP 16,50); die Aktion des besten Vektors ergibt bei zwei Punktmengen −20,00. Beim Gang mit 12 Zellen bringt PBVI 100 −7,12, −6,47 oder −10,88 (QMDP −6,54), gerechnet mit Belief-Raster 0,01.
* **Beim Gang mit 8 Zellen und Ziel in der Mitte** lässt sich keine Regel auf dem Belief ausrechnen (zu viele Belief-Zustände); die gefundenen Fensterregeln (die aus zwei Paaren nur gesucht) sind ausrechenbar und bringen alle −20,00, also weniger als ohne Beobachtung.

### Auf 104 kleinen Aufgaben gegen das Optimum

Anzahl der Aufgaben mit g ≤ 0,01 je Regel; in Klammern, wie oft die Regel schlechter war als ohne Beobachtung.

| Regel | Tiger (48) | Gang, Ziel an der Wand (26) | Gang, Ziel in der Mitte (10) | Zufallsaufgaben (20) | alle (104) |
|---|---|---|---|---|---|
| QMDP | 21 | 18 (1) | 3 | 13 | 55 (1) |
| Most-likely-State | 0 (42) | 0 (14) | 0 (6) | 1 (3) | 1 (65) |
| PBVI 5 (Menge 1) | 40 | 15 (7) | 9 | 18 | 82 (7) |
| PBVI 20 (Menge 1) | 48 | 22 (2) | 8 | 20 | 98 (2) |
| PBVI 50 (Menge 1) | 48 | 25 | 10 | 20 | 103 |
| PBVI 50 (Menge 101) | 48 | 26 | 10 | 20 | 104 |
| Fenster: letzte 3 Meldungen | 0 | 0 (14) | 0 | 5 | 5 (14) |
| Fenster: letzte 2 Paare (Aktion, Meldung) | 26 | 7 (3) | 5 | 16 | 54 (3) |

Das Fenster aus zwei Paaren wurde in 104 von 104 Aufgaben nur gesucht (lokale Suche), das aus drei Meldungen in 8; ein besseres kann existieren, und die 54 von 104 hängen an dieser Suche.

Die Einmal-Regel (nur Tiger) kommt auf 12 von 48 und ist in 22 schlechter als ohne Beobachtung.

| gebaute Menge (immer mit „ohne Beobachtung“) | g ≤ 0,01 | größtes g |
|---|---|---|
| nur QMDP | 55 von 104 | 1,00 |
| nur Fensterregeln | 54 von 104 | 1,00 |
| QMDP und PBVI 50 (Menge 1) | 103 von 104 | 0,14 |
| PBVI 50 allein (Menge 1) | 103 von 104 | 0,40 |
| PBVI 50 allein (Menge 101) | 104 von 104 | 0,00 |

Welche Punktmenge die gute ist, weiß man vorher nicht. Die eine Aufgabe, an der Menge 1 scheitert, ist der Gang mit 4 Zellen, Sensor 0,7, Fehlablieferung −100.

### Was die Grenzen ohne Optimum sagen

Median der Klammerbreite und Zahl der Aufgaben mit Breite höchstens 0,1:

| Familie | QMDP-Schranke | FIB | Punktschranke |
|---|---|---|---|
| Tiger | 0,767; 0 von 48 | 0,520; 6 von 48 | 0,000; 48 von 48 |
| Gang, Ziel an der Wand | 0,630; 0 von 26 | 0,469; 0 von 26 | 0,046; 15 von 26 |
| Gang, Ziel in der Mitte | 0,640; 0 von 10 | 0,263; 0 von 10 | 0,094; 6 von 10 |
| Zufallsaufgaben | 0,701; 0 von 20 | 0,274; 6 von 20 | 0,077; 11 von 20 |
| alle | 0,729; 0 von 104 | 0,425; 12 von 104 | 0,000; 80 von 104 |

Die QMDP- und die FIB-Schranke sagen ohne Optimum wenig. Auf 23 der 103 Aufgaben mit g ≤ 0,01 ist die Klammer mit der Punktschranke trotzdem breiter als 0,1: Eine breite Klammer heißt nicht, dass die Regel schlecht ist.

### Große Aufgaben

Hier mit QMDP, Most-likely-State und PBVI 100 (Punktmengen 1, 101 und 2), ohne Fensterregeln.

| Aufgabe | ohne Beobachtung | beste gebaute | FIB | Punktschranke | Breite FIB | Breite Punkt |
|---|---|---|---|---|---|---|
| Gang 8 Zellen, Ziel an der Wand, Sensor 0,9 | −2,29 | 9,88 | 19,02 | 11,35 | 0,43 | 0,11 |
| Gang 8 Zellen, Ziel an der Wand, Sensor 0,7 | −2,29 | 0,81 | 15,47 | 7,16 | 0,83 | 0,67 |
| Gang 12 Zellen, Ziel an der Wand, Sensor 0,9 | −9,54 | 0,13 | 6,43 | 2,61 | 0,39 | 0,20 |
| Gang 12 Zellen, Ziel an der Wand, Sensor 0,7 | −9,54 | −6,47 | 4,18 | −0,84 | 0,78 | 0,65 |
| Gang 8 Zellen, Ziel in der Mitte, Sensor 0,9 | −19,86 | −19,86 | 14,18 | 7,49 | 1,00 | 1,00 |
| Gang 20 Zellen, Ziel an der Wand, Sensor 0,9 | −15,03 | −7,89 | −4,54 | −6,04 | 0,32 | 0,21 |
| Gang 20 Zellen, Ziel an der Wand, Sensor 0,7 | −15,03 | −12,53 | −5,58 | −7,79 | 0,74 | 0,65 |
| Zufallsaufgabe, 12 Zustände, 4 Meldungen | 4,32 | 4,76 | 5,38 | 5,02 | 0,59 | 0,38 |
| Zufallsaufgabe, 25 Zustände, 4 Meldungen | 2,04 | 3,33 | 4,14 | 3,67 | 0,39 | 0,21 |
| Zufallsaufgabe, 50 Zustände, 4 Meldungen | 0,81 | 1,76 | 2,36 | 2,03 | 0,38 | 0,22 |
| Zufallsaufgabe, 50 Zustände, 2 Meldungen | 2,21 | 2,21 | 2,48 | 2,21 | 1,00 | 1,00 |
| Zufallsaufgabe, 12 Zustände, 2 Meldungen | 5,73 | 5,86 | 6,93 | 6,00 | 0,89 | 0,52 |
| Zufallsaufgabe, 25 Zustände, 2 Meldungen | 4,99 | 4,99 | 5,16 | 4,99 | 1,00 | 1,00 |

* Außer bei den beiden Aufgaben mit bekanntem Optimum (Zufall, 12 und 25 Zustände, 2 Meldungen) ist offen, ob die Regeln oder die Schranke zurückliegen. Bei 25 und 50 Zuständen mit 2 Meldungen liegen beste Regel und Punktschranke weniger als 0,01 auseinander, obwohl die Breite 1,00 ist.
* Bei den Zufallsaufgaben mit 2 Meldungen und 12 bzw. 25 Zuständen ist das Optimum bekannt und liegt fast oder ganz auf dem Wert ohne Beobachtung: Hinsehen bringt dort wenig bis nichts, obwohl die Breite groß ist (Zähler und Nenner sind dann beide klein). Bei 50 Zuständen und 2 Meldungen ist das Optimum unbekannt; die Punktschranke liegt nur wenig über der besten Regel.

## Wie gemessen wird

* **Welten:** Tiger (hören kostet etwas und meldet richtig mit der Hörgüte; richtige Tür +10, falsche −100, danach liegt er neu) und Lagerroboter im Gang: fahren kostet 1 und misslingt mit Wahrscheinlichkeit 0,1, dann bleibt der Roboter stehen; abliefern am Ziel +10, danach beginnt der nächste Auftrag in einer zufälligen Zelle; anderswo kostet es den Preis der Fehlablieferung. Dazu kleine Zufallsaufgaben mit 3 Aktionen.
* **Kern:** gemeinsame Dateien `rw_pomdp.py` und `rw_rng.py` der Reihe (unverändert). Optimum mit Geraden über dem Belief (Fehlerschranke 0,0001), jede Regel als endlicher Regler ausgerechnet (bis 30 000 Belief-Zustände; sonst Simulation mit 1000 Läufen zu 150 Schritten und Standardfehler, die an der Wahl nicht teilnimmt).
* **Regeln:** ohne Beobachtung, QMDP, Most-likely-State, Einmal-Regel (nur Tiger), PBVI mit 50 Punkten (kleine Aufgaben) bzw. 100 Punkten (große), jeweils mit Vorausschau und mit der Aktion des besten Vektors, Punktmengen mit Zufalls-Seed 1, 101 und 2 (in der Studie 1 und 101, dort auch mit 5 und 20 Punkten); Fensterregeln mit 1 bis 3 Meldungen und 1 bis 2 Paaren (Aktion, Meldung). Längere Fenster werden nur gesucht: das aus zwei Paaren in allen 104 Aufgaben der Studie, ein besseres kann existieren.
* **Studie:** 157 kleine Aufgaben gerechnet, davon 104 innerhalb der Zeit- und Größengrenze exakt gelöst (Zeitgrenzen: Tiger 20 s, Gang 8 s, Zufallsaufgaben 3 s) und mit genügend großem Abstand zwischen Optimum und „ohne Beobachtung“, ab dem g angegeben wird (mehr als 1, bei Zufallsaufgaben mehr als 0,1); 40 nicht fertig, 13 mit zu kleinem Abstand. Zahlen zu g stammen also nur von den lösbaren Aufgaben, eher von den leichten.
* **Obere Schranken:** QMDP-Schranke, FIB (Fast Informed Bound) und die Punktschranke (Sägezahn-Interpolation mit Backups an ausgewählten Beliefs, Ecken aus der FIB). Satz: g ≤ Klammerbreite = (obere − untere Grenze) / (obere Grenze − ohne Beobachtung). Beweis im Fachteil der App.
* **Gleichstände:** „Beste gebaute Regel“ nennt alle Regeln, die höchstens 0,001 zurückliegen (bei grobem Belief-Raster höchstens 0,1). Ein grobes Raster ändert die Regel selbst und damit ihren Wert; Werte bei Raster 0,01 sind die des gerundeten Reglers.
* **Rechenzeit** (ein fremd belasteter Rechner, Prozessorsekunden): über die 104 Aufgaben exakt lösen zusammen 89 s, QMDP und PBVI 50 (Menge 1) bauen und ausrechnen zusammen 80 s; exakt war in 69 Aufgaben schneller, ohne die Tiger-Aufgaben in 21 von 56. Die oberen Schranken (QMDP, FIB, Punktschranke) kosten zusammen auf den kleinen Aufgaben im Median 1,1 s, höchstens 4,8 s. Erst sie sagen, wie viel fehlt: Mit ihnen kosten die Regeln auf diesen kleinen Aufgaben mehr als das exakte Lösen (198 s gegen 89 s; exakt war in 94 von 104 schneller). Der Weg ist für Aufgaben gedacht, bei denen exakt nicht fertig wird; dort gibt es keinen Vergleich mit dem Optimum. Die App rechnet nur die Tiger-Handinstanz live; alles andere ist vorgerechnet (`daten/`).

## Von Hand mitrechnen (Tiger, Hörgüte 0,85, Hören kostet 1)

* Ohne Beobachtung: nur hören, −1 / (1 − 0,95) = −20. Zustand bekannt: 10 / 0,05 = 200.
* QMDP-Schranke: hören −1 + 0,95·200 = 189, öffnen (10 − 100)/2 + 0,95·200 = 145, also 189.
* FIB: x ist der Wert des Hör-Vektors; x = −1 + 0,95·(10 + 0,95·x), also x = 3400/39 ≈ 87,18.
* Vier Kandidaten: ohne Beobachtung −20; QMDP (öffnet bei Vorsprung 2, weil P(falsch) = 9/298 < 1/10) 4063900/209789 ≈ 19,37; Most-likely-State −900; Einmal-Regel −2870/39 ≈ −73,59.
* Klammer mit FIB: (87,18 − 19,37) / (87,18 + 20) = 0,63; mit der QMDP-Schranke 0,81. Mit der Punktschranke ist sie null bis auf die Rechengenauigkeit.

## Grenzen

* Dauerbetrieb mit 0,95 je Schritt, Start ohne Vorwissen. Drei Aufgabenfamilien (Tiger, Gang, kleine Zufallsaufgaben); keine Aussage über andere.
* Die Punktschranke ist eine eigene, einfache Umsetzung ohne Suche (kein HSVI, kein SARSOP) und hängt an der Wahl ihrer Punkte.
* PBVI hängt an Punktzahl und Punktmenge; eine einzelne Punktmenge ist kein Befund.
* Das Fenster aus zwei Paaren ist immer nur gesucht, das aus drei Meldungen teils; ein besseres Fenster kann existieren.
* „Nicht gelöst“ (Reiter 3) gilt für diesen Löser und seine Zeit- und Größengrenze (mehr als 120 000 Kandidaten-Geraden in einem Schritt); daraus folgt nicht, ab welcher Größe es nicht geht. Bei 5 Zellen q = 0,7 sowie 6 Zellen q = 0,7 und 0,8 griff die Größengrenze, bei den übrigen nicht gelösten Feldern des Gang-Rasters war die Zeit überschritten; bei den größeren Gängen und den Zufallsaufgaben ist der Grund nicht geprüft.
* Das Modell ist bekannt und richtig. Falsch geschätztes Modell, Funktionsnäherung und Online-Suche zur Laufzeit sind nicht gemessen.

## Quellen

* Papadimitriou und Tsitsiklis 1987, The Complexity of Markov Decision Processes (nur Suchtreffer gesehen): https://pubsonline.informs.org/doi/fpi/10.1287/moor.12.3.441
* Madani, Hanks und Condon 2003 (Kurzfassung der Vorfassung gelesen): https://mlanthology.org/aaai/1999/madani1999aaai-undecidability
* Hauskrecht 2000, Value-Function Approximations for Partially Observable Markov Decision Processes (nur Kurzfassung gelesen; FIB ist aus eigenem Verständnis umgesetzt und an Handzahlen geprüft): https://arxiv.org/abs/1106.0234
* Smith und Simmons 2004 (HSVI) und Kurniawati, Hsu und Lee 2008 (SARSOP): nur als Verweis auf stärkere Löser, nicht umgesetzt, nicht gemessen: https://arxiv.org/abs/1207.4166 und https://roboticsproceedings.org/rss04/p9.html

Vor dem Zitieren am Original prüfen.

## Neu rechnen

```
python pov_vorrechnen.py aufgaben   # die sechs Aufgaben der App
python pov_vorrechnen.py studie     # die 104 kleinen Aufgaben
python pov_vorrechnen.py gross      # die großen Aufgaben
python pov_vorrechnen.py zusammen   # schreibt daten/
python tools/readme_tabellen.py     # Tabellen dieser README
```

Die Läufe sind fortsetzbar (Zwischenstände in `teile/`). Die Messung aus Reiter 3 (`daten/raster.json`) ist gespeichert; `python pov_vorrechnen.py raster` rechnet das Gang-Raster (3 bis 6 Zellen, mit Abbruchgrund) und die Zufallsfelder nach, nicht die größeren Gänge; bei 12 Zuständen und 4 Meldungen mit 10 statt 1 Aufgabe (dauert lange, Ergebnis in `daten/raster_neu.json`, maschinenabhängig).

## Tests

```
pip install -r requirements-dev.txt
pytest tests/
```

172 Tests: Handzahlen in Brüchen, unabhängige Gegenrechnungen (eigene FIB-Schleifen, Wertiteration auf einem Belief-Gitter, eigene Reglerbewertung, Aufzählung aller Fensterregeln), Eigenschaften der vorgerechneten Werte, Nachrechnen kleiner Aufgaben, die Zahlen dieser README gegen die Daten und die Oberfläche mit AppTest.

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
