"""Wahl der besten Regel, Regelliste, Simulation und der Fall „nicht ausrechenbar“."""
import numpy as np
import pytest

import pov_constants as C
import pov_regeln as rg


def e(wert, res=1e-4):
    return {"wert": wert, "res": res, "sim": None, "se": None}


def test_beste_nennt_gleichstaende_bei_feinem_raster():
    wert, namen = rg.beste({"a": e(10.0), "b": e(9.9995), "c": e(9.99), "d": e(1.0)})
    assert wert == 10.0 and namen == ["a", "b"]


def test_beste_nimmt_bei_grobem_raster_die_groessere_toleranz():
    wert, namen = rg.beste({"a": e(10.0, 1e-2), "b": e(9.95, 1e-2), "c": e(9.8, 1e-4)})
    assert wert == 10.0 and namen == ["a", "b"]


def test_beste_uebergeht_nur_simulierte_regeln():
    sim = {"wert": None, "res": None, "sim": 99.0, "se": 1.0}
    assert rg.beste({"a": sim, "b": e(1.0)}) == (1.0, ["b"])
    assert rg.beste({"a": sim}) == (None, [])


def test_mehr_regeln_machen_die_beste_nie_schlechter(aufgaben):
    for satz in aufgaben.values():
        namen = list(satz["regeln"])
        bisher = -np.inf
        for k in range(1, len(namen) + 1):
            wert, _ = rg.beste({n: satz["regeln"][n] for n in namen[:k]})
            if wert is not None:
                assert wert >= bisher
                bisher = wert


def test_regelliste_einmal_nur_beim_tiger():
    assert "einmal" in rg.regel_liste(rg.aufgabe(("tiger", 0.85, 1.0)), 50)
    assert "einmal" not in rg.regel_liste(rg.aufgabe(("gang", 4, 3, 0.9, -30.0)), 50)


def test_jede_regel_hat_einen_namen(aufgaben):
    for satz in aufgaben.values():
        namen = [rg.regel_name(k) for k in satz["regeln"]]
        assert len(set(namen)) == len(namen)


def test_unbekannte_aufgabe():
    with pytest.raises(ValueError):
        rg.aufgabe(("mond", 1))


def test_nicht_ausrechenbar_heisst_simulation(monkeypatch):
    monkeypatch.setattr(C, "MAX_KNOTEN", 3)
    P = rg.aufgabe(("tiger", 0.85, 1.0))
    erg = rg.bewerte(P, rg.M.pol_qmdp(P))
    assert erg["wert"] is None and erg["sim"] is not None and erg["se"] > 0


@pytest.mark.slow
def test_simulation_trifft_den_exakten_wert():
    P = rg.aufgabe(("gang", 4, 3, 0.9, -30.0))
    pol = rg.M.pol_qmdp(P)
    exakt = rg.bewerte(P, pol)["wert"]
    mittel, se = rg.simuliere(P, pol)
    assert abs(mittel - exakt) < 4 * se


def test_simulation_ist_wiederholbar():
    P = rg.aufgabe(("tiger", 0.85, 1.0))
    pol = rg.M.pol_qmdp(P)
    assert rg.simuliere(P, pol, laeufe=50, schritte=20) == rg.simuliere(P, pol, laeufe=50, schritte=20)
