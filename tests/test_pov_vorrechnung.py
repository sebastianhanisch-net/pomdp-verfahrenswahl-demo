"""Vorrechnen: die gespeicherten Werte lassen sich nachrechnen; ein abgebrochener Lauf wird fortgesetzt."""
import json

import pytest

import pov_constants as C
import pov_daten as D
import pov_klammer as kl
import pov_regeln as rg
import pov_vorrechnen as V

KLEIN = ["tiger1", "tiger10", "gang4", "gang4_streng"]


def nachrechnen(key, aufgaben, namen):
    plan = rg.Bauplan(rg.aufgabe(C.AUFGABEN[key]["spez"]))
    for n in namen:
        e, alt = plan.rechne(n), aufgaben[key]["regeln"][n]
        if alt.get("exakt") is False:
            # nur gesuchte Fenster: bei Gleichständen plattformabhängig, deshalb nur als Schranke
            assert e["wert"] <= aufgaben[key]["v_stern"] + 1e-3, (key, n)
        elif alt["res"] is not None and alt["res"] <= 1e-4:
            assert e["wert"] == pytest.approx(alt["wert"], abs=1e-6), (key, n)


@pytest.mark.parametrize("key", ["tiger1", "tiger10"])
def test_tiger_exakt_wiederholt(aufgaben, key):
    nachrechnen(key, aufgaben, ["blind", "qmdp", "mls", "einmal", "pbvi50_s1", "o3", "ao1"])
    P = rg.aufgabe(C.AUFGABEN[key]["spez"])
    assert kl.qmdp_schranke(P) == pytest.approx(aufgaben[key]["qmdp_schranke"], abs=1e-6)
    assert kl.fib_schranke(P) == pytest.approx(aufgaben[key]["fib"], abs=1e-6)


@pytest.mark.slow
@pytest.mark.parametrize("key", ["gang4", "gang4_streng"])
def test_gang_exakt_wiederholt(aufgaben, key):
    nachrechnen(key, aufgaben, ["blind", "qmdp", "pbvi50_s1", "pbvi50_s101", "o3", "ao2"])


@pytest.mark.slow
@pytest.mark.parametrize("spez", [("tiger", 0.9, 5.0), ("gang", 3, 2, 0.8, -30.0), ("zufall", 3, 3, 2, 0)])
def test_studie_stichprobe(studie, spez):
    """Drei Aufgaben der Studie neu gerechnet (V*, ohne Beobachtung, QMDP)."""
    satz = next(s for s in studie if s["spez"] == list(spez))
    P = rg.aufgabe(spez)
    L = rg.M.loese(P)
    assert L.ok and L.wert() == pytest.approx(satz["v_stern"], abs=2e-4)
    assert rg.M.wert_blind(P) == pytest.approx(satz["v_blind"], abs=2e-4)
    assert rg.bewerte(P, rg.M.pol_qmdp(P))["wert"] == pytest.approx(satz["regeln"]["qmdp"]["wert"], abs=2e-4)


def test_lauf_wird_fortgesetzt(tmp_path, monkeypatch, aufgaben):
    monkeypatch.setattr(V, "TEILE", tmp_path)
    V.aufgabe_rechnen("tiger1")
    zeilen = (tmp_path / "aufgaben.jsonl").read_text(encoding="utf-8").splitlines()
    V.aufgabe_rechnen("tiger1")                                    # zweiter Lauf: nichts Neues
    assert (tmp_path / "aufgaben.jsonl").read_text(encoding="utf-8").splitlines() == zeilen
    saetze = {json.loads(z)["regel"]: json.loads(z)["ergebnis"] for z in zeilen}
    assert list(saetze)[0] == "grenzen" and set(saetze) - {"grenzen"} == set(aufgaben["tiger1"]["regeln"])
    assert saetze["grenzen"]["v_stern"] == pytest.approx(aufgaben["tiger1"]["v_stern"], abs=1e-6)


def test_zusammen_meldet_fehlende_saetze(tmp_path, monkeypatch):
    monkeypatch.setattr(V, "TEILE", tmp_path / "leer")
    monkeypatch.setattr(V, "DATEN", tmp_path)
    with pytest.raises((SystemExit, StopIteration)):
        V.zusammen()


def test_studienregeln_enthalten_die_im_text_genutzten(studie):
    for s in studie:
        assert set(s["regeln"]) == set(V.studie_regeln(rg.aufgabe(s["spez"]), s["spez"]))


def test_studie_liste_passt(studie):
    assert [s["spez"] for s in studie] == V.studie_aufgaben()
    assert D.lade_studie_liste()["grenzen_cpu_sekunden"] == {"tiger": 20, "gang": 8, "zufall": 3}


@pytest.mark.parametrize("max_sek,max_vektoren,grund", [(60, 3, "groesse"), (0, 3000, "zeit")])
def test_abbruchgrund_wird_unterschieden(max_sek, max_vektoren, grund):
    L, g = V.loese_mit_grund(rg.aufgabe(("gang", 5, 4, 0.7, -30.0)), max_sek, max_vektoren)
    assert not L.ok and g == grund


def test_groessengrenze_passt_zum_kern():
    import inspect
    assert C.RASTER_MAX_KANDIDATEN == 40 * inspect.signature(rg.M.loese).parameters["max_vektoren"].default


def test_unbekannter_teil():
    with pytest.raises(SystemExit):
        V.main(["mond"])
