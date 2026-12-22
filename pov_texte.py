"""Alle längeren Texte der App. Zahlen, die aus den vorgerechneten Daten stammen, werden eingesetzt, nicht abgeschrieben."""
import pov_constants as C
import pov_daten as D
import pov_regeln as rg

GITHUB = C.GITHUB
TITEL = "🧭 " + C.APP_TITLE

REIHE = (
    f"Teil der Reihe „Teilbeobachtbare Entscheidungen“: [Reicht die letzte Meldung?]({GITHUB}/verdeckter-zustand-demo), [Wie sicher muss man sein?]({GITHUB}/belief-demo), "
    f"[Was ist ein Belief wert?]({GITHUB}/belief-wertfunktion-demo), [Abkürzungen beim Entscheiden unter Unsicherheit]({GITHUB}/punktbasiert-demo), "
    f"[Wie weit zurück?]({GITHUB}/gedaechtnis-fenster-demo) und [Lernen, ohne alles zu sehen]({GITHUB}/pomdp-lernen-demo)."
)

EINLEITUNG = (
    "Man sieht den Zustand der Welt nicht, sondern bekommt nur unzuverlässige Meldungen. Dafür gibt es viele Verfahren: auf den **Belief** (die "
    "Wahrscheinlichkeit jedes Zustands) rechnen, nur die letzten Meldungen ansehen, Abkürzungen nehmen, lernen. **Welches nimmt man?** "
    "Wenn man das Modell kennt, muss man nicht raten, solange sich die Regeln ausrechnen lassen: mehrere billige Regeln bauen, jede ausrechnen, die "
    "beste nehmen. Eine obere Schranke zeigt dann auf kleinen Aufgaben oft, dass wenig fehlt. Auf den großen Aufgaben hier tut sie das nicht."
)

_KNOTEN = f"{C.MAX_KNOTEN:,}".replace(",", " ")

SO_FUNKTIONIERT = f"""
* **Zwei Welten** zeigt die App, die Studie zusätzlich Zufallsaufgaben: der **Tiger** hinter einer von zwei Türen (hören kostet etwas und meldet richtig mit der Hörgüte; die richtige Tür +10, die falsche −100; danach liegt er neu) und ein **Lagerroboter im Gang** (Zellen in einer Reihe; fahren kostet 1 und misslingt mit Wahrscheinlichkeit 0,1, dann bleibt der Roboter stehen; abliefern am Ziel +10, danach beginnt der nächste Auftrag in einer zufälligen Zelle; anderswo kostet es den Preis der Fehlablieferung; der Sensor meldet „Stirnwand“ oder „Regalgang“).
* **Gerechnet wird im Dauerbetrieb:** jeder spätere Schritt zählt 0,95-mal so viel, Start ohne Vorwissen.
* **Ohne Beobachtung (blind):** das Beste, was man ganz ohne Meldungen erreicht.
* **Regel ausrechnen:** jede Regel wird als endlicher Regler gebaut (Zustand des Reglers, Aktion, Meldung, nächster Zustand) und ihr Ertrag genau berechnet, ohne Testläufe. Braucht der Regler mehr als {_KNOTEN} Belief-Zustände, bleibt nur eine Simulation.
* **Obere Grenze:** mehr als die **Punktschranke** kann keine Regel erreichen. Sie ist auch ohne die exakte Lösung berechenbar.
"""

SCHWELLE_HINWEIS = (
    f"Nicht verglichen ist die Schwellenregel „sicher genug, dann handeln“ aus [Wie sicher muss man sein?]({GITHUB}/belief-demo); "
    "deshalb heißt es hier überall „beste **gebaute** Regel“."
)


def mls_satz(studie):
    teile = []
    for f, ort in (("tiger", "im Tiger"), ("gang-wand", "im Gang mit Ziel an der Wand"), ("gang-mitte", "im Gang mit Ziel in der Mitte"), ("zufall", "in den Zufallsaufgaben")):
        _, schlechter, n = D.zaehlung(studie, "mls", f)
        teile.append(f"{ort} auf {schlechter} von {n} Aufgaben")
    return "Most-likely-State (immer so handeln, als läge der wahrscheinlichste Zustand vor) war schlechter als ohne Beobachtung: " + ", ".join(teile) + "."


def kosten_satz(studie):
    z = D.zeiten_studie(studie)
    return (f"**Was es kostet:** Mit der Punktschranke, die erst sagt, wie viel fehlt, kosten QMDP, PBVI 50 und die Schranken auf den {len(studie)} kleinen "
            f"Aufgaben mehr als das exakte Lösen ({z['rezept_summe']:.0f} s gegen {z['exakt_summe']:.0f} s Prozessorzeit; exakt war in "
            f"{z['exakt_schneller_rezept']} von {len(studie)} schneller). Der Weg ist für Aufgaben gedacht, bei denen exakt nicht fertig wird; dort gibt es "
            "keinen Vergleich mit dem Optimum.")


def fenster_suche_satz(studie):
    return (f"Das Fenster aus zwei Paaren (Aktion, Meldung) wurde in {D.gesucht(studie, 'ao2')} von {len(studie)} Aufgaben nur gesucht (lokale Suche), "
            f"das aus drei Meldungen in {D.gesucht(studie, 'o3')}; ein besseres kann existieren.")


def blatt_text(blatt, studie):
    """Überschrift und Absätze zum Blatt des Entscheidungsbaums."""
    if blatt == "lernen":
        return ("Lernen auf einem Fenster, und die eigenen Aktionen mitmerken", [
            f"**Was tun:** ein Tabellen-Lerner (Q-Learning) merkt sich die letzten Schritte, **eigene Aktionen und Meldungen**, und probiert aus. Siehe {C.link('lernen')}.",
            "**Beleg:** Nach 200 000 Schritten kommt der jeweils beste von vier Lernern in 7 von 11 Kombinationen aus Welt und Gedächtnis an die beste gefundene "
            "Regel heran: mit eigener Aktion im Gedächtnis in 5 von 5, mit nur Meldungen in 2 von 6. Der zufällig probierende Lerner allein in 4 von 11 "
            "(4 von 5 und 0 von 6). „Heran“ heißt: Der Median liegt höchstens 0,1·D unter dieser Regel; D ist der Belief-optimale Ertrag minus Ertrag ohne "
            "jede Meldung. Der beste Lerner wird je Kombination **nachträglich** gewählt, die Einstellungen sind auf 200 000 Schritte abgestimmt.",
            "**Voraussetzung:** Gelernt wird mit Neustarts (nach jedem Schritt mit Wahrscheinlichkeit 0,05 von vorn); man muss die Welt also zurücksetzen "
            "können. Die Gedächtnisse mit eigener Aktion waren dabei kürzer (1 bis 2 Paare) als die aus Meldungen (3 oder 5), die beiden Zählungen "
            "vergleichen also ungleich lange Gedächtnisse.",
            "**Grenze:** Welcher Lerner es schafft, lässt sich nur durch Testläufe entscheiden (nicht gemessen). Geprüft nur auf Tiger und Gang.",
        ])
    if blatt == "fenster":
        return ("Fenster aus dem Modell, mit den eigenen Aktionen", [
            f"**Was tun:** die beste Regel auf den letzten k Schritten aus dem Modell bauen und die eigenen Aktionen mitmerken. Siehe {C.link('fenster')}.",
            "**Beleg:** Bei gleicher Länge und gleicher Startregel ist die beste Regel mit den eigenen Aktionen nie schlechter als die beste nur aus "
            "Meldungen (eine Regel auf Meldungen lässt sich auch auf Paaren ausführen), beim Tiger oft entscheidend. Für nur gesuchte Regeln gilt das nicht "
            "von selbst.",
            "**Grenze:** Das Fenster ist nur die einfachste Form von Gedächtnis. Beim Tiger (Hörgüte 0,85, Hören kostet 1) ist kein endliches Fenster exakt "
            "optimal, ein Zähler mit fünf Ständen dagegen schon.",
        ])
    return ("Mehrere Regeln bauen, jede ausrechnen, die beste nehmen", [
        f"1. **Bauen:** QMDP und PBVI (punktbasiert) mit mehreren Punktmengen. Siehe {C.link('punkte')}.\n"
        "2. **Ausrechnen:** jede Regel als Regler, ihr Ertrag ist genau bekannt. Die beste nehmen.\n"
        "3. **Grenze angeben:** die Punktschranke sagt, was höchstens möglich ist.\n"
        f"4. Ist die Klammer zu weit, exakt lösen versuchen (Geraden über dem Belief): siehe {C.link('wert')}.",
        "Der ausgerechnete Regler ist zur Laufzeit nur ein **Nachschlagen** (Zustand, Aktion, Meldung, nächster Zustand); ein Belief muss dann nicht "
        "gerechnet werden. Ein Fenster aus dem Modell ist die einfachste Alternative.",
        "**Gemessen nur auf kleinen, exakt lösbaren Aufgaben.** " + mls_satz(studie) + " PBVI mit Vorausschau ausführen (einen Schritt vorausrechnen, "
        "nicht nur die Aktion des besten Vektors nehmen).",
        kosten_satz(studie),
        "**Lässt sich eine Regel nicht ausrechnen** (zu viele Belief-Zustände), bleibt die Simulation mit Standardfehler. Das ist **keine** sichere "
        "Schranke, und die Regel rechnet dann den Belief zur Laufzeit.",
    ])


def auswahl_satz(studie):
    a1 = D.zaehlung_menge(studie, ("qmdp", "pbvi50_s1"))[0]
    a2 = D.zaehlung_menge(studie, ("qmdp", "pbvi50_s101"))[0]
    return (f"Auf {len(studie)} exakt lösbaren kleinen Aufgaben erreicht die bessere von QMDP und PBVI 50 einen verfehlten Anteil von höchstens "
            f"0,01 in {a1} (Punktmenge 1) bzw. {a2} (Punktmenge 101).")


def klammer_satz(studie, gross):
    k = D.klammern_studie(studie)
    n_eng = sum(D.gross_zeile(s)["breite"] <= C.GRENZE_KLAMMER_ENG for s in gross)
    return (f"Die Punktschranke schließt die Klammer auf höchstens 0,1 in {k['eng']} von {k['n']} kleinen Aufgaben, "
            f"auf den {len(gross)} großen in {n_eng or 'keiner'}.")


def spanne_satz(satz):
    """PBVI je nach Punktmenge gegen QMDP (nur wenn sich die Punktmengen unterscheiden)."""
    pbvi = {k: e["wert"] for k, e in satz["regeln"].items() if k.startswith("pbvi") and e["wert"] is not None}
    qmdp = satz["regeln"]["qmdp"]["wert"]
    if len(pbvi) < 2 or qmdp is None or max(pbvi.values()) - min(pbvi.values()) <= C.TOL_GLEICH_GROB:
        return ""
    n = next(iter(pbvi)).split("_")[0][4:]
    davor = sum(w > qmdp + C.TOL_GLEICH_GROB for w in pbvi.values())
    dahinter = sum(w < qmdp - C.TOL_GLEICH_GROB for w in pbvi.values())
    gleich = len(pbvi) - davor - dahinter
    werte = ", ".join(f"{D.zahl(w)} (Menge {k.rsplit('_s', 1)[1]})" for k, w in pbvi.items())
    return (f"**Die Punktmenge entscheidet mit:** PBVI {n} bringt je nach Punktmenge {werte}; QMDP {D.zahl(qmdp)}. "
            f"Gegen QMDP liegt PBVI bei {davor} von {len(pbvi)} Punktmengen davor, bei {gleich} gleichauf (Abstand höchstens "
            f"{D.zahl(C.TOL_GLEICH_GROB, 1)}) und bei {dahinter} dahinter.")


def raster_satz_gang(raster):
    je = {(z["n"], z["q"]): z for z in raster["gang"]}
    ok, nicht = je[(6, 1.0)], je[(6, 0.9)]
    return (f"6 Zellen: bei q = 1,0 in {D.zahl(ok['cpu'], 1)} s gelöst, bei q = 0,9 nicht in der Grenze von {nicht['grenze']} s "
            f"(der Lauf endete erst nach {nicht['cpu']:.0f} s, weil die Zeit nur zwischen Teilschritten geprüft wird).")


def raster_legende_gang(raster):
    grenze = raster["gang"][0]["grenze"]
    kandidaten = f"{C.RASTER_MAX_KANDIDATEN:,}".replace(",", " ")
    return (f"Grün: exakt gelöst (Zahl: Prozessorsekunden). Grau: nicht gelöst. „Größe“: der Löser brach unter {grenze} s ab, weil ein Schritt mehr als "
            f"{kandidaten} Kandidaten-Geraden gebildet hätte ({D.groessengrenze_felder(raster)}). „–“: die Zeit von {grenze} s war überschritten; ob auch "
            "die Größengrenze griff, ist nicht geprüft. Fehlablieferung −30.")


def raster_satz_groesser(raster):
    je = {(z["n"], z["ziel"], z["q"]): z for z in raster["gang_groesser"]}
    mitte = je[(12, 6, 0.9)]
    return (f"Größer (Zeitgrenze {mitte['grenze']} s, dazu die Größengrenze): 8 und 12 Zellen mit Ziel an der Wand bei q = 0,7 und 0,9 nicht gelöst, ebenso "
            f"8 Zellen mit Ziel in der Mitte (q = 0,9); welche Grenze dort griff, ist nicht geprüft. 12 Zellen mit Ziel in der Mitte (q = 0,9) sind dagegen "
            f"in {D.zahl(mitte['cpu'], 1)} s gelöst; dort bringt Hinsehen auch nichts (Optimum und ohne Beobachtung je {D.zahl(mitte['v_blind'], 0)}). "
            "20 Zellen wurden nicht versucht, 7 nicht gemessen.")


def raster_satz_zufall(raster):
    je = {(z["S"], z["O"]): z for z in raster["zufall"]}
    a, b = je[(4, 2)], je[(4, 4)]
    return (f"Bei 4 Zuständen: mit 2 Meldungen {a['fertig']} von {a['gerechnet']} gelöst, mit 4 Meldungen {b['fertig']} von {b['gerechnet']} "
            f"(Zeitgrenze {a['grenze']} s, dazu die Größengrenze; welche jeweils griff, ist nicht geprüft). Bei 12 Zuständen und 4 Meldungen ist nur eine "
            "Aufgabe gerechnet.")


RASTER_HINWEIS = ("**Nicht gelöst heißt nie „geht nicht“**, nur: mit diesem Löser (Geraden über dem Belief, inkrementell beschnitten) nicht innerhalb seiner "
                  "Zeit- und Größengrenze. Aussagen wie „ab n Zuständen geht es nicht mehr“ folgen daraus nicht.")


GRENZEN = """
* Dauerbetrieb mit 0,95 je Schritt, Start ohne Vorwissen. Drei Aufgabenfamilien (Tiger, Gang, kleine Zufallsaufgaben); keine Aussage über andere.
* Die Zahlen zum verfehlten Anteil stammen nur von Aufgaben, die innerhalb der Zeit- und Größengrenze exakt lösbar waren. Das sind eher die leichten; fast die Hälfte sind Tiger.
* Die Punktschranke ist eine eigene, einfache Umsetzung ohne Suche (kein HSVI, kein SARSOP) und hängt an der Wahl ihrer Punkte. Stärkere Löser können enger sein: nicht gemessen.
* PBVI hängt an Punktzahl und Punktmenge; eine einzelne Punktmenge ist kein Befund.
* Das Fenster aus zwei Paaren (Aktion, Meldung) ist immer nur gesucht, das aus drei Meldungen teils; ein besseres Fenster kann existieren.
* Das Modell ist bekannt und richtig. Ein falsch geschätztes Modell, Funktionsnäherung und Online-Suche zur Laufzeit sind nicht gemessen.
"""


FACHTEIL_SCHRANKEN = r"""
**Drei obere Schranken** für das Optimum V\* im Start-Belief, ohne V\* zu kennen:

* **QMDP-Schranke:** V_Q = max_a Σ_s b(s)·Q_MDP(s, a), so als wäre nach einem Schritt alles bekannt.
* **FIB** (Fast Informed Bound): ein Vektor je Aktion, die Meldung wird berücksichtigt:
  q(s, a) = R(s, a) + γ · Σ_o max_a' Σ_s' P(s', o | s, a) · q(s', a').
* **Punktschranke:** V\* ist konvex im Belief. Kennt man obere Werte v_j an Beliefs b_j und an den Ecken e_s, ist die **Sägezahn-Interpolation** überall eine obere Schranke:
  U(b) = Σ_s b(s)·U(e_s) + min(0, min_j φ_j(b) · (v_j − Σ_s b_j(s)·U(e_s))) mit φ_j(b) = min_s b(s) / b_j(s) über die Zustände mit b_j(s) > 0.
  Ein Backup an den Punkten erhält diese Eigenschaft; jede Zwischenstufe gilt.

**Klammerbreite** = (U − L) / (U − V_blind), mit L dem Ertrag der besten ausgerechneten Regel (mindestens V_blind) und U der oberen Schranke.
**Satz:** g ≤ Klammerbreite. **Beweis:** g = (V\* − L)/(V\* − V_blind) wächst in V\* (Ableitung (L − V_blind)/(V\* − V_blind)² ≥ 0, weil L ≥ V_blind), und V\* ≤ U. ∎
Eine **breite** Klammer heißt nicht, dass die Regel schlecht ist.
"""

FACHTEIL_GLEICHSTAND = f"""
**Gleichstände.** Aktionen, die höchstens 1e-8 unter dem Maximum liegen, werden zu gleichen Anteilen gewählt. „Beste gebaute Regel“ gilt nur unter exakt ausgerechneten Regeln; alle, die höchstens {D.zahl(C.TOL_GLEICH_FEIN, 3)} Ertragspunkte zurückliegen (bei grobem Belief-Raster über {D.zahl(C.RASTER_FEIN, 3)}: höchstens {D.zahl(C.TOL_GLEICH_GROB, 1)}), werden gemeinsam genannt. Ein grobes Raster ändert die Regel selbst und damit ihren Wert: Die Werte bei Raster 0,01 (etwa beim Gang mit 12 Zellen) sind die Werte des gerundeten Reglers. Ein kleiner Unterschied sagt dort nichts über die Verfahren.

**Auswahl und Verzerrung.** Die Wahl mit exakter Bewertung braucht keine Testdaten. Wählt man dagegen nach einer Simulation, ist der Wert des Siegers nach oben verzerrt; dann mit neuem Zufalls-Seed nachmessen.

**Simulation:** {C.SIM_LAEUFE} Läufe zu {C.SIM_SCHRITTE} Schritten, SplitMix64, Zufalls-Seed {C.SIM_SEED}. Nur eine Schätzung; sie nimmt an der Wahl nicht teil.

**Komplexität** (nur nach Sekundärquellen oder Kurzfassungen, vor dem Zitieren am Original prüfen): Für endlichen Horizont ist das Entscheidungsproblem PSPACE-vollständig (Papadimitriou und Tsitsiklis 1987, nur Suchtreffer gesehen); ohne Horizontende ist die Existenz einer Politik im Allgemeinen unentscheidbar (Madani, Hanks und Condon 2003, Kurzfassung der Vorfassung gelesen). Beides sagt nicht, ab welcher Größe eine konkrete Aufgabe praktisch nicht geht.

**Weitere Verfahren** (nicht umgesetzt, nicht gemessen): punktbasierte Löser mit Schranken wie HSVI (Smith und Simmons 2004) und SARSOP (Kurniawati, Hsu und Lee 2008), Online-Suche. Die FIB-Schranke stammt aus Hauskrecht 2000 (nur Kurzfassung gelesen; die Formel oben ist aus eigenem Verständnis umgesetzt und an Handzahlen geprüft).
"""


def fachteil_hand(live):
    return f"""
**Von Hand** (Tiger, Hörgüte 0,85, Hören kostet 1):

* Ohne Beobachtung: nur hören, −1 / (1 − 0,95) = **−20**. Zustand bekannt: 10 / 0,05 = **200**.
* QMDP-Schranke: hören −1 + 0,95·200 = 189, öffnen (10 − 100)/2 + 0,95·200 = 145, also **189**.
* FIB: x ist der Wert des Hör-Vektors (in beiden Zuständen gleich); nach dem Öffnen ist der beste mittlere Vektor wieder x. Also x = −1 + 0,95·(10 + 0,95·x), x = **3400/39 ≈ 87,18**.
* Vier Kandidaten: ohne Beobachtung −20; QMDP (öffnet bei Vorsprung 2, weil P(falsch) = 9/298 < 1/10) **4063900/209789 ≈ 19,37**; Most-likely-State **−900**; Einmal-Regel **−2870/39 ≈ −73,59**. Die beste ist QMDP, und 19,37 ist das Optimum.
* Klammer mit FIB: (87,18 − 19,37) / (87,18 + 20) = **0,63**; mit der QMDP-Schranke 0,81. Mit der Punktschranke (nicht von Hand) ist sie null bis auf die Rechengenauigkeit; der wahre verfehlte Anteil ist 0.

**Live nachgerechnet:** QMDP-Regler {D.zahl(live["qmdp"], 4)}, FIB {D.zahl(live["fib"], 4)}, Punktschranke {D.zahl(live["punkt"], 4)}, Klammerbreite {D.zahl(live["breite"], 5)}.
"""


def studie_tabelle(studie):
    """Verfehlter Anteil g <= 0,01 (in Klammern: schlechter als ohne Beobachtung) je Regel und Familie."""
    regeln = ["qmdp", "mls", "pbvi5_s1", "pbvi5_s101", "marke5_s1", "pbvi20_s1", "pbvi20_s101", "pbvi50_s1", "pbvi50_s101", "marke50_s1", "o3", "ao2", "einmal"]
    out = []
    for r in regeln:
        zeile = {"Regel": rg.regel_name(r)}
        for f in (*D.FAMILIEN, "alle"):
            gut, schlechter, n = D.zaehlung(studie, r, f)
            zeile[D.FAMILIEN_NAMEN[f]] = "–" if n == 0 else f"{gut} / {n}" + (f" ({schlechter})" if schlechter else "")
        out.append(zeile)
    return out


def mengen_tabelle(studie):
    """„Beste aus der Menge“ (immer mit „ohne Beobachtung“)."""
    mengen = [("nur QMDP", ["qmdp"]), ("nur Fenster", list(C.FENSTER)),
              ("QMDP + PBVI 50 (Menge 1)", ["qmdp", "pbvi50_s1"]), ("PBVI 50 allein (Menge 1)", ["pbvi50_s1"]),
              ("PBVI 50 allein (Menge 101)", ["pbvi50_s101"]), ("QMDP + PBVI 50 (Menge 101)", ["qmdp", "pbvi50_s101"])]
    out = []
    for name, regeln in mengen:
        gut, maxg, n = D.zaehlung_menge(studie, regeln)
        out.append({"gebaute Menge": name, "g ≤ 0,01": f"{gut} / {n}", "größtes g": D.zahl(maxg, 2)})
    return out


def klammer_tabelle(studie):
    out = []
    for f in (*D.FAMILIEN, "alle"):
        zeile = {"Familie": D.FAMILIEN_NAMEN[f]}
        for schranke, name in (("qmdp", "QMDP"), ("fib", "FIB"), ("punkt", "Punkt")):
            k = D.klammern_studie(studie, f, schranke)
            zeile[f"{name}: Median"] = D.zahl(k["median"], 3)
            zeile[f"{name}: ≤ 0,1"] = f"{k['eng']} / {k['n']}"
        out.append(zeile)
    return out


def gross_tabelle(gross):
    out = []
    for s in gross:
        z = D.gross_zeile(s)
        out.append({"Aufgabe": z["name"], "ohne Beobachtung": D.zahl(z["v_blind"]), "beste gebaute": D.zahl(z["unten"]),
                    "FIB": D.zahl(z["oben_fib"]), "Punktschranke": D.zahl(z["oben"]), "Breite FIB": D.zahl(z["breite_fib"]),
                    "Breite Punkt": D.zahl(z["breite"])})
    return out


FOOTER = (
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning "
    "([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)
