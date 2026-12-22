"""Bilder: Entscheidungsbaum, Balken je Regel, Raster der Lösbarkeit."""
import plotly.graph_objects as go

import pov_constants as C
import pov_daten as D
import pov_regeln as rg

GRAU = "#9aa0a6"
AKTIV = "#2ca02c"


def _knoten(fig, x, y, text, aktiv, breite, dunkel):
    farbe = AKTIV if aktiv else GRAU
    fig.add_annotation(x=x, y=y, text=text, showarrow=False, align="center", width=breite, bordercolor=farbe, borderwidth=3 if aktiv else 1,
                       borderpad=6, bgcolor=("#0e1117" if dunkel else "#ffffff"), font=dict(size=13, color=("#fafafa" if dunkel else "#262730")))


def _kante(fig, x0, y0, x1, y1, text, aktiv):
    farbe = AKTIV if aktiv else GRAU
    fig.add_shape(type="line", x0=x0, y0=y0, x1=x1, y1=y1, line=dict(color=farbe, width=4 if aktiv else 1.5), layer="below")
    fig.add_annotation(x=(x0 + x1) / 2, y=(y0 + y1) / 2, text=text, showarrow=False, bgcolor="rgba(0,0,0,0)", font=dict(size=12, color=farbe),
                       xshift=14 if x1 > x0 else -18)


def baum(blatt, dunkel=False):
    """Entscheidungsbaum mit markiertem Weg zum Blatt „lernen“, „fenster“ oder „regeln“."""
    fig = go.Figure()
    nein_modell = blatt == "lernen"
    merken = blatt == "regeln"
    _kante(fig, 0.5, 0.86, 0.17, 0.52, "nein", nein_modell)
    _kante(fig, 0.5, 0.86, 0.67, 0.64, "ja", not nein_modell)
    _kante(fig, 0.67, 0.58, 0.45, 0.22, "nein", blatt == "fenster")
    _kante(fig, 0.67, 0.58, 0.82, 0.22, "ja", merken)
    _knoten(fig, 0.5, 0.9, "Kennst du<br>das Modell?", True, 120, dunkel)
    _knoten(fig, 0.67, 0.6, "Mehr merken als<br>die letzten Schritte?", not nein_modell, 150, dunkel)
    _knoten(fig, 0.15, 0.46, "<b>Lernen</b> auf<br>einem Fenster", nein_modell, 105, dunkel)
    _knoten(fig, 0.43, 0.15, "<b>Fenster</b> aus<br>dem Modell", blatt == "fenster", 105, dunkel)
    _knoten(fig, 0.83, 0.15, "<b>Regeln bauen</b>,<br>ausrechnen,<br>beste nehmen", merken, 110, dunkel)
    fig.update_xaxes(visible=False, range=[0, 1], fixedrange=True)
    fig.update_yaxes(visible=False, range=[0, 1], fixedrange=True)
    fig.update_layout(height=330, margin=dict(l=0, r=0, t=0, b=0), plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
    return fig


def _anzeigebereich(satz, i):
    """x-Bereich: groß genug für blind, beste Regel und Schranke; weit schlechtere Balken werden abgeschnitten."""
    spanne = max(i["oben"] - i["v_blind"], abs(i["v_blind"]) * 0.1, 1.0)
    return i["v_blind"] - 1.1 * spanne, i["oben"] + 0.35 * spanne


def balken(satz, dunkel=False):
    """Ein Balken je Regel; Linien ohne Beobachtung, Optimum (falls bekannt) und obere Grenze, Band zwischen bester Regel und Grenze."""
    i = D.info(satz)
    links, rechts = _anzeigebereich(satz, i)
    namen, werte, farben, muster, fehler, texte, hover = [], [], [], [], [], [], []
    for k, e in satz["regeln"].items():
        if k == "blind":
            continue
        simuliert = e["wert"] is None
        wert = e["sim"] if simuliert else e["wert"]
        gezeigt = max(wert, links)
        namen.append(rg.regel_name(k))
        werte.append(gezeigt)
        art = rg.regel_art(k)
        farben.append(C.FARBEN["beste"] if k in i["gleich"] else C.FARBEN["sim"] if simuliert else C.FARBEN[art])
        muster.append("/" if simuliert else "")
        fehler.append(e["se"] if simuliert else 0.0)
        ab = f"{D.zahl(wert)} (abgeschnitten)" if wert < links else D.zahl(wert)
        texte.append(("nur simuliert " if simuliert else "") + ab)
        hover.append(f"{rg.regel_name(k)}: " + (f"nur simuliert {D.zahl(wert)} ± {D.zahl(e['se'])}" if simuliert else D.zahl(wert, 3)))
    fig = go.Figure()
    fig.add_vrect(x0=i["unten"], x1=max(i["oben"], i["unten"]), fillcolor=C.FARBEN["band"], line_width=0, layer="below")
    fig.add_bar(x=[w - links for w in werte], base=[links] * len(werte), y=namen, orientation="h", marker=dict(color=farben, pattern=dict(shape=muster)),
                error_x=dict(type="data", array=fehler, visible=any(fehler)), text=texte, textposition="outside", cliponaxis=False,
                hovertext=hover, hoverinfo="text")
    linien = [(i["v_blind"], "ohne Beobachtung", C.FARBEN["blind"], "dot"), (i["oben"], "höchstens erreichbar", C.FARBEN["schranke"], "dash")]
    if i["v_stern"] is not None:
        linien.append((i["v_stern"], "Optimum", "#fafafa" if dunkel else C.FARBEN["optimum"], "solid"))
    for x, name, farbe, strich in linien:
        fig.add_scatter(x=[x, x], y=[namen[0], namen[-1]], mode="lines", line=dict(color=farbe, dash=strich, width=2), name=name,
                        hovertemplate=f"{name}: {D.zahl(x)}<extra></extra>")
    fig.update_yaxes(autorange="reversed", automargin=True, fixedrange=True)
    fig.update_xaxes(range=[links, rechts], title="Ertrag (abgezinst)", fixedrange=True, zeroline=False)
    fig.update_layout(height=max(380, 26 * len(namen) + 110), margin=dict(l=0, r=0, t=30, b=0), legend=dict(orientation="h", y=1.06, x=0),
                      showlegend=True, separators=",.", bargap=0.25)
    fig.data[0].showlegend = False
    return fig


def raster_gang(raster):
    """Gang mit Ziel an der Wand: grün gelöst, grau nicht gelöst („Größe“: Größengrenze, „–“: Zeit überschritten), leer nicht versucht."""
    ns = [3, 4, 5, 6]
    qs = [0.55, 0.7, 0.8, 0.9, 0.95, 1.0]
    je = {(z["n"], z["q"]): z for z in raster["gang"]}
    z, text = [], []
    for n in ns:
        zeile, tz = [], []
        for q in qs:
            e = je.get((n, q))
            zeile.append(None if e is None else 1 if e["ok"] else 0)
            tz.append("" if e is None else f"{D.zahl(e['cpu'], 1)} s" if e["ok"] else "Größe" if e.get("grund") == "groesse" else "–")
        z.append(zeile)
        text.append(tz)
    fig = go.Figure(go.Heatmap(z=z, x=[D.zahl(q, 2) for q in qs], y=[f"{n} Zellen" for n in ns], text=text, texttemplate="%{text}",
                               colorscale=[[0, "#c7c9cc"], [1, "#8fd19e"]], zmin=0, zmax=1, showscale=False, xgap=3, ygap=3,
                               hovertemplate="%{y}, Sensor %{x}: %{text}<extra></extra>"))
    fig.update_xaxes(title="Sensorgüte q", type="category", fixedrange=True, side="top")
    fig.update_yaxes(autorange="reversed", type="category", fixedrange=True)
    fig.update_layout(height=300, margin=dict(l=0, r=0, t=50, b=0))
    return fig


def raster_zufall(raster):
    """Zufallsaufgaben: fertig / gerechnet je Zustandszahl und Zahl der Meldungen."""
    ss = [2, 3, 4, 6, 8, 12]
    oo = [2, 3, 4]
    je = {(z["S"], z["O"]): z for z in raster["zufall"]}
    z, text = [], []
    for o in oo:
        zeile, tz = [], []
        for s in ss:
            e = je.get((s, o))
            zeile.append(None if e is None else e["fertig"] / e["gerechnet"])
            tz.append("" if e is None else f"{e['fertig']}/{e['gerechnet']}")
        z.append(zeile)
        text.append(tz)
    fig = go.Figure(go.Heatmap(z=z, x=[str(s) for s in ss], y=[f"{o} Meldungen" for o in oo], text=text, texttemplate="%{text}",
                               colorscale=[[0, "#c7c9cc"], [1, "#8fd19e"]], zmin=0, zmax=1, showscale=False, xgap=3, ygap=3,
                               hovertemplate="%{y}, %{x} Zustände: %{text} fertig<extra></extra>"))
    fig.update_xaxes(title="Zahl der Zustände", type="category", fixedrange=True, side="top")
    fig.update_yaxes(autorange="reversed", type="category", fixedrange=True)
    fig.update_layout(height=260, margin=dict(l=0, r=0, t=50, b=0))
    return fig
