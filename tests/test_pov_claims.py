"""Die Zahlen der README stimmen mit den vorgerechneten Daten überein."""
import re
from pathlib import Path

import pytest

import pov_constants as C
import pov_daten as D
import pov_regeln as rg

README = (Path(__file__).resolve().parent.parent / "README.md").read_text(encoding="utf-8")
FLACH = re.sub(r"\s+", " ", README)


def zelle(*werte):
    return "| " + " | ".join(werte) + " |"


def steht(text):
    assert text in FLACH, text


def test_tabelle_der_sechs_aufgaben(aufgaben):
    for key, satz in aufgaben.items():
        i = D.info(satz)
        zeile = next(z for z in README.splitlines() if z.startswith(f"| {C.AUFGABEN[key]['name']} |"))
        werte = [t.strip() for t in zeile.strip("|").split("|")]
        assert werte[1] == D.zahl(i["v_blind"]), key
        assert werte[2] == D.zahl(i["unten"]), key
        assert werte[4] == (D.zahl(i["v_stern"]) if i["v_stern"] is not None else "nicht bekannt"), key
        assert werte[5] == D.zahl(i["oben"]), key
        assert werte[6] == D.zahl(i["breite"]), key
        assert werte[7] == D.zahl(satz["fib"]) and werte[8] == D.zahl(satz["qmdp_schranke"]), key


def test_wer_gewinnt(aufgaben):
    gleich = {k: set(D.info(s)["gleich"]) for k, s in aufgaben.items()}
    assert len(gleich["tiger1"]) == 7 and {"qmdp", "pbvi50_s1"} <= gleich["tiger1"]
    for key in ("tiger10", "gang4"):
        assert {f"pbvi50_s{m}" for m in (1, 101, 2)} <= gleich[key] and "qmdp" not in gleich[key]
    assert gleich["gang4_streng"] == {"pbvi50_s101"}
    assert {"qmdp", "pbvi100_s101"} <= gleich["gang12"] and "pbvi100_s1" not in gleich["gang12"]
    assert gleich["gang8_mitte"] == {"blind"}


def test_punktmengen_und_gang8(aufgaben):
    r = aufgaben["gang4_streng"]["regeln"]
    assert [D.zahl(r[f"pbvi50_s{m}"]["wert"]) for m in (1, 101, 2)] == ["15,77", "16,89", "9,62"] and D.zahl(r["qmdp"]["wert"]) == "16,50"
    assert [D.zahl(r[f"marke50_s{m}"]["wert"]) for m in (1, 2)] == ["−20,00", "−20,00"]
    r = aufgaben["gang12"]["regeln"]
    assert [D.zahl(r[f"pbvi100_s{m}"]["wert"]) for m in (1, 101, 2)] == ["−7,12", "−6,47", "−10,88"] and D.zahl(r["qmdp"]["wert"]) == "−6,54"
    steht("15,77, 16,89 oder 9,62 (QMDP 16,50)")
    steht("−7,12, −6,47 oder −10,88 (QMDP −6,54)")
    r = aufgaben["gang8_mitte"]["regeln"]
    assert all(e["wert"] is None for k, e in r.items() if rg.regel_art(k) == "belief")
    assert {D.zahl(e["wert"]) for k, e in r.items() if rg.regel_art(k) == "fenster"} == {"−20,00"}
    assert all(r[f"pbvi{n}"]["res"] == 0.01 for n in ("100_s1", "100_s101", "100_s2") for r in [aufgaben["gang12"]["regeln"]])


def test_nicht_ausrechenbar_auf_grossen_gaengen(gross):
    nicht = {(s["spez"][1], s["spez"][2], s["spez"][3]): {k for k, e in s["regeln"].items() if e["wert"] is None} for s in gross if s["spez"][0] == "gang"}
    assert {"pbvi100_s1", "pbvi100_s2"} <= nicht[(20, 19, 0.7)] and "pbvi100_s101" not in nicht[(20, 19, 0.7)]
    assert nicht[(20, 19, 0.9)] == {"mls"}
    assert {"qmdp", "mls", "pbvi100_s1", "pbvi100_s101", "pbvi100_s2"} <= nicht[(8, 4, 0.9)]
    assert all(not v for k, v in nicht.items() if k not in {(20, 19, 0.7), (20, 19, 0.9), (8, 4, 0.9)})


@pytest.mark.parametrize("regel", ["qmdp", "mls", "pbvi5_s1", "pbvi20_s1", "pbvi50_s1", "pbvi50_s101", "o3", "ao2"])
def test_studientabelle(studie, regel):
    zellen = []
    for f in (*D.FAMILIEN, "alle"):
        gut, schlechter, _ = D.zaehlung(studie, regel, f)
        zellen.append(str(gut) + (f" ({schlechter})" if schlechter else ""))
    steht(zelle(rg.regel_name(regel), *zellen))


def test_einmal_und_mengen(studie):
    gut, schlechter, n = D.zaehlung(studie, "einmal")
    steht(f"auf {gut} von {n} und ist in {schlechter} schlechter als ohne Beobachtung")
    for name, regeln in (("nur QMDP", ["qmdp"]), ("nur Fensterregeln", list(C.FENSTER)), ("QMDP und PBVI 50 (Menge 1)", ["qmdp", "pbvi50_s1"]),
                         ("PBVI 50 allein (Menge 1)", ["pbvi50_s1"]), ("PBVI 50 allein (Menge 101)", ["pbvi50_s101"])):
        gut, maxg, n = D.zaehlung_menge(studie, regeln)
        steht(zelle(name, f"{gut} von {n}", D.zahl(maxg, 2)))
    fehlt = [s["spez"] for s in studie if D.g_menge(s, ["qmdp", "pbvi50_s1"]) > C.G_GUT]
    assert fehlt == [["gang", 4, 3, 0.7, -100.0]]


def test_kernaussage(studie, gross):
    a = D.zaehlung_menge(studie, ["qmdp", "pbvi50_s1"])[0]
    b = D.zaehlung_menge(studie, ["qmdp", "pbvi50_s101"])[0]
    k = D.klammern_studie(studie)
    steht(f"g ≤ 0,01 in {a} Aufgaben mit Punktmenge 1 und in {b} mit Punktmenge 101")
    steht(f"in {k['eng']} von {k['n']} kleinen Aufgaben höchstens 0,1 breit, auf den {len(gross)} großen in keiner")
    assert not any(D.gross_zeile(s)["breite"] <= C.GRENZE_KLAMMER_ENG for s in gross)
    assert len(D.je_familie(studie, "tiger")) == 48


def test_klammertabelle(studie):
    for f in (*D.FAMILIEN, "alle"):
        zellen = []
        for schranke in ("qmdp", "fib", "punkt"):
            k = D.klammern_studie(studie, f, schranke)
            zellen.append(f"{D.zahl(k['median'], 3)}; {k['eng']} von {k['n']}")
        steht(zelle(D.FAMILIEN_NAMEN[f], *zellen))
    k = D.klammern_studie(studie)
    steht(f"Auf {k['optimal_offen']} der {k['optimal']} Aufgaben mit g ≤ 0,01")


def test_grosse_aufgaben(gross):
    assert len(gross) == 13
    for s in gross:
        z = D.gross_zeile(s)
        steht(zelle(z["name"], D.zahl(z["v_blind"]), D.zahl(z["unten"]), D.zahl(z["oben_fib"]), D.zahl(z["oben"]), D.zahl(z["breite_fib"]),
                    D.zahl(z["breite"])))


def test_optimum_der_zufallsaufgaben_mit_zwei_meldungen(gross):
    je = {tuple(s["spez"]): D.gross_zeile(s) for s in gross}
    for S in (12, 25):
        z = next(v for k, v in je.items() if k[0] == "zufall" and k[1] == S and k[3] == 2)
        assert z["v_stern"] is not None and z["v_stern"] - z["v_blind"] <= 0.2
    z = next(v for k, v in je.items() if k[0] == "zufall" and k[1] == 50 and k[3] == 2)
    assert z["v_stern"] is None and 0 <= z["oben"] - z["unten"] <= 0.01


def test_kosten_mit_schranken(studie):
    z = D.zeiten_studie(studie)
    assert z["rezept_summe"] > z["exakt_summe"]
    steht(f"({z['rezept_summe']:.0f} s gegen {z['exakt_summe']:.0f} s; exakt war in {z['exakt_schneller_rezept']} von {len(studie)} schneller)")
    import pov_texte as T
    satz = T.kosten_satz(studie)
    assert f"{z['rezept_summe']:.0f} s gegen {z['exakt_summe']:.0f} s" in satz and satz in T.blatt_text("regeln", studie)[1]


def test_gesuchte_fenster(studie):
    zwei, drei = D.gesucht(studie, "ao2"), D.gesucht(studie, "o3")
    assert all(D.gesucht(studie, r) == 0 for r in ("o1", "o2", "ao1"))
    steht(f"in {zwei} von {len(studie)} Aufgaben nur gesucht (lokale Suche), das aus drei Meldungen in {drei}")


def test_raster_abbruchgruende(raster):
    nicht = [z for z in raster["gang"] if not z["ok"]]
    groesse = {(z["n"], z["q"]) for z in nicht if z.get("grund") == "groesse"}
    assert groesse == {(5, 0.7), (6, 0.7), (6, 0.8)}
    assert all(z["cpu"] < z["grenze"] for z in nicht if (z["n"], z["q"]) in groesse)
    assert all(z["cpu"] > z["grenze"] for z in nicht if (z["n"], z["q"]) not in groesse)
    assert D.groessengrenze_felder(raster) == "5 Zellen bei q = 0,7; 6 Zellen bei q = 0,7 und 0,8"
    steht("Bei 5 Zellen q = 0,7 sowie 6 Zellen q = 0,7 und 0,8 griff die Größengrenze")


def test_studienumfang_und_zeiten(studie):
    liste = D.lade_studie_liste()["aufgaben"]
    n = {st: sum(a["status"] == st for a in liste) for st in ("gemessen", "nicht_fertig", "d_klein")}
    steht(f"{len(liste)} kleine Aufgaben gerechnet, davon {n['gemessen']} innerhalb der Zeit- und Größengrenze exakt gelöst")
    g = D.lade_studie_liste()["grenzen_cpu_sekunden"]
    steht(f"Tiger {g['tiger']} s, Gang {g['gang']} s, Zufallsaufgaben {g['zufall']} s")
    steht(f"{n['nicht_fertig']} nicht fertig, {n['d_klein']} mit zu kleinem Abstand")
    z = D.zeiten_studie(studie)
    steht(f"exakt lösen zusammen {z['exakt_summe']:.0f} s")
    steht(f"ausrechnen zusammen {z['paar_summe']:.0f} s")
    ohne = D.zeiten_studie([s for s in studie if s["spez"][0] != "tiger"])
    steht(f"exakt war in {z['exakt_schneller']} Aufgaben schneller, ohne die Tiger-Aufgaben in {ohne['exakt_schneller']} von 56")
    cpus = sorted(s["cpu_schranke"] for s in studie)
    steht(f"im Median {D.zahl(cpus[len(cpus) // 2], 1)} s, höchstens {D.zahl(cpus[-1], 1)} s")


def test_einstellungen_im_text():
    steht(f"bis {C.MAX_KNOTEN:,}".replace(",", " ") + " Belief-Zustände")
    steht(f"{C.SIM_LAEUFE} Läufen zu {C.SIM_SCHRITTE} Schritten")
    steht(f"PBVI mit {C.PBVI_N_KLEIN} Punkten (kleine Aufgaben) bzw. {C.PBVI_N_GROSS} Punkten")
    steht("Zufalls-Seed " + ", ".join(map(str, C.PUNKTMENGEN[:-1])) + f" und {C.PUNKTMENGEN[-1]}")


def test_testzahl():
    import subprocess
    import sys
    wurzel = Path(__file__).resolve().parent.parent
    aus = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q", "tests", "-p", "no:cacheprovider"], cwd=wurzel,
                         capture_output=True, text=True, encoding="utf-8").stdout
    n = int(re.search(r"(\d+) tests collected", aus).group(1))
    steht(f"{n} Tests:")
