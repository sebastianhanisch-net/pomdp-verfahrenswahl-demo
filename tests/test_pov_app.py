"""Rauchtest mit AppTest: Start, jede Aufgabe, jede Antwort des Wegweisers, jede Familie, Presets, Permalink."""
import os

import pytest
from streamlit.testing.v1 import AppTest

import pov_constants as C
import pov_presets as P
import pov_wegweiser as W

APP = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))


def app(params=None) -> AppTest:
    at = AppTest.from_file(APP, default_timeout=TIMEOUT)
    for k, v in (params or {}).items():
        at.query_params[k] = v
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def meldungen(at):
    return [m.value for m in list(at.warning) + list(at.info) + list(at.success)]


def test_start_ist_die_voreinstellung():
    at = app()
    assert at.radio(key="modell_radio").value == "ja" and at.radio(key="merken_radio").value == "ja"
    assert at.selectbox(key="aufgabe_select").value == "tiger1"
    assert at.radio(key="familie_radio").value == "gang"
    assert [t.label for t in at.tabs] == ["Der Wegweiser", "Jede Regel ausgerechnet", "Wann geht es exakt?"]
    assert at.title[0].value.endswith("Welches Verfahren wann?")
    assert not any("nan" in t for t in meldungen(at))


@pytest.mark.parametrize("aufgabe", list(C.AUFGABEN))
def test_jede_aufgabe(aufgabe):
    at = app({"a": aufgabe})
    assert at.selectbox(key="aufgabe_select").value == aufgabe
    assert any(C.AUFGABEN[aufgabe]["name"] in t for t in meldungen(at))
    assert not any("nan" in t for t in meldungen(at))


@pytest.mark.parametrize("modell", list(W.MODELL_OPTIONEN))
@pytest.mark.parametrize("merken", list(W.MERKEN_OPTIONEN))
def test_jede_antwort(modell, merken):
    at = app({"m": modell, "g": merken})
    erwartet = {"lernen": "Lernen auf einem Fenster", "fenster": "Fenster aus dem Modell", "regeln": "Mehrere Regeln bauen"}[W.blatt(modell, merken)]
    assert any(erwartet in s.value for s in at.subheader)
    assert at.radio(key="merken_radio").disabled == (modell == "nein")


def test_familie_zufall():
    at = app({"f": "zufall"})
    assert any("Bei 4 Zuständen" in m.value for m in at.markdown)


@pytest.mark.parametrize("name", list(P.PRESETS))
def test_jedes_preset(name):
    at = app()
    at.sidebar.button(key=f"preset_{name}").click().run()
    assert not at.exception
    for feld, (schluessel, _, _) in P.SETTING_SPECS.items():
        assert at.session_state[schluessel] == P.PRESETS[name][feld]
    assert [b.label for b in at.sidebar.button if b.proto.type == "primary"] == [name]


def test_presets_stehen_in_der_seitenleiste():
    at = app()
    assert [b.label for b in at.sidebar.button] == list(P.PRESETS)


def test_permalink_ungueltiges_wird_verworfen():
    at = app({"m": "mond", "a": "tiger99", "f": "x", "g": "nein"})
    assert at.radio(key="modell_radio").value == "ja"
    assert at.selectbox(key="aufgabe_select").value == "tiger1"
    assert at.radio(key="familie_radio").value == "gang"
    assert at.radio(key="merken_radio").value == "nein"


def test_adresszeile_spiegelt_die_einstellung():
    at = app()
    at.selectbox(key="aufgabe_select").set_value("gang12").run()
    assert at.query_params["a"] == ["gang12"] or at.query_params["a"] == "gang12"


def test_titel_im_festen_kopf():
    at = app()
    assert "st-key-kopf" in " ".join(h.proto.body for h in at.get("html"))


def test_nicht_ausrechenbare_regeln_werden_genannt():
    at = app({"a": "gang8_mitte"})
    assert any("Nicht ausrechenbar" in m.value for m in at.markdown)
    at = app({"a": "tiger1"})
    assert not any("Nicht ausrechenbar" in m.value for m in at.markdown)
