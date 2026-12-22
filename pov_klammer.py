"""Obere Schranken für das Optimum ohne exakte Lösung und die Klammerbreite (Dauerbetrieb, Abzinsung 0,95).

Drei obere Schranken für V*(b0), von grob zu eng:
  * QMDP-Schranke: max_a b0 . Q_MDP(., a) (so, als würde der Zustand nach einem Schritt bekannt).
  * FIB (Fast Informed Bound, Hauskrecht 2000): ein Vektor je Aktion, die Beobachtung wird schon berücksichtigt.
  * Punktschranke: V* ist konvex im Belief; aus oberen Werten an ausgewählten Beliefs und an den Ecken liefert die Sägezahn-Interpolation überall
    eine obere Schranke, ein Backup an den Punkten erhält diese Eigenschaft. Jede Zwischenstufe gilt. Ohne Suche (kein HSVI, kein SARSOP).
"""
import numpy as np

import rw_pomdp as M

GAMMA = M.GAMMA_DAUER


def qmdp_schranke(P):
    """max_a b0 . Q_MDP(., a)."""
    return float((P.b0 @ M.mdp_q(P)).max())


def fib_matrix(P, tol=1e-9, max_schritte=3000):
    """Q (S, A) mit q(s, a) = R(s, a) + gamma * Summe_o max_a' Summe_s' P(s', o | s, a) q(s', a'), Start bei Q_MDP (fällt monoton)."""
    Q = M.mdp_q(P)
    for _ in range(max_schritte):
        neu = P.R.copy()
        for a in range(P.A):
            for o in range(P.O):
                neu[:, a] += GAMMA * (P.M[a, o] @ Q).max(1)
        d = float(np.abs(neu - Q).max())
        Q = neu                                   # jede Zwischenstufe ist eine obere Schranke
        if d < tol:
            break
    return Q


def fib_schranke(P, Q=None):
    return float((P.b0 @ (fib_matrix(P) if Q is None else Q)).max())


def punkte_fuer_schranke(P, n):
    """Start-Belief, Ecken, unter QMDP erreichbare Beliefs (bis zur halben Zahl), Rest aus der PBVI-Punktmenge (Zufalls-Seed 1)."""
    gesehen, out = set(), []

    def dazu(b):
        k = tuple(np.round(b, 4))
        if k in gesehen:
            return False
        gesehen.add(k)
        out.append(np.asarray(b, float))
        return True

    dazu(P.b0)
    for s in range(P.S):
        dazu(np.eye(P.S)[s])
    pol = M.pol_qmdp(P)
    reihe, i = [P.b0], 0
    while i < len(reihe) and len(out) < n // 2:
        b = reihe[i]
        pr = pol(b[None, :], None)[0]
        for a in np.flatnonzero(pr > 0):
            for o in range(P.O):
                z = b @ P.M[a, o]
                if z.sum() > 1e-14 and len(out) < n // 2 and dazu(z / z.sum()):
                    reihe.append(z / z.sum())
        i += 1
    for b in M.pbvi_punkte(P, n, seed=1):
        if len(out) >= n:
            break
        dazu(b)
    return np.array(out)


def punktschranke(P, n, iterationen=500, tol=1e-6, info=None):
    """Obere Schranke für V*(b0) mit höchstens n Punkten. info (dict) erhält punkte und schritte."""
    Qf = fib_matrix(P)
    ecke = Qf.max(1)
    B = punkte_fuer_schranke(P, n)
    N = len(B)
    nach = np.einsum("is,aost->iaot", B, P.M)                # unnormierte Nachfolger (N, A, O, S)
    pw = nach.sum(3)
    ziel = np.where(pw[..., None] > 1e-14, nach / np.maximum(pw[..., None], 1e-300), B[:, None, None, :])
    X = np.vstack([B, ziel.reshape(-1, P.S)])
    phi = np.empty((len(X), N))
    for j in range(N):
        t = B[j] > 1e-12
        phi[:, j] = (X[:, t] / B[j, t]).min(1)
    ex, eb = X @ ecke, B @ ecke
    rw = B @ P.R
    v = np.minimum(eb, (B @ Qf).max(1))

    def oben(v):
        d = np.minimum(v - eb, 0.0)
        u = np.empty(len(X))
        for a in range(0, len(X), 4096):
            u[a:a + 4096] = ex[a:a + 4096] + np.minimum((phi[a:a + 4096] * d).min(1), 0.0)
        return u

    it = 0
    for it in range(1, iterationen + 1):
        u = oben(v)[N:].reshape(N, P.A, P.O)
        neu = np.minimum(v, (rw + GAMMA * (pw * u).sum(2)).max(1))
        d = float(np.abs(neu - v).max())
        v = neu
        if d < tol:
            break
    if info is not None:
        info.update(punkte=N, schritte=it)
    return float(min(v[0], oben(v)[0]))


def klammerbreite(oben, unten, v_blind):
    """(oben - unten) / (oben - V_blind). Liegt unten >= V_blind, ist der verfehlte Anteil g höchstens so groß. nan, wenn oben = V_blind."""
    nenner = oben - v_blind
    if nenner <= 1e-9:
        return float("nan")
    return max(0.0, oben - unten) / nenner
