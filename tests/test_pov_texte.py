"""Sichtbare Texte: Reihensatz mit allen Geschwistern, Live- und GitHub-Link, keine absoluten Pfade."""
import ast
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
REPO = "pomdp-verfahrenswahl-demo"
GESCHWISTER = {"verdeckter-zustand-demo": "Reicht die letzte Meldung?", "belief-demo": "Wie sicher muss man sein?",
               "belief-wertfunktion-demo": "Was ist ein Belief wert?",
               "punktbasiert-demo": "Abkürzungen beim Entscheiden unter Unsicherheit", "gedaechtnis-fenster-demo": "Wie weit zurück?",
               "pomdp-lernen-demo": "Lernen, ohne alles zu sehen"}
VERBOTEN = [r"\bStück \d", r"C:\\", r"C:/", r"/c/Users",
            r"[Ss]aatwert"]
# Die gemeinsamen Kern-Dateien (rw_*) bleiben unverändert; teile/ sind Zwischendateien der Vorrechnung
DATEIEN = [p for p in ROOT.rglob("*") if p.suffix in {".py", ".md", ".json", ".txt", ".yml", ".toml"} and "__pycache__" not in p.parts
           and ".pytest_cache" not in p.parts and "teile" not in p.parts and p.name != "test_pov_texte.py" and not p.name.startswith("rw_")]
SICHTBAR = ["app.py", "README.md", "pov_texte.py", "pov_daten.py", "pov_constants.py", "pov_bild.py", "pov_presets.py", "pov_wegweiser.py", "pov_regeln.py"]


def lies(name):
    return (ROOT / name).read_text(encoding="utf-8")


def test_es_gibt_dateien_zum_pruefen():
    assert len(DATEIEN) > 15


@pytest.mark.parametrize("muster", VERBOTEN)
def test_keine_absoluten_pfade(muster):
    treffer = [p.name for p in DATEIEN if re.search(muster, p.read_text(encoding="utf-8"))]
    assert not treffer, f"{muster}: {treffer}"


def test_readme_kopf_und_reihensatz():
    text = lies("README.md")
    assert "Teil der Reihe „Teilbeobachtbare Entscheidungen“" in text
    for repo, titel in GESCHWISTER.items():
        assert f"[{titel}](https://github.com/sebastianhanisch-net/{repo})" in text, repo
    assert f"https://github.com/sebastianhanisch-net/{REPO}" in text
    assert f"https://sebastianhanisch-{REPO}.streamlit.app/" in text


def test_app_verlinkt_alle_geschwister():
    import pov_texte as T
    assert "Teil der Reihe „Teilbeobachtbare Entscheidungen“" in T.REIHE
    for repo, titel in GESCHWISTER.items():
        assert f"[{titel}](https://github.com/sebastianhanisch-net/{repo})" in T.REIHE, repo
    assert "st.caption(T.REIHE)" in lies("app.py")


def test_kein_server_port_in_der_streamlit_konfiguration():
    assert "port" not in lies(".streamlit/config.toml")


@pytest.mark.parametrize("name", SICHTBAR)
def test_echte_umlaute(name):
    text = re.sub(r"https?://\S+|[\w./-]+-demo|gedaechtnis\S*", "", lies(name))
    assert not re.search(r"\b(fuer|ueber|Ueber|koennen|waere|Guete|Zustaende|Oeffnen|oeffnen|hoeren|Gehoer|zufaellig|Schaetzung|Eintraege|naechste|Gedaechtnis|Laeufe)\b", text), name


def test_keine_zahlen_mit_dezimalpunkt_in_den_texten():
    """Deutsche Schreibweise: in den Zeichenketten der Texte kein 0.95 (Adressen ausgenommen)."""
    texte = [k.value for k in ast.walk(ast.parse(lies("pov_texte.py"))) if isinstance(k, ast.Constant) and isinstance(k.value, str)]
    assert len(texte) > 50
    for t in texte:
        assert not re.search(r"(?<![\w.])\d\.\d", re.sub(r"https?://[^\s)]+|arXiv\S*", "", t)), t


def test_zufalls_seed_heisst_so():
    for name in ("pov_texte.py", "app.py", "README.md"):
        assert not re.search(r"\b[Ss]eed\b(?<!Zufalls-Seed)", lies(name).replace("Zufalls-Seed", "")), name
