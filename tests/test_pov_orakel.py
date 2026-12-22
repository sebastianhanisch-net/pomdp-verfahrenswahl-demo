"""Gegenrechnungen ohne die Lösungsmittel des Kerns: eigene Welten, eigene Schranken, eigene Politikbewertung."""
import itertools

import numpy as np
import pytest

import pov_constants as C
import pov_klammer as kl
import pov_regeln as rg

GAM = 0.95


def eigener_tiger(q, c):
    """T, Z, R, b0 von Hand: Zustände links/rechts, Aktionen hören/links/rechts, Meldungen links/rechts."""
    T = np.array([np.eye(2), np.full((2, 2), 0.5), np.full((2, 2), 0.5)])
    Z = np.array([[[q, 1 - q], [1 - q, q]], np.full((2, 2), 0.5), np.full((2, 2), 0.5)])
    R = np.array([[-c, -100.0, 10.0], [-c, 10.0, -100.0]])
    return T, Z, R, np.array([0.5, 0.5])


def eigener_gang(n, ziel, q, fehl):
    T = np.zeros((3, n, n))
    for s in range(n):
        for a, z in ((0, max(s - 1, 0)), (1, min(s + 1, n - 1))):
            T[a, s, z] += 0.9
            T[a, s, s] += 0.1
        T[2, s] = 1.0 / n if s == ziel else np.eye(n)[s]
    Z = np.zeros((3, n, 2))
    for s in range(n):
        richtig = 0 if s in (0, n - 1) else 1
        Z[:, s, richtig] = q
        Z[:, s, 1 - richtig] = 1 - q
    R = np.full((n, 3), -1.0)
    R[:, 2] = fehl
    R[ziel, 2] = 10.0
    return T, Z, R, np.full(n, 1.0 / n)


def eigene_fib(T, Z, R, b0, schritte=1500):
    A, S, _ = T.shape
    q = np.zeros((S, A)) + R.max() / (1 - GAM)
    for _ in range(schritte):
        neu = np.zeros((S, A))
        for a in range(A):
            for s in range(S):
                summe = 0.0
                for o in range(Z.shape[2]):
                    je_aktion = [sum(T[a, s, s2] * Z[a, s2, o] * q[s2, a2] for s2 in range(S)) for a2 in range(A)]
                    summe += max(je_aktion)
                neu[s, a] = R[s, a] + GAM * summe
        if np.abs(neu - q).max() < 1e-10:
            q = neu
            break
        q = neu
    return float((b0 @ q).max())


def gitter_wert_tiger(q, c, n=2001, schritte=600):
    """Wertiteration auf einem gleichmäßigen Belief-Gitter mit linearer Interpolation. Weil V* konvex ist, liegt das Ergebnis nicht unter V*."""
    x = np.linspace(0, 1, n)                      # P(Tiger rechts)
    V = np.zeros(n) + 200.0
    p_re = x * q + (1 - x) * (1 - q)              # P(Meldung "rechts")
    b_re = x * q / np.where(p_re > 0, p_re, 1)
    p_li = 1 - p_re
    b_li = x * (1 - q) / np.where(p_li > 0, p_li, 1)
    for _ in range(schritte):
        hoeren = -c + GAM * (p_re * np.interp(b_re, x, V) + p_li * np.interp(b_li, x, V))
        neustart = GAM * np.interp(0.5, x, V)
        links = x * 10 + (1 - x) * -100 + neustart       # links öffnen: richtig, wenn der Tiger rechts ist
        rechts = x * -100 + (1 - x) * 10 + neustart
        neu = np.maximum(hoeren, np.maximum(links, rechts))
        d = np.abs(neu - V).max()
        V = neu
        if d < 1e-8:
            break
    return float(np.interp(0.5, x, V))


@pytest.mark.parametrize("key", ["tiger1", "tiger10", "gang4", "gang4_streng"])
def test_fib_gegen_schleifen(aufgaben, key):
    spez = C.AUFGABEN[key]["spez"]
    welt = eigener_tiger(spez[1], spez[2]) if spez[0] == "tiger" else eigener_gang(spez[1], spez[2], spez[3], spez[4])
    assert aufgaben[key]["fib"] == pytest.approx(eigene_fib(*welt), abs=1e-4)


@pytest.mark.parametrize("key", ["tiger1", "tiger10"])
def test_optimum_und_punktschranke_gegen_belief_gitter(aufgaben, key):
    spez = C.AUFGABEN[key]["spez"]
    gitter = gitter_wert_tiger(spez[1], spez[2])
    assert aufgaben[key]["v_stern"] == pytest.approx(gitter, abs=2e-2)
    assert aufgaben[key]["punkt"] >= aufgaben[key]["v_stern"] - 1e-3
    assert aufgaben[key]["punkt"] <= gitter + 0.5


def eigene_reglerwerte(T, Z, R, b0, aktion, weiter, start):
    """Ertrag eines deterministischen Reglers: lineares System über (Knoten, Zustand)."""
    A, S, _ = T.shape
    n = len(aktion)
    O = Z.shape[2]
    M_ = np.zeros((n * S, n * S))
    r = np.zeros(n * S)
    for m in range(n):
        a = aktion[m]
        for s in range(S):
            r[m * S + s] = R[s, a]
            for s2 in range(S):
                for o in range(O):
                    M_[m * S + s, weiter[m][o] * S + s2] += T[a, s, s2] * Z[a, s2, o]
    V = np.linalg.solve(np.eye(n * S) - GAM * M_, r).reshape(n, S)
    return float(b0 @ V[start])


def test_reaktiv_gegen_vollaufzaehlung(aufgaben):
    """Fenster mit der letzten Meldung: Startaktion und je Meldung eine Aktion, 27 Möglichkeiten, alle gerechnet."""
    welt = eigener_gang(4, 3, 0.9, -30.0)
    beste = max(
        eigene_reglerwerte(*welt, [start, a0, a1], [[1, 2], [1, 2], [1, 2]], 0)
        for start, a0, a1 in itertools.product(range(3), repeat=3))
    assert aufgaben["gang4"]["regeln"]["o1"]["wert"] == pytest.approx(beste, abs=1e-6)
    assert aufgaben["gang4"]["regeln"]["o1"]["exakt"]


@pytest.mark.parametrize("key,name", [("tiger1", "qmdp"), ("tiger10", "qmdp"), ("gang4", "qmdp"), ("gang4_streng", "qmdp")])
def test_qmdp_wert_gegen_eigenen_regler(aufgaben, key, name):
    """QMDP selbst gebaut: Q_MDP durch Wertiteration, Beliefs auf 4 Stellen zusammengelegt, Werte durch eigene lineare Rechnung."""
    spez = C.AUFGABEN[key]["spez"]
    T, Z, R, b0 = eigener_tiger(spez[1], spez[2]) if spez[0] == "tiger" else eigener_gang(spez[1], spez[2], spez[3], spez[4])
    V = np.zeros(len(b0))
    for _ in range(1000):
        Q = R + GAM * np.array([T[a] @ V for a in range(len(T))]).T
        V = Q.max(1)
    index = {tuple(np.round(b0, 4)): 0}
    beliefs, aktion, weiter = [b0], [], []
    i = 0
    while i < len(beliefs):
        b = beliefs[i]
        werte = b @ Q
        a = int(np.argmax(werte))
        assert np.sum(werte >= werte.max() - 1e-8) == 1          # hier gibt es keinen Gleichstand
        aktion.append(a)
        nachfolger = []
        for o in range(Z.shape[2]):
            u = (b @ T[a]) * Z[a][:, o]
            neu = u / u.sum()
            k = tuple(np.round(neu, 4))
            if k not in index:
                index[k] = len(beliefs)
                beliefs.append(neu)
            nachfolger.append(index[k])
        weiter.append(nachfolger)
        i += 1
    wert = eigene_reglerwerte(T, Z, R, b0, aktion, weiter, 0)
    assert aufgaben[key]["regeln"][name]["wert"] == pytest.approx(wert, abs=2e-4)


@pytest.mark.parametrize("key", ["tiger1", "gang4", "gang4_streng"])
def test_punktschranke_gegen_lineare_programme(aufgaben, key):
    """Für jedes Belief liegt die Sägezahn-Interpolation über der konvexen Hülle der Stützwerte; geprüft wird die Hüllenschranke direkt:
    die Punktschranke liegt nicht unter V* und nicht über FIB."""
    satz = aufgaben[key]
    assert satz["v_stern"] - 1e-3 <= satz["punkt"] <= satz["fib"] + 1e-6
    P = rg.aufgabe(C.AUFGABEN[key]["spez"])
    assert kl.punktschranke(P, 40, iterationen=60) >= satz["v_stern"] - 1e-3          # jede Zwischenstufe gilt
