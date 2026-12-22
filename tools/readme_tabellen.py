"""Druckt die Tabellen und Zählungen der README aus daten/: python tools/readme_tabellen.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pov_constants as C
import pov_daten as D
import pov_regeln as rg
import pov_texte as T


def markdown(zeilen):
    koepfe = list(zeilen[0])
    out = ["| " + " | ".join(koepfe) + " |", "|" + "---|" * len(koepfe)]
    out += ["| " + " | ".join(str(z[k]) for k in koepfe) + " |" for z in zeilen]
    return "\n".join(out)


def aufgaben_tabelle(aufgaben):
    zeilen = []
    for key, satz in aufgaben.items():
        i = D.info(satz)
        zeilen.append({"Aufgabe": C.AUFGABEN[key]["name"], "ohne Beobachtung": D.zahl(i["v_blind"]), "beste gebaute Regel": D.zahl(i["unten"]),
                       "wer": D.beste_text(i["gleich"]), "Optimum": D.zahl(i["v_stern"]), "Punktschranke": D.zahl(i["oben"]),
                       "Klammerbreite": D.zahl(i["breite"]), "FIB": D.zahl(satz["fib"]), "QMDP-Schranke": D.zahl(satz["qmdp_schranke"])})
    return markdown(zeilen)


def main():
    aufgaben, studie, gross, raster = D.lade_aufgaben(), D.lade_studie(), D.lade_gross(), D.lade_raster()
    print(aufgaben_tabelle(aufgaben), "\n")
    for key, satz in aufgaben.items():
        print(key, {rg.regel_name(k): D.zahl(e["wert"], 3) for k, e in satz["regeln"].items()})
        print(key, "Spanne:", T.spanne_satz(satz))
    print()
    print(markdown(T.studie_tabelle(studie)), "\n")
    print(markdown(T.mengen_tabelle(studie)), "\n")
    print(markdown(T.klammer_tabelle(studie)), "\n")
    print(markdown(T.gross_tabelle(gross)), "\n")
    for schranke in ("qmdp", "fib", "punkt"):
        print(schranke, D.klammern_studie(studie, "alle", schranke))
    for f in (*D.FAMILIEN, "alle"):
        print(f, "Klammer", D.klammern_studie(studie, f, "punkt"))
    print("Zeiten", D.zeiten_studie(studie))
    ohne_tiger = [s for s in studie if s["spez"][0] != "tiger"]
    print("Zeiten ohne Tiger", D.zeiten_studie(ohne_tiger))
    wand = D.je_familie(studie, "gang-wand")
    print("Zeiten Gang Wand", D.zeiten_studie(wand))
    cpus = sorted(s["cpu_schranke"] for s in studie)
    print("Punktschranke CPU: Median", cpus[len(cpus) // 2], "max", cpus[-1])
    for r in ("qmdp", "pbvi50_s1", "pbvi50_s101"):
        print(r, D.zaehlung(studie, r))
    for regeln in (["qmdp", "pbvi50_s1"], ["pbvi50_s1"], ["qmdp", "pbvi50_s101"], ["pbvi50_s101"], ["pbvi50_s1", "pbvi50_s101", "qmdp"]):
        print(regeln, D.zaehlung_menge(studie, regeln))
        for s in studie:
            g = D.g_menge(s, regeln)
            if g > C.G_GUT:
                print("    verfehlt", s["spez"], D.zahl(g, 3))
    print("größte g je Regel (alle):")
    for r in ("qmdp", "mls", "pbvi20_s1", "pbvi20_s101", "pbvi50_s1", "marke50_s1", "o3", "ao2"):
        gs = [(g, s["spez"]) for s in studie if (g := D.g_von(s, r)) is not None]
        print("   ", r, max(gs))
    for s in gross:
        z = D.gross_zeile(s)
        print(z["name"], "beste", D.beste_text(z["gleich"]), "qmdp", D.zahl(z["qmdp"], 3), {k: D.zahl(v, 3) for k, v in z["pbvi"].items()})


if __name__ == "__main__":
    main()
