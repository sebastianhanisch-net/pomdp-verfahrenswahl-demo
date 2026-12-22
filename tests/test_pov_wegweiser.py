"""Reiter 1: reine Funktion, alle vier Antwortpaare."""
import pytest

import pov_daten as D
import pov_texte as T
import pov_wegweiser as W


@pytest.mark.parametrize("modell,merken,blatt", [("ja", "ja", "regeln"), ("ja", "nein", "fenster"), ("nein", "ja", "lernen"), ("nein", "nein", "lernen")])
def test_blatt(modell, merken, blatt):
    assert W.blatt(modell, merken) == blatt


def test_unbekannte_antwort():
    with pytest.raises(ValueError):
        W.blatt("vielleicht", "ja")


@pytest.mark.parametrize("blatt", W.BLAETTER)
def test_jedes_blatt_hat_text_und_link(studie, blatt):
    ueberschrift, absaetze = T.blatt_text(blatt, studie)
    ganz = " ".join(absaetze)
    assert ueberschrift and len(absaetze) >= 3 and "github.com/sebastianhanisch-net/" in ganz and "nan" not in ganz


def test_hinweis_zum_wahrscheinlichsten_zustand_stammt_aus_den_daten(studie):
    text = T.mls_satz(studie)
    for f in D.FAMILIEN:
        gut, schlechter, n = D.zaehlung(studie, "mls", f)
        assert f"auf {schlechter} von {n} Aufgaben" in text
