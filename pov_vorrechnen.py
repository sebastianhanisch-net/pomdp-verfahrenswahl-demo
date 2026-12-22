"""Rechnet die Daten der Demo neu. Fortsetzbar (ein Satz je Aufgabe und Regel in teile/), ein Faden.

    python pov_vorrechnen.py aufgaben          die sechs Aufgaben der App
    python pov_vorrechnen.py studie            die 104 kleinen, exakt lösbaren Aufgaben
    python pov_vorrechnen.py gross             die 13 großen Aufgaben
    python pov_vorrechnen.py zusammen          aus teile/ die Dateien in daten/ schreiben
    python pov_vorrechnen.py raster            (optional, etwa eine Stunde) das Lösbarkeitsraster neu messen; schreibt daten/raster_neu.json

Eine zweite Zahl nach dem Teil (Sekunden) beendet den Lauf zwischen zwei Aufgaben; ein neuer Aufruf setzt fort.
Die Zeitgrenze des Kerns beim exakten Lösen ist weich (sie wird nur zwischen Teilschritten geprüft).
"""
import json
import os
import sys
import time

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_k, "1")

from pathlib import Path

import rw_pomdp as M

import pov_constants as C
import pov_klammer as kl
import pov_regeln as rg

ROOT = Path(__file__).resolve().parent
TEILE = ROOT / "teile"
DATEN = ROOT / "daten"


def lies_teil(name):
    p = TEILE / f"{name}.jsonl"
    if not p.exists():
        return []
    return [json.loads(z) for z in p.read_text(encoding="utf-8").splitlines() if z.strip()]


def schreibe_teil(name, satz):
    TEILE.mkdir(exist_ok=True)
    with open(TEILE / f"{name}.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(satz, ensure_ascii=False) + "\n")


def _schluessel(*teile):
    return json.dumps(teile, ensure_ascii=False)


def grenzen(P, spez, punkte_n, iterationen=500, tol=1e-6):
    """QMDP-Schranke, FIB und Punktschranke."""
    info = {}
    t0 = time.process_time()
    Qf = kl.fib_matrix(P)
    satz = {"qmdp_schranke": kl.qmdp_schranke(P), "fib": kl.fib_schranke(P, Qf)}
    satz["punkt"] = kl.punktschranke(P, punkte_n, iterationen, tol, info)
    satz.update(punkte=info["punkte"], schritte=info["schritte"], cpu_schranke=round(time.process_time() - t0, 2))
    return satz


def schranke_einstellung(spez, gross):
    """(Punktzahl, Schritte, Toleranz) der Punktschranke."""
    if not gross:
        return C.PUNKTE_SCHRANKE_KLEIN, 500, 1e-6
    if spez[0] == "zufall":
        return C.PUNKTE_SCHRANKE_ZUFALL, 250, 1e-4
    return (C.PUNKTE_SCHRANKE_GANG if spez[1] <= 12 else C.PUNKTE_SCHRANKE_GANG20), 250, 1e-4


def rechne_regeln(teil, kennung, P, regeln, fertig, plan=None):
    """Rechnet alle noch fehlenden Regeln und schreibt jede einzeln."""
    plan = plan or rg.Bauplan(P)
    for regel in regeln:
        if _schluessel(kennung, regel) in fertig:
            continue
        e = plan.rechne(regel)
        schreibe_teil(teil, {"kennung": kennung, "regel": regel, "ergebnis": e})
        print("   ", regel, "wert", e["wert"], "res", e["res"], "sim", e["sim"], "cpu", e["cpu"], flush=True)


def aufgabe_rechnen(schluessel):
    a = C.AUFGABEN[schluessel]
    spez, gross = a["spez"], a["gross"]
    P = rg.aufgabe(spez)
    fertig = {_schluessel(z["kennung"], z.get("regel", "grenzen")) for z in lies_teil("aufgaben")}
    if _schluessel(schluessel, "grenzen") not in fertig:
        n, it, tol = schranke_einstellung(spez, gross)
        satz = grenzen(P, spez, n, it, tol)
        if not gross:
            L = M.loese(P, max_sek=600)
            if not L.ok:
                raise M.Grenze(f"{schluessel}: exakt nicht fertig")
            satz["v_stern"] = L.wert()
            satz["vektoren"] = int(len(L.G))
        schreibe_teil("aufgaben", {"kennung": schluessel, "regel": "grenzen", "ergebnis": satz})
        print(schluessel, "Grenzen", satz, flush=True)
    regeln = rg.regel_liste(P, C.PBVI_N_GROSS if gross else C.PBVI_N_KLEIN)
    plan = rg.Bauplan(P)
    rechne_regeln("aufgaben", schluessel, P, regeln, fertig, plan)


STUDIE_REGELN_PBVI = (5, 20, 50)
STUDIE_MENGEN = (1, 101)


def studie_regeln(P, spez):
    out = ["blind", "qmdp", "mls"]
    if spez[0] == "tiger":
        out.append("einmal")
    for n in STUDIE_REGELN_PBVI:
        for seed in STUDIE_MENGEN:
            out += [f"pbvi{n}_s{seed}", f"marke{n}_s{seed}"]
    return out + list(C.FENSTER)


def studie_aufgaben():
    d = json.loads((DATEN / "studie_aufgaben.json").read_text(encoding="utf-8"))
    return [a["spez"] for a in d["aufgaben"] if a["status"] == "gemessen"]


def studie(budget):
    fertig = {_schluessel(z["kennung"]) for z in lies_teil("studie")}
    t0 = time.perf_counter()
    for spez in studie_aufgaben():
        if _schluessel(spez) in fertig:
            continue
        if time.perf_counter() - t0 > budget:
            print("Zeit um")
            return
        P = rg.aufgabe(spez)
        satz = {"spez": spez}
        c0 = time.process_time()
        L = M.loese(P, max_sek=600)
        satz["exakt_cpu"] = round(time.process_time() - c0, 3)
        if not L.ok:
            raise M.Grenze(f"{spez}: exakt nicht fertig")
        satz["v_stern"] = L.wert()
        plan = rg.Bauplan(P)
        satz["regeln"] = {r: plan.rechne(r) for r in studie_regeln(P, spez)}
        satz["v_blind"] = satz["regeln"]["blind"]["wert"]
        satz.update(grenzen(P, spez, C.PUNKTE_SCHRANKE_KLEIN))
        schreibe_teil("studie", {"kennung": spez, "ergebnis": satz})
        print(spez, "V*", round(satz["v_stern"], 4), "Punkt", round(satz["punkt"], 4), "cpu", round(time.process_time() - c0, 1), flush=True)
    print("Studie vollständig")


# (Spezifikation, exakt rechnen?): große Gänge und große Zufallsaufgaben
GROSS = [
    (("gang", 8, 7, 0.9, -30.0), False), (("gang", 8, 7, 0.7, -30.0), False), (("gang", 12, 11, 0.9, -30.0), False),
    (("gang", 12, 11, 0.7, -30.0), False), (("gang", 8, 4, 0.9, -30.0), False), (("gang", 20, 19, 0.9, -30.0), False),
    (("gang", 20, 19, 0.7, -30.0), False), (("zufall", 12, 3, 4, 0), False), (("zufall", 25, 3, 4, 0), False), (("zufall", 50, 3, 4, 0), False),
    (("zufall", 50, 3, 2, 0), False), (("zufall", 12, 3, 2, 0), True), (("zufall", 25, 3, 2, 0), True),
]


def gross_regeln():
    out = ["blind", "qmdp", "mls"]
    for seed in C.PUNKTMENGEN:
        out += [f"pbvi{C.PBVI_N_GROSS}_s{seed}", f"marke{C.PBVI_N_GROSS}_s{seed}"]
    return out


def gross(budget):
    t0 = time.perf_counter()
    for spez, exakt in GROSS:
        spez = list(spez)
        fertig = {_schluessel(z["kennung"], z.get("regel", "grenzen")) for z in lies_teil("gross")}
        regeln = gross_regeln()
        if all(_schluessel(spez, r) in fertig for r in regeln) and _schluessel(spez, "grenzen") in fertig:
            continue
        if time.perf_counter() - t0 > budget:
            print("Zeit um")
            return
        P = rg.aufgabe(spez)
        print(spez, flush=True)
        if _schluessel(spez, "grenzen") not in fertig:
            n, it, tol = schranke_einstellung(spez, True)
            satz = grenzen(P, spez, n, it, tol)
            if exakt:
                L = M.loese(P, max_sek=600)
                if not L.ok:
                    raise M.Grenze(f"{spez}: exakt nicht fertig")
                satz["v_stern"] = L.wert()
            schreibe_teil("gross", {"kennung": spez, "regel": "grenzen", "ergebnis": satz})
            print("    Grenzen", satz, flush=True)
        rechne_regeln("gross", spez, P, regeln, fertig)
    print("Große Aufgaben vollständig")


def zusammen():
    DATEN.mkdir(exist_ok=True)
    stand = "2026-12-22"

    # sechs Aufgaben
    saetze = lies_teil("aufgaben")
    out = {}
    for key, a in C.AUFGABEN.items():
        mein = [z for z in saetze if z["kennung"] == key]
        g = next(z["ergebnis"] for z in mein if z["regel"] == "grenzen")
        regeln = {z["regel"]: z["ergebnis"] for z in mein if z["regel"] != "grenzen"}
        erwartet = rg.regel_liste(rg.aufgabe(a["spez"]), C.PBVI_N_GROSS if a["gross"] else C.PBVI_N_KLEIN)
        fehlt = [r for r in erwartet if r not in regeln]
        if fehlt:
            raise SystemExit(f"{key}: es fehlen {fehlt}")
        out[key] = {"spez": list(a["spez"]), **g, "regeln": {r: regeln[r] for r in erwartet}}
    (DATEN / "aufgaben.json").write_text(json.dumps({"stand": stand, "aufgaben": out}, ensure_ascii=False, indent=0), encoding="utf-8")

    st = lies_teil("studie")
    je = {_schluessel(z["kennung"]): z["ergebnis"] for z in st}
    fehlt = [s for s in studie_aufgaben() if _schluessel(s) not in je]
    if fehlt:
        raise SystemExit(f"Studie: es fehlen {len(fehlt)} Aufgaben")
    aufg = [je[_schluessel(s)] for s in studie_aufgaben()]
    (DATEN / "studie.json").write_text(json.dumps({"stand": stand, "aufgaben": aufg}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    gr = lies_teil("gross")
    liste = []
    for spez, _ in GROSS:
        mein = [z for z in gr if z["kennung"] == list(spez)]
        g = next(z["ergebnis"] for z in mein if z["regel"] == "grenzen")
        regeln = {z["regel"]: z["ergebnis"] for z in mein if z["regel"] != "grenzen"}
        fehlt = [r for r in gross_regeln() if r not in regeln]
        if fehlt:
            raise SystemExit(f"{spez}: es fehlen {fehlt}")
        liste.append({"spez": list(spez), **g, "regeln": regeln})
    (DATEN / "gross.json").write_text(json.dumps({"stand": stand, "aufgaben": liste}, ensure_ascii=False, indent=0), encoding="utf-8")
    print("geschrieben:", len(out), "Aufgaben,", len(aufg), "Studienaufgaben,", len(liste), "große")


RASTER_Q = (0.55, 0.7, 0.8, 0.9, 0.95, 1.0)


def loese_mit_grund(P, max_sek, max_vektoren=3000):
    """Exakt lösen und bei Abbruch den Grund nennen: „groesse“ (zu viele Kandidaten-Geraden), „zeit“ oder „loeser“ (lineares Programm ohne Lösung)."""
    meldungen = []
    schritt = M.bellman_schritt

    def mit_meldung(*a, **kw):
        try:
            return schritt(*a, **kw)
        except M.Grenze as e:
            meldungen.append(str(e))
            raise

    M.bellman_schritt = mit_meldung
    try:
        L = M.loese(P, max_sek=max_sek, max_vektoren=max_vektoren)
    finally:
        M.bellman_schritt = schritt
    if L.ok:
        return L, None
    if not meldungen:                       # ohne Ausnahme beendet: zu viele Geraden nach dem Schritt oder Zeit um
        return L, "groesse" if len(L.G) > max_vektoren else "zeit"
    if meldungen[-1].startswith("Zeitgrenze"):
        return L, "zeit"
    return L, "loeser" if meldungen[-1].startswith("LP") else "groesse"


def raster():
    """Das Gang-Raster (3 bis 6 Zellen) und die Zufallsfelder neu messen, nicht die größeren Gänge (maschinenabhängig; die App zeigt die
    gespeicherte Messung)."""
    zeit = M.time
    M.time = type("CpuZeit", (), {"time": staticmethod(time.process_time)})     # max_sek in Prozessorsekunden
    try:
        gang, zufall = [], []
        for n in (3, 4, 5, 6):
            for q in RASTER_Q:
                c0 = time.process_time()
                L, grund = loese_mit_grund(M.gang(n=n, ziel=n - 1, q=q), max_sek=20)
                gang.append({"n": n, "ziel": n - 1, "q": q, "ok": bool(L.ok), "cpu": round(time.process_time() - c0, 2), "grenze": 20})
                if grund:
                    gang[-1]["grund"] = grund
                print(gang[-1], flush=True)
        for S in (2, 3, 4, 6, 8, 12):
            for O in (2, 3, 4):
                fertig = 0
                for i in range(10):
                    fertig += bool(M.loese(M.zufalls_pomdp(i, S, 3, O), max_sek=5).ok)
                zufall.append({"S": S, "O": O, "fertig": fertig, "gerechnet": 10, "grenze": 5})
                print(zufall[-1], flush=True)
        (DATEN / "raster_neu.json").write_text(json.dumps({"gang": gang, "zufall": zufall}, indent=0), encoding="utf-8")
    finally:
        M.time = zeit


def main(argv):
    teil = argv[0]
    budget = float(argv[1]) if len(argv) > 1 else float("inf")
    if teil == "aufgaben":
        t0 = time.perf_counter()
        for key in C.AUFGABEN:
            if time.perf_counter() - t0 > budget:
                print("Zeit um")
                return
            aufgabe_rechnen(key)
        print("Aufgaben vollständig")
    elif teil == "studie":
        studie(budget)
    elif teil == "gross":
        gross(budget)
    elif teil == "zusammen":
        zusammen()
    elif teil == "raster":
        raster()
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
