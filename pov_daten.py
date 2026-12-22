"""Die vorgerechneten Daten laden und auswerten (nichts wird hier neu gelöst)."""
import json
import math
from pathlib import Path

import pov_constants as C
import pov_klammer as kl
import pov_regeln as rg

DATEN = Path(__file__).resolve().parent / "daten"

FAMILIEN = ("tiger", "gang-wand", "gang-mitte", "zufall")
FAMILIEN_NAMEN = {"tiger": "Tiger", "gang-wand": "Gang, Ziel an der Wand", "gang-mitte": "Gang, Ziel in der Mitte", "zufall": "Zufallsaufgaben",
                  "alle": "alle"}


def _lies(name):
    return json.loads((DATEN / name).read_text(encoding="utf-8"))


def lade_aufgaben():
    return _lies("aufgaben.json")["aufgaben"]


def lade_studie():
    return _lies("studie.json")["aufgaben"]


def lade_gross():
    return _lies("gross.json")["aufgaben"]


def lade_raster():
    return _lies("raster.json")


def lade_studie_liste():
    return _lies("studie_aufgaben.json")


# --------------------------------------------------------------- Texte zu Zahlen

def zahl(x, nachkomma=2, leer="–"):
    """Deutsche Schreibweise mit echtem Minuszeichen."""
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return leer
    s = f"{x:.{nachkomma}f}"
    if s.startswith("-") and float(s) == 0:
        s = s[1:]
    return s.replace(".", ",").replace("-", "−")


def raster_text(res):
    """Belief-Raster der Bewertung: 0 = exakter Regler (Fenster)."""
    if res is None:
        return "–"
    if res == 0:
        return "exakt"
    return {1e-4: "0,0001", 1e-3: "0,001", 1e-2: "0,01", 3e-2: "0,03"}.get(res, zahl(res, 4))


# --------------------------------------------------------------- eine Aufgabe

def info(satz):
    """Kennzahlen einer Aufgabe aus aufgaben.json: beste Regel(n), untere und obere Grenze, Breite, g (falls V* bekannt)."""
    regeln = satz["regeln"]
    wert_beste, gleich = rg.beste(regeln)
    v_blind = regeln["blind"]["wert"]
    unten = max(wert_beste, v_blind)
    oben = satz["punkt"]
    v = satz.get("v_stern")
    return {
        "v_blind": v_blind, "v_stern": v, "unten": unten, "oben": oben, "wert_beste": wert_beste, "gleich": gleich,
        "breite": kl.klammerbreite(oben, unten, v_blind),
        "breite_fib": kl.klammerbreite(satz["fib"], unten, v_blind),
        "breite_qmdp": kl.klammerbreite(satz["qmdp_schranke"], unten, v_blind),
        "g_beste": None if v is None else rg.verfehlt(unten, v, v_blind),
        "nur_sim": [k for k, e in regeln.items() if e["wert"] is None],
    }


def urteil(key, satz):
    """Satz zu Reiter 2 und ob es eine gute Nachricht ist."""
    i = info(satz)
    name = C.AUFGABEN[key]["name"]
    best = beste_text(i["gleich"])
    oben, unten = zahl(i["oben"]), zahl(i["unten"])
    if i["v_stern"] is not None:
        if i["g_beste"] is not None and not math.isnan(i["g_beste"]) and i["g_beste"] <= C.G_GUT:
            art = "success"
            verb = "erreicht" if len(i["gleich"]) == 1 else "erreichen"
            text = f"{name}: **{best}** {verb} mit {unten} das Optimum ({zahl(i['v_stern'])})."
        else:
            art = "warning"
            text = f"{name}: die beste gebaute Regel ({best}) bringt {unten}, das Optimum ist {zahl(i['v_stern'])} (verfehlter Anteil g = {zahl(i['g_beste'])})."
        if i["breite"] <= C.GRENZE_KLAMMER_SEHR_ENG:
            text += f" Die Punktschranke {oben} zeigt das auch ohne Optimum: Klammerbreite {zahl(i['breite'])}."
        else:
            text += f" Ohne Optimum wüsste man nur: höchstens {oben}, Klammerbreite {zahl(i['breite'])}."
        return art, text
    belief = [k for k in satz["regeln"] if rg.regel_art(k) == "belief"]
    if set(belief) <= set(i["nur_sim"]) and i["unten"] - i["v_blind"] <= 1e-6:
        return "warning", (f"{name}: Keine der Regeln auf dem Belief lässt sich ausrechnen, und keine gefundene Fensterregel ist besser als ohne Beobachtung ({unten}). "
                           f"Die obere Grenze {oben} liegt weit darüber: Klammerbreite {zahl(i['breite'])}. Man weiß nicht, was hier möglich ist.")
    return "info", (f"{name}: beste gebaute Regel {best} mit {unten}; mehr als {oben} ist nicht möglich (Punktschranke). "
                    f"Klammerbreite {zahl(i['breite'])}: höchstens dieser Anteil des Abstands zwischen „ohne Beobachtung“ und dem Optimum kann noch fehlen.")


def beste_text(schluessel):
    namen = [rg.regel_name(k) for k in schluessel]
    if len(namen) == 1:
        return namen[0]
    if len(namen) > 4:
        return ", ".join(namen[:3]) + f" und {len(namen) - 3} weitere (gleichauf)"
    return ", ".join(namen[:-1]) + " und " + namen[-1] + " (gleichauf)"


def zeilen_regeln(satz):
    """Tabelle: je Regel Wert, Raster, Simulation, g."""
    i = info(satz)
    out = []
    for k, e in satz["regeln"].items():
        wert = e["wert"]
        g = None if wert is None or i["v_stern"] is None else rg.verfehlt(wert, i["v_stern"], i["v_blind"])
        zeile = {"Regel": rg.regel_name(k), "Wert": zahl(wert, 3) if wert is not None else "nicht ausrechenbar",
                 "Belief-Raster": raster_text(e["res"]),
                 "nur simuliert": "" if e["sim"] is None else f"{zahl(e['sim'])} ± {zahl(e['se'])}",
                 "beste gebaute": "ja" if k in i["gleich"] else ""}
        if i["v_stern"] is not None:
            zeile["g"] = zahl(g, 2)
        if k in C.FENSTER:
            zeile["Suche"] = "alle Belegungen" if e["exakt"] else "gesucht"
        out.append(zeile)
    return out


# --------------------------------------------------------------- Studie (104 kleine Aufgaben)

def familie(spez):
    if spez[0] == "gang":
        return "gang-wand" if spez[2] == spez[1] - 1 else "gang-mitte"
    return spez[0]


def mindest(spez):
    """Ab welchem Beobachtungswert g angegeben wird."""
    return 0.1 if spez[0] == "zufall" else 1.0


def g_von(satz, regel):
    e = satz["regeln"].get(regel)
    if e is None or e["wert"] is None:
        return None
    return rg.verfehlt(e["wert"], satz["v_stern"], satz["v_blind"], mindest(satz["spez"]))


def g_menge(satz, regeln):
    """g der besten Regel aus der Menge (immer mit „ohne Beobachtung“)."""
    werte = [satz["regeln"][r]["wert"] for r in list(regeln) + ["blind"] if r in satz["regeln"] and satz["regeln"][r]["wert"] is not None]
    return rg.verfehlt(max(werte), satz["v_stern"], satz["v_blind"], mindest(satz["spez"]))


def je_familie(studie, familie_name):
    return [s for s in studie if familie_name == "alle" or familie(s["spez"]) == familie_name]


def zaehlung(studie, regel, familie_name="alle"):
    """(Zahl mit g <= 0,01, Zahl mit g > 1, Zahl der Aufgaben, in denen die Regel vorkommt)."""
    gs = [g for s in je_familie(studie, familie_name) if (g := g_von(s, regel)) is not None]
    return sum(g <= C.G_GUT for g in gs), sum(g > 1 for g in gs), len(gs)


def zaehlung_menge(studie, regeln, familie_name="alle"):
    """(Zahl mit g <= 0,01, größtes g, Zahl der Aufgaben) für „beste aus der Menge“."""
    gs = [g_menge(s, regeln) for s in je_familie(studie, familie_name)]
    return sum(g <= C.G_GUT for g in gs), max(gs), len(gs)


def untere_grenze_studie(satz):
    """Beste gebaute Regel der Punktmenge 1 (oder ohne Beobachtung)."""
    werte = [e["wert"] for k, e in satz["regeln"].items() if e["wert"] is not None and not k.endswith("_s101")]
    return max(werte + [satz["v_blind"]])


def klammern_studie(studie, familie_name="alle", schranke="punkt"):
    """Verteilung der Klammerbreite ohne Optimum: Zahl <= 0,01, <= 0,1, > 0,5, Median, und optimale Aufgaben mit Breite > 0,1."""
    breiten, offen, optimal = [], 0, 0
    for s in je_familie(studie, familie_name):
        unten = untere_grenze_studie(s)
        oben = s[{"punkt": "punkt", "fib": "fib", "qmdp": "qmdp_schranke"}[schranke]]
        b = kl.klammerbreite(oben, unten, s["v_blind"])
        g = rg.verfehlt(unten, s["v_stern"], s["v_blind"], mindest(s["spez"]))
        breiten.append(b)
        if g <= C.G_GUT:
            optimal += 1
            offen += b > C.GRENZE_KLAMMER_ENG
    mitte = sorted(breiten)
    n = len(mitte)
    median = (mitte[(n - 1) // 2] + mitte[n // 2]) / 2
    return {"n": n, "sehr_eng": sum(b <= C.GRENZE_KLAMMER_SEHR_ENG for b in breiten), "eng": sum(b <= C.GRENZE_KLAMMER_ENG for b in breiten),
            "weit": sum(b > 0.5 for b in breiten), "median": median, "optimal": optimal, "optimal_offen": offen}


def zeiten_studie(studie):
    """Exaktes Lösen gegen QMDP + PBVI 50 (Punktmenge 1), in Prozessorsekunden. „rezept“ ist das Paar plus die oberen Schranken."""
    exakt = [s["exakt_cpu"] for s in studie]
    paar = [s["regeln"]["qmdp"]["cpu"] + s["regeln"]["pbvi50_s1"]["cpu"] for s in studie]
    rezept = [p + s["cpu_schranke"] for p, s in zip(paar, studie)]
    return {"exakt_summe": sum(exakt), "paar_summe": sum(paar), "exakt_schneller": sum(a < b for a, b in zip(exakt, paar)),
            "exakt_median": sorted(exakt)[len(exakt) // 2], "paar_median": sorted(paar)[len(paar) // 2],
            "rezept_summe": sum(rezept), "exakt_schneller_rezept": sum(a < b for a, b in zip(exakt, rezept))}


def gesucht(studie, regel):
    """Auf wie vielen Aufgaben das Fenster nur gesucht (nicht vollständig aufgezählt) wurde."""
    return sum(not s["regeln"][regel]["exakt"] for s in studie)


def groessengrenze_felder(raster):
    """Die Felder des Gang-Rasters, bei denen der Löser an der Größengrenze abbrach, als Text („5 Zellen bei q = 0,7; …“)."""
    je = {}
    for z in raster["gang"]:
        if z.get("grund") == "groesse":
            je.setdefault(z["n"], []).append(z["q"])
    return "; ".join(f"{n} Zellen bei q = " + " und ".join(zahl(q, 1) for q in sorted(qs)) for n, qs in sorted(je.items()))


# --------------------------------------------------------------- große Aufgaben

def gross_name(spez):
    if spez[0] == "gang":
        _, n, ziel, q, _ = spez
        lage = "Wand" if ziel == n - 1 else "Mitte"
        return f"Gang {n} Zellen, Ziel {'an der Wand' if lage == 'Wand' else 'in der Mitte'}, Sensor {zahl(q, 1)}"
    _, S, _, O, _ = spez
    return f"Zufallsaufgabe, {S} Zustände, {O} Meldungen"


def gross_zeile(s):
    regeln = s["regeln"]
    wert, gleich = rg.beste(regeln)
    v_blind = regeln["blind"]["wert"]
    unten = max(wert, v_blind)
    return {"name": gross_name(s["spez"]), "v_blind": v_blind, "v_stern": s.get("v_stern"), "unten": unten, "oben": s["punkt"],
            "oben_fib": s["fib"], "breite": kl.klammerbreite(s["punkt"], unten, v_blind),
            "breite_fib": kl.klammerbreite(s["fib"], unten, v_blind), "gleich": gleich,
            "qmdp": regeln["qmdp"]["wert"], "pbvi": {k: e["wert"] for k, e in regeln.items() if k.startswith("pbvi")}}
