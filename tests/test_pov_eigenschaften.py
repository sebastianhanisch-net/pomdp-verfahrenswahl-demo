"""Eigenschaften der vorgerechneten Daten (ohne Rechenzeiten, ohne „fertig oder nicht“)."""
import math

import pytest

import pov_constants as C
import pov_daten as D
import pov_klammer as kl
import pov_regeln as rg

TOL = 1e-3


def test_sechs_aufgaben_mit_allen_regeln(aufgaben):
    assert list(aufgaben) == list(C.AUFGABEN)
    for key, satz in aufgaben.items():
        a = C.AUFGABEN[key]
        assert tuple(satz["spez"]) == a["spez"]
        P = rg.aufgabe(a["spez"])
        n = C.PBVI_N_GROSS if a["gross"] else C.PBVI_N_KLEIN
        assert list(satz["regeln"]) == rg.regel_liste(P, n)
        assert ("v_stern" in satz) != a["gross"]


def test_schranken_reihenfolge_und_regeln_darunter(aufgaben):
    for satz in aufgaben.values():
        assert satz["punkt"] <= satz["fib"] + 1e-6 <= satz["qmdp_schranke"] + 2e-6
        for e in satz["regeln"].values():
            if e["wert"] is not None:
                assert e["wert"] <= satz["punkt"] + TOL
                if "v_stern" in satz:
                    assert e["wert"] <= satz["v_stern"] + TOL
        if "v_stern" in satz:
            assert satz["regeln"]["blind"]["wert"] - TOL <= satz["v_stern"] <= satz["punkt"] + TOL


def test_satz_g_hoechstens_breite(aufgaben, studie):
    for satz in aufgaben.values():
        i = D.info(satz)
        assert i["unten"] >= i["v_blind"]
        if i["v_stern"] is not None and not math.isnan(i["g_beste"]):
            assert i["g_beste"] <= i["breite"] + TOL
    for s in studie:
        unten = D.untere_grenze_studie(s)
        for schranke in ("punkt", "fib", "qmdp_schranke"):
            b = kl.klammerbreite(s[schranke], unten, s["v_blind"])
            assert rg.verfehlt(unten, s["v_stern"], s["v_blind"], D.mindest(s["spez"])) <= b + TOL, (s["spez"], schranke)


def test_studie_reihenfolge_der_schranken(studie):
    for s in studie:
        assert s["v_blind"] - TOL <= s["v_stern"] <= s["punkt"] + TOL, s["spez"]
        assert s["punkt"] <= s["fib"] + 1e-6 <= s["qmdp_schranke"] + 2e-6, s["spez"]
        for k, e in s["regeln"].items():
            assert e["wert"] is None or e["wert"] <= s["v_stern"] + TOL, (s["spez"], k)


def test_studie_umfang(studie):
    liste = D.lade_studie_liste()["aufgaben"]
    gemessen = [a["spez"] for a in liste if a["status"] == "gemessen"]
    assert [s["spez"] for s in studie] == gemessen
    zahlen = {f: len(D.je_familie(studie, f)) for f in D.FAMILIEN}
    assert zahlen == {"tiger": 48, "gang-wand": 26, "gang-mitte": 10, "zufall": 20}
    assert sum(a["status"] == "nicht_fertig" for a in liste) == 40
    assert sum(a["status"] == "d_klein" for a in liste) == 13


def test_studie_alle_regeln_ausgerechnet(studie):
    for s in studie:
        assert all(e["wert"] is not None for e in s["regeln"].values()), s["spez"]
        assert s["v_stern"] - s["v_blind"] > D.mindest(s["spez"])


def test_grosse_aufgaben(gross):
    from pov_vorrechnen import GROSS
    assert [tuple(s["spez"]) for s in gross] == [g[0] for g in GROSS]
    for s in gross:
        z = D.gross_zeile(s)
        assert z["unten"] >= z["v_blind"] - 1e-9
        assert z["oben"] <= z["oben_fib"] + 1e-6 and z["unten"] <= z["oben"] + TOL
        if z["v_stern"] is not None:
            assert z["unten"] - TOL <= z["v_stern"] <= z["oben"] + TOL


def test_raster_umfang(raster):
    assert len(raster["gang"]) == 24 and {(z["n"], z["q"]) for z in raster["gang"]} == {(n, q) for n in (3, 4, 5, 6) for q in (0.55, 0.7, 0.8, 0.9, 0.95, 1.0)}
    assert len(raster["zufall"]) == 18
    assert all(0 <= z["fertig"] <= z["gerechnet"] <= 10 for z in raster["zufall"])


@pytest.mark.parametrize("res,text", [(None, "–"), (0.0, "exakt"), (1e-4, "0,0001"), (1e-3, "0,001"), (1e-2, "0,01"), (3e-2, "0,03")])
def test_rastertext(res, text):
    assert D.raster_text(res) == text


def test_zahl():
    assert D.zahl(-20.0) == "−20,00" and D.zahl(-0.0001, 2) == "0,00" and D.zahl(float("nan")) == "–" and D.zahl(None) == "–"


@pytest.mark.parametrize("key", list(C.AUFGABEN))
def test_urteil_und_tabelle(aufgaben, key):
    art, text = D.urteil(key, aufgaben[key])
    assert art in ("success", "warning", "info") and "nan" not in text
    zeilen = D.zeilen_regeln(aufgaben[key])
    assert len(zeilen) == len(aufgaben[key]["regeln"])
    assert any(z["beste gebaute"] == "ja" for z in zeilen)
