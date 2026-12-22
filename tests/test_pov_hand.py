"""Handinstanz Tiger (Hörgüte 0,85, Hören kostet 1, Dauerbetrieb 0,95) in Brüchen, gegen die Module der Demo."""
from fractions import Fraction as F

import pytest

import pov_klammer as kl
import pov_regeln as rg
import rw_pomdp as M

g, q, c = F(19, 20), F(17, 20), F(1)
gewinn, strafe = F(10), F(-100)

V_BLIND = -c / (1 - g)
V_MDP = gewinn / (1 - g)
S_QMDP = max(-c + g * V_MDP, (gewinn + strafe) / 2 + g * V_MDP)
X = (-c + g * gewinn) / (1 - g * g)                         # FIB: Wert des Hör-Vektors
S_FIB = max(X, (gewinn + strafe) / 2 + g * X)
V_MLS = (gewinn + strafe) / 2 / (1 - g)
V_EINMAL = (-c + g * (q * gewinn + (1 - q) * strafe)) / (1 - g * g)
W2 = q * q + (1 - q) ** 2
P2 = q * q / W2
R2 = P2 * gewinn + (1 - P2) * strafe
W_GLEICH = q * q + (1 - q) * (1 - q)
A, B = g * W_GLEICH, g * (1 - W_GLEICH)
V_VORSPRUNG2 = (-c + g * (-c + A * R2)) / (1 - g * (A * g + B))


@pytest.fixture(scope="module")
def tiger():
    return rg.aufgabe(("tiger", 0.85, 1.0))


def test_brueche():
    assert (V_BLIND, V_MDP, S_QMDP) == (-20, 200, 189)
    assert S_FIB == F(3400, 39)
    assert V_MLS == -900
    assert V_EINMAL == F(-2870, 39)
    assert V_VORSPRUNG2 == F(4063900, 209789)


def test_schranken_gegen_hand(tiger):
    assert kl.qmdp_schranke(tiger) == pytest.approx(float(S_QMDP), abs=1e-6)
    assert kl.fib_schranke(tiger) == pytest.approx(float(S_FIB), abs=1e-6)
    assert M.wert_mdp(tiger) == pytest.approx(float(V_MDP), abs=1e-6)


def test_regeln_gegen_hand(tiger):
    plan = rg.Bauplan(tiger)
    for name, hand in (("blind", V_BLIND), ("qmdp", V_VORSPRUNG2), ("mls", V_MLS), ("einmal", V_EINMAL)):
        assert plan.rechne(name)["wert"] == pytest.approx(float(hand), abs=2e-4), name
    regeln = {n: plan.rechne(n) for n in ("blind", "qmdp", "mls", "einmal")}
    assert rg.beste(regeln)[1] == ["qmdp"]


def test_hoeren_ist_bei_vorsprung_eins_besser_als_oeffnen():
    # P(falsche Tür) 3/20 bzw. 9/298 gegen die QMDP-Schwelle (10 + c) / 110 = 1/10
    assert 1 - q == F(3, 20) > F(1, 10) > 1 - P2 == F(9, 298)


def test_klammer_und_satz(tiger):
    breite_fib = (S_FIB - V_VORSPRUNG2) / (S_FIB - V_BLIND)
    breite_qmdp = (S_QMDP - V_VORSPRUNG2) / (S_QMDP - V_BLIND)
    assert (breite_fib, breite_qmdp) == (F(132725, 209789), F(170269, 209789))
    assert kl.klammerbreite(float(S_FIB), float(V_VORSPRUNG2), float(V_BLIND)) == pytest.approx(float(breite_fib), abs=1e-9)
    punkt = kl.punktschranke(tiger, 60, tol=1e-9)
    assert punkt == pytest.approx(float(V_VORSPRUNG2), abs=1e-4)       # 19,37 ist das Optimum
    assert punkt >= float(V_VORSPRUNG2) - 1e-5
    assert kl.klammerbreite(punkt, float(V_VORSPRUNG2), float(V_BLIND)) < 1e-5


def test_klammerbreite_ohne_beobachtungswert_ist_nan():
    assert kl.klammerbreite(1.0, 1.0, 1.0) != kl.klammerbreite(1.0, 1.0, 1.0)
    assert kl.klammerbreite(2.0, 2.5, 0.0) == 0.0
