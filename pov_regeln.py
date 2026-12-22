"""Die Regeln bauen und bewerten.

Jede Regel wird als endlicher Regler gebaut und ihr Ertrag exakt berechnet (lineares System). Entstehen mehr als MAX_KNOTEN Belief-Knoten, gibt es
keinen exakten Wert, sondern nur eine Schätzung durch Simulation mit Standardfehler. Eine Simulation ist keine sichere untere Schranke und nimmt
an der Wahl der besten Regel nicht teil.
"""
import time

import numpy as np

import rw_pomdp as M
import rw_rng as rng

import pov_constants as C

STROM_SIM_ZUSTAND, STROM_SIM_AKTION, STROM_SIM_BEOBACHTUNG = 101, 102, 103


def aufgabe(spez):
    """spez: ("tiger", q, c) | ("gang", n, ziel, q, fehl) | ("zufall", S, A, O, instanz)."""
    art = spez[0]
    if art == "tiger":
        return M.tiger(q=spez[1], c=spez[2])
    if art == "gang":
        _, n, ziel, q, fehl = spez
        return M.gang(n=n, ziel=ziel, q=q, fehl=fehl)
    if art == "zufall":
        _, S, A, O, instanz = spez
        return M.zufalls_pomdp(instanz, S, A, O)
    raise ValueError(f"unbekannte Aufgabe: {spez}")


def simuliere(P, pol, laeufe=C.SIM_LAEUFE, schritte=C.SIM_SCHRITTE, seed=C.SIM_SEED, gamma=M.GAMMA_DAUER):
    """Mittelwert und Standardfehler des abgezinsten Ertrags über `laeufe` Läufe, nach `schritte` Schritten abgeschnitten. Nur eine Schätzung."""
    lauf = np.arange(laeufe)
    B = np.tile(P.b0, (laeufe, 1))
    s = rng.auswahl(seed, STROM_SIM_ZUSTAND, lauf, 0, np.tile(P.b0, (laeufe, 1)))
    ertrag = np.zeros(laeufe)
    g = 1.0
    for t in range(schritte):
        a = rng.auswahl(seed, STROM_SIM_AKTION, lauf, t, pol(B, None))
        ertrag += g * P.R[s, a]
        g *= gamma
        s = rng.auswahl(seed, STROM_SIM_ZUSTAND, lauf, t + 1, P.T[a, s])
        o = rng.auswahl(seed, STROM_SIM_BEOBACHTUNG, lauf, t, P.Z[a, s])
        neu = np.empty_like(B)
        for akt in range(P.A):
            w = a == akt
            neu[w] = B[w] @ P.T[akt]
        neu *= P.Z[a, :, o]
        B = neu / neu.sum(1, keepdims=True)
    return float(ertrag.mean()), float(ertrag.std(ddof=1) / np.sqrt(laeufe))


def bewerte(P, pol, sim=True):
    """Exakter Wert des Reglers von pol; wenn er mehr als MAX_KNOTEN Knoten braucht: Schätzung durch Simulation."""
    info = {}
    try:
        return {"wert": M.wert_politik(P, pol, max_knoten=C.MAX_KNOTEN, info=info), "res": info["aufloesung"], "knoten": info["knoten"],
                "sim": None, "se": None}
    except M.Grenze:
        if not sim:
            return {"wert": None, "res": None, "knoten": None, "sim": None, "se": None}
        m, se = simuliere(P, pol)
        return {"wert": None, "res": None, "knoten": None, "sim": m, "se": se}


def zaehlbar(P, inhalt, k):
    """Lässt sich jede Belegung der vollen Fenster aufzählen (höchstens 20 000)?"""
    basis = P.O if inhalt == "O" else P.A * P.O
    return basis ** k < 40 and P.A ** (basis ** k) <= 20_000


def fenster(P, inhalt, k, vorher=None, qpol=None):
    """Beste deterministische Regel auf dem Fenster (Startfenster eigen). Bis 20 000 Belegungen aufgezählt (e), sonst lokal gesucht (u):
    Startpunkte aus der QMDP-Regel und aus dem kürzeren Fenster. Gibt (Ergebnis, Fenster-Objekt)."""
    voll = zaehlbar(P, inhalt, k)
    vorschlaege = []
    if not voll:
        vorschlaege.append(M.fenster_vorschlag(P, k, qpol or M.pol_qmdp(P), inhalt))
        if vorher is not None:
            vorschlaege.append(M.fenster_erweitern(P, vorher, inhalt))
    F = M.beste_fenster(P, k, inhalt=inhalt, vorschlaege=vorschlaege, neustarts=4 if voll else 1, paare_bis=8)
    return {"wert": F.wert, "res": 0.0, "knoten": F.regler.n, "sim": None, "se": None, "exakt": bool(F.exakt)}, F


def punktloesung(P, n, seed):
    return M.pbvi(P, M.pbvi_punkte(P, n, seed=seed), max_schritte=2000)


def regel_art(schluessel):
    """"blind", "belief", "fenster" für die Darstellung."""
    if schluessel == "blind":
        return "blind"
    return "fenster" if schluessel in C.FENSTER else "belief"


def regel_name(schluessel):
    """Anzeigename einer Regel."""
    fest = {"blind": "ohne Beobachtung (blind)", "qmdp": "QMDP", "mls": "Most-likely-State", "einmal": "Einmal-Regel",
            "o1": "Fenster: letzte Meldung", "o2": "Fenster: letzte 2 Meldungen", "o3": "Fenster: letzte 3 Meldungen",
            "ao1": "Fenster: letztes Paar (Aktion, Meldung)", "ao2": "Fenster: letzte 2 Paare (Aktion, Meldung)"}
    if schluessel in fest:
        return fest[schluessel]
    kopf, seed = schluessel.rsplit("_s", 1)
    if kopf.startswith("marke"):
        return f"PBVI {kopf[5:]}, bester Vektor (Menge {seed})"
    return f"PBVI {kopf[4:]} (Menge {seed})"


def regel_liste(P, pbvi_n, mengen=C.PUNKTMENGEN, fensterregeln=True, einmal=None):
    """Schlüssel aller gebauten Regeln für die Aufgabe (Einmal-Regel nur, wenn Aktion 0 eine reine Informationsaktion ist: beim Tiger)."""
    out = ["blind", "qmdp", "mls"]
    if einmal if einmal is not None else P.name.startswith("tiger"):
        out.append("einmal")
    for seed in mengen:
        out += [f"pbvi{pbvi_n}_s{seed}", f"marke{pbvi_n}_s{seed}"]
    if fensterregeln:
        out += list(C.FENSTER)
    return out


class Bauplan:
    """Baut und bewertet die Regeln einer Aufgabe; PBVI-Lösungen und Fenster werden wiederverwendet."""

    def __init__(self, P):
        self.P = P
        self._pbvi = {}
        self._fenster = {}

    def rechne(self, schluessel):
        """Ergebnis einer Regel als dict (wert, res, knoten, sim, se, cpu)."""
        P = self.P
        t0 = time.process_time()
        if schluessel == "blind":
            L = M.loese(M.ohne_beobachtung(P))
            if not L.ok:
                raise M.Grenze("Optimum ohne Beobachtung nicht fertig")
            e = {"wert": L.wert(), "res": 1e-4, "knoten": None, "sim": None, "se": None}
        elif schluessel == "qmdp":
            e = bewerte(P, M.pol_qmdp(P))
        elif schluessel == "mls":
            e = bewerte(P, M.pol_mls(P))
        elif schluessel == "einmal":
            e = bewerte(P, M.pol_einmal(P))
        elif schluessel in C.FENSTER:
            inhalt, k = C.FENSTER[schluessel]
            vorher = self._fenster.get((inhalt, k - 1))
            if vorher is None and k > 1 and not zaehlbar(P, inhalt, k):          # Startpunkt: das kürzere Fenster (z. B. nach Fortsetzung)
                _, vorher = fenster(P, inhalt, k - 1)
            e, F = fenster(P, inhalt, k, vorher)
            self._fenster[(inhalt, k)] = F
        else:
            kopf, seed = schluessel.rsplit("_s", 1)
            marke = kopf.startswith("marke")
            n = int(kopf[5:] if marke else kopf[4:])
            if (n, seed) not in self._pbvi:
                self._pbvi[(n, seed)] = punktloesung(P, n, int(seed))
            pb = self._pbvi[(n, seed)]
            e = bewerte(P, pb.politik_marke if marke else pb.politik)
            e["punkte"] = int(len(pb.punkte))
            e["stehen"] = bool(pb.ok)
        e["cpu"] = round(time.process_time() - t0, 3)
        return e


def beste(regeln):
    """Beste gebaute Regel(n) unter den exakt bewerteten. regeln: {Schlüssel: Ergebnis}. Gibt (Wert, [Schlüssel]) oder (None, []).
    Gleichauf: höchstens 0,001 Ertragspunkte Abstand bei feinem Belief-Raster (bis 0,001), sonst höchstens 0,1."""
    exakt = {k: e for k, e in regeln.items() if e.get("wert") is not None}
    if not exakt:
        return None, []
    top = max(exakt, key=lambda k: exakt[k]["wert"])
    hoch = exakt[top]["wert"]

    def tol(e):
        grob = max(e.get("res") or 0.0, exakt[top].get("res") or 0.0)
        return C.TOL_GLEICH_FEIN if grob <= C.RASTER_FEIN + 1e-12 else C.TOL_GLEICH_GROB

    return hoch, [k for k, e in exakt.items() if hoch - e["wert"] <= tol(e)]


def verfehlt(wert, v_stern, v_blind, mindest=1.0):
    """g = (V* - V) / (V* - V_blind); nan, wenn die Beobachtung höchstens `mindest` wert ist."""
    return M.anteil_verfehlt(wert, v_stern, v_blind, mindest)
