"""Bilder: Baum mit markiertem Weg, Balken (abgeschnitten, schraffiert), Raster."""
import pytest

import pov_bild as B
import pov_daten as D
import pov_regeln as rg
import pov_wegweiser as W


@pytest.mark.parametrize("blatt", W.BLAETTER)
def test_baum_markiert_genau_den_weg(blatt):
    fig = B.baum(blatt)
    dick = [s for s in fig.layout.shapes if s.line.width == 4]
    assert len(dick) == (1 if blatt == "lernen" else 2)


@pytest.mark.parametrize("key", ["tiger1", "tiger10", "gang4", "gang4_streng", "gang12", "gang8_mitte"])
def test_balken(aufgaben, key):
    satz = aufgaben[key]
    fig = B.balken(satz)
    bar = fig.data[0]
    namen = [rg.regel_name(k) for k in satz["regeln"] if k != "blind"]
    assert list(bar.y) == namen
    simuliert = [rg.regel_name(k) for k, e in satz["regeln"].items() if e["wert"] is None]
    assert [y for y, s in zip(bar.y, bar.marker.pattern.shape) if s] == simuliert
    linien = [t.name for t in fig.data[1:]]
    assert ("Optimum" in linien) == ("v_stern" in satz)
    assert "höchstens erreichbar" in linien and "ohne Beobachtung" in linien


def test_balken_schneidet_weit_schlechtere_werte_ab(aufgaben):
    fig = B.balken(aufgaben["tiger1"])
    texte = dict(zip(fig.data[0].y, fig.data[0].text))
    assert texte["Most-likely-State"] == "−900,00 (abgeschnitten)"
    links = fig.layout.xaxis.range[0]
    assert all(b == links for b in fig.data[0].base)
    assert min(fig.data[0].x) >= 0


def test_raster_gang(raster):
    fig = B.raster_gang(raster)
    z = fig.data[0].z
    assert len(z) == 4 and all(len(zeile) == 6 for zeile in z)
    assert sum(v == 0 for zeile in z for v in zeile) == sum(not e["ok"] for e in raster["gang"])


def test_raster_zufall(raster):
    fig = B.raster_zufall(raster)
    assert fig.data[0].text[2][0] == "10/10" and D.zahl(1.0, 1) == "1,0"
