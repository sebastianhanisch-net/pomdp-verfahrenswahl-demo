# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)
"""Welches Verfahren wann? Wegweiser durch das Entscheiden unter Teilbeobachtung. Interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Mit bekanntem Modell muss man die Regel nicht raten, solange sich die Regeln ausrechnen lassen: mehrere billige Regeln bauen, jede ausrechnen, die beste
nehmen. Eine punktbasierte obere Schranke sagt dazu, wie viel höchstens fehlt.

Lauffähig mit: streamlit run app.py
"""
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")

import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import streamlit as st

import pov_constants as C
import pov_daten as D
import pov_klammer as kl
import pov_regeln as rg
import pov_texte as T
import pov_wegweiser as W
from pov_bild import balken, baum, raster_gang, raster_zufall
from pov_layout import dunkles_design, kopf_css
from pov_presets import (AUFGABE_KEY, FAMILIE_KEY, FAMILIEN, MERKEN_KEY, MODELL_KEY, init_session_state_defaults, load_permalink_settings, sidebar_presets,
                         sync_query_params)

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title=f"{C.KURZ_TITEL} – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner=False)
def _daten():
    return D.lade_aufgaben(), D.lade_studie(), D.lade_gross(), D.lade_raster()


@st.cache_data(show_spinner="Tiger wird nachgerechnet ...")
def _hand_live():
    """Die Handinstanz mit dem Kern (unter einer Sekunde)."""
    P = rg.aufgabe(C.AUFGABEN["tiger1"]["spez"])
    Qf = kl.fib_matrix(P)
    qmdp = rg.bewerte(P, rg.M.pol_qmdp(P))["wert"]
    punkt = kl.punktschranke(P, 60, tol=1e-9)
    return {"qmdp": qmdp, "fib": kl.fib_schranke(P, Qf), "punkt": punkt, "breite": kl.klammerbreite(punkt, qmdp, -20.0)}


aufgaben, studie, gross, raster = _daten()
dunkel = dunkles_design()

st.html(kopf_css(dunkel))
with st.container(key="kopf"):
    st.title(T.TITEL)

st.markdown(T.EINLEITUNG)
st.caption(T.REIHE)

with st.expander("So funktioniert die Frage", expanded=True):
    st.markdown(T.SO_FUNKTIONIERT)

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()

reiter1, reiter2, reiter3 = st.tabs(["Der Wegweiser", "Jede Regel ausgerechnet", "Wann geht es exakt?"])

with reiter1:
    st.markdown("**Was mache ich mit meiner Aufgabe?**")
    spalte1, spalte2 = st.columns(2)
    modell = spalte1.radio("Kennst du das Modell?", list(W.MODELL_OPTIONEN), format_func=W.MODELL_OPTIONEN.get, key=MODELL_KEY)
    merken = spalte2.radio("Darf die Regel sich mehr merken als die letzten Schritte?", list(W.MERKEN_OPTIONEN), format_func=W.MERKEN_OPTIONEN.get,
                           key=MERKEN_KEY, disabled=modell == W.MODELL_NEIN,
                           help="Ohne Modell ausgegraut: gemessen ist dort nur das Lernen auf einem Fenster.")
    blatt = W.blatt(modell, merken)
    st.plotly_chart(baum(blatt, dunkel), width="stretch", key=f"baum_{blatt}", config={"displayModeBar": False})
    ueberschrift, absaetze = T.blatt_text(blatt, studie)
    st.subheader(ueberschrift)
    for absatz in absaetze:
        st.markdown(absatz)
    if blatt == "regeln":
        st.caption(T.SCHWELLE_HINWEIS)

with reiter2:
    st.markdown("**Welche Regel ist hier die beste, und wie viel fehlt höchstens?**")
    aufgabe = st.selectbox("Aufgabe", list(C.AUFGABEN), format_func=lambda k: C.AUFGABEN[k]["name"], key=AUFGABE_KEY)
    satz = aufgaben[aufgabe]
    art, text = D.urteil(aufgabe, satz)
    getattr(st, art)(text)
    st.plotly_chart(balken(satz, dunkel), width="stretch", key=f"balken_{aufgabe}", config={"displayModeBar": False})
    i = D.info(satz)
    st.caption("Grün: beste gebaute Regel (bei Gleichstand mehrere). Blau: Regeln auf dem Belief. Braun: Fenster. Schraffiert (orange): nur simuliert, "
               "mit Standardfehler, nimmt an der Wahl nicht teil. Grünes Band: was zwischen der besten Regel und der oberen Grenze noch fehlen kann. "
               f"Die Punktschranke ist die obere Grenze. Gröbere Schranken zum Vergleich: FIB {D.zahl(satz['fib'])} (Klammerbreite {D.zahl(i['breite_fib'])}), "
               f"QMDP-Schranke {D.zahl(satz['qmdp_schranke'])} ({D.zahl(i['breite_qmdp'])}).")
    spanne = T.spanne_satz(satz)
    if spanne:
        st.markdown(spanne)
    if i["nur_sim"]:
        knoten = f"{C.MAX_KNOTEN:,}".replace(",", " ")
        st.markdown(f"Nicht ausrechenbar (mehr als {knoten} Belief-Zustände): {len(i['nur_sim'])} Regeln.")
    with st.expander("Alle Regeln als Tabelle"):
        st.dataframe(D.zeilen_regeln(satz), hide_index=True, width="stretch")
        st.caption("Ertrag = abgezinste Summe der Belohnungen ab dem Start ohne Vorwissen. Belief-Raster: auf wie viel die Beliefs zusammengelegt wurden "
                   "(„exakt“: Fenster). PBVI: Punkte und Punktmenge (Zufalls-Seed). Die Einmal-Regel gibt es nur beim Tiger (dort ist Hören reine Information).")
    st.info(f"{T.auswahl_satz(studie)} {T.klammer_satz(studie, gross)}")

with reiter3:
    st.markdown("**Sagt die Größe, ob der Computer fertig wird?**")
    familie = st.radio("Familie", list(FAMILIEN), format_func={"gang": "Gang, Ziel an der Wand", "zufall": "Zufallsaufgaben (3 Aktionen)"}.get,
                       key=FAMILIE_KEY, horizontal=True)
    if familie == "gang":
        st.plotly_chart(raster_gang(raster), width="stretch", key="raster_gang", config={"displayModeBar": False})
        st.markdown(T.raster_satz_gang(raster))
        st.markdown(T.raster_satz_groesser(raster))
        st.caption(T.raster_legende_gang(raster))
    else:
        st.plotly_chart(raster_zufall(raster), width="stretch", key="raster_zufall", config={"displayModeBar": False})
        st.markdown(T.raster_satz_zufall(raster))
        st.caption("Feld: gelöst / gerechnet (Zeitgrenze 5 s je Aufgabe, dazu die Größengrenze des Lösers). Je dunkler grün, desto mehr gelöst.")
    st.caption(f"Gespeicherte Messung vom {raster['stand']}, {raster['rechner']}, {raster['einheit']}; wird hier nicht neu gerechnet.")
    st.info(T.RASTER_HINWEIS)

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(T.GRENZEN)

with st.expander("Fachteil: Schranken, Klammer, Messungen, Handrechnung"):
    st.markdown(T.FACHTEIL_SCHRANKEN)
    st.markdown(f"**Alle {len(studie)} kleinen Aufgaben: verfehlter Anteil g ≤ 0,01** (in Klammern: schlechter als ohne Beobachtung)")
    st.dataframe(T.studie_tabelle(studie), hide_index=True, width="stretch")
    st.caption(T.fenster_suche_satz(studie))
    st.markdown("**Mehrere Regeln bauen, die beste nehmen** (immer mit „ohne Beobachtung“)")
    st.dataframe(T.mengen_tabelle(studie), hide_index=True, width="stretch")
    st.markdown("**Was sagt die Klammer ohne Optimum?** Untere Grenze: beste gebaute Regel (Punktmenge 1).")
    st.dataframe(T.klammer_tabelle(studie), hide_index=True, width="stretch")
    st.markdown(f"**Die {len(gross)} großen Aufgaben** (ohne Fenster: QMDP, Most-likely-State, PBVI {C.PBVI_N_GROSS} mit den Punktmengen 1, 101 und 2)")
    st.dataframe(T.gross_tabelle(gross), hide_index=True, width="stretch")
    st.markdown(T.FACHTEIL_GLEICHSTAND)
    st.markdown(T.fachteil_hand(_hand_live()))

st.markdown("---")
st.caption(T.FOOTER)

sync_query_params()
