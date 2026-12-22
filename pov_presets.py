"""Regler, Permalink und Presets."""
import streamlit as st

import pov_constants as C
import pov_wegweiser as W

MODELL_KEY = "modell_radio"
MERKEN_KEY = "merken_radio"
AUFGABE_KEY = "aufgabe_select"
FAMILIE_KEY = "familie_radio"
FAMILIEN = ("gang", "zufall")

PRESETS = {
    "Modell bekannt": {"modell": W.MODELL_JA, "merken": W.MERKEN_JA, "aufgabe": "tiger1", "familie": "gang"},
    "Modell unbekannt": {"modell": W.MODELL_NEIN, "merken": W.MERKEN_JA, "aufgabe": "gang4", "familie": "gang"},
    "Eine Punktmenge reicht nicht": {"modell": W.MODELL_JA, "merken": W.MERKEN_JA, "aufgabe": "gang4_streng", "familie": "gang"},
    "Große Aufgabe": {"modell": W.MODELL_JA, "merken": W.MERKEN_JA, "aufgabe": "gang12", "familie": "zufall"},
}
PRESET_HELP = {
    "Modell bekannt": "Tiger: die billige Regel QMDP erreicht das Optimum, und eine Schranke zeigt das.",
    "Modell unbekannt": "Ohne Modell bleibt das Lernen auf einem Fenster; Beispielaufgabe: der Gang mit 4 Zellen.",
    "Eine Punktmenge reicht nicht": "Gang mit strengem Abliefern: dieselbe Methode mit drei Punktmengen, drei verschiedene Erträge.",
    "Große Aufgabe": "12 Zellen: kein Optimum, breite Klammer.",
}
STANDARD = "Modell bekannt"

# Preset-Feld -> (Schlüssel im Session State, erlaubte Werte, Name in der Adresszeile)
SETTING_SPECS = {
    "modell": (MODELL_KEY, list(W.MODELL_OPTIONEN), "m"),
    "merken": (MERKEN_KEY, list(W.MERKEN_OPTIONEN), "g"),
    "aufgabe": (AUFGABE_KEY, list(C.AUFGABEN), "a"),
    "familie": (FAMILIE_KEY, list(FAMILIEN), "f"),
}


def init_session_state_defaults():
    for feld, (schluessel, _, _) in SETTING_SPECS.items():
        if schluessel not in st.session_state:
            st.session_state[schluessel] = PRESETS[STANDARD][feld]


def lies_wert(text, erlaubt):
    """Text aus der Adresszeile: nur erlaubte Werte, sonst None."""
    return text if text in erlaubt else None


def load_permalink_settings():
    """Einmal je Sitzung: Werte aus der Adresszeile übernehmen."""
    if "permalink_loaded" in st.session_state:
        return
    qp = st.query_params
    init_session_state_defaults()
    for _, (schluessel, erlaubt, name) in SETTING_SPECS.items():
        wert = lies_wert(qp.get(name), erlaubt)
        if wert is not None:
            st.session_state[schluessel] = wert
    st.session_state["permalink_loaded"] = True


def sync_query_params():
    try:
        for _, (schluessel, _, name) in SETTING_SPECS.items():
            st.query_params[name] = str(st.session_state[schluessel])
    except Exception:
        pass


def apply_preset(name):
    for feld, (schluessel, _, _) in SETTING_SPECS.items():
        st.session_state[schluessel] = PRESETS[name][feld]


def aktives_preset():
    """Name des Presets, dessen Werte genau den Reglern entsprechen, sonst None."""
    for name, p in PRESETS.items():
        if all(st.session_state.get(s) == p[feld] for feld, (s, _, _) in SETTING_SPECS.items()):
            return name
    return None


def sidebar_presets():
    st.header("🎯 Schnellstart")
    st.caption("Ein Beispielszenario laden:")
    aktiv = aktives_preset()
    for name in PRESETS:
        st.button(name, width="stretch", on_click=apply_preset, args=(name,), help=PRESET_HELP[name], key=f"preset_{name}",
                  type="primary" if aktiv == name else "secondary")
