"""Aufgaben, Regelnamen und Grenzwerte der Demo "Welches Verfahren wann?"."""

APP_TITLE = "Welches Verfahren wann?"
KURZ_TITEL = "Welches Verfahren wann?"
GITHUB = "https://github.com/sebastianhanisch-net"
REPO = "pomdp-verfahrenswahl-demo"

RASTER_MAX_KANDIDATEN = 120_000    # Größengrenze des exakten Lösers (40 · max_vektoren des Kerns)
# Belief-Knoten, bis zu denen eine Regel exakt ausgerechnet wird; darüber Simulation
MAX_KNOTEN = 30_000
SIM_LAEUFE = 1000
SIM_SCHRITTE = 150
SIM_SEED = 7001

PUNKTMENGEN = (1, 101, 2)          # Zufalls-Seeds der PBVI-Punktmengen
PBVI_N_KLEIN = 50
PBVI_N_GROSS = 100
PUNKTE_SCHRANKE_KLEIN = 300
PUNKTE_SCHRANKE_GANG = 1500        # Gang bis 12 Zellen
PUNKTE_SCHRANKE_GANG20 = 2000
PUNKTE_SCHRANKE_ZUFALL = 800

TOL_GLEICH_FEIN = 1e-3             # Regeln bis Belief-Raster 1e-3 gelten als gleichauf bei höchstens diesem Abstand
TOL_GLEICH_GROB = 0.1              # bei gröberem Raster
RASTER_FEIN = 1e-3

# Spezifikation einer Aufgabe: ("tiger", q, c) | ("gang", n, ziel, q, fehl) | ("zufall", S, A, O, instanz)
AUFGABEN = {
    "tiger1": {"spez": ("tiger", 0.85, 1.0), "gross": False, "name": "Tiger, Hörgüte 0,85, Hören kostet 1"},
    "tiger10": {"spez": ("tiger", 0.85, 10.0), "gross": False, "name": "Tiger, Hörgüte 0,85, Hören kostet 10"},
    "gang4": {"spez": ("gang", 4, 3, 0.9, -30.0), "gross": False, "name": "Gang mit 4 Zellen, Ziel an der Wand, Sensor 0,9"},
    "gang4_streng": {"spez": ("gang", 4, 3, 0.7, -100.0), "gross": False, "name": "Gang mit 4 Zellen, Sensor 0,7, Fehlablieferung −100"},
    "gang12": {"spez": ("gang", 12, 11, 0.7, -30.0), "gross": True, "name": "Gang mit 12 Zellen, Ziel an der Wand, Sensor 0,7"},
    "gang8_mitte": {"spez": ("gang", 8, 4, 0.9, -30.0), "gross": True, "name": "Gang mit 8 Zellen, Ziel in der Mitte, Sensor 0,9"},
}
AUFGABE_STANDARD = "tiger1"

# Fenster-Regeln: (Inhalt, Länge)
FENSTER = {"o1": ("O", 1), "o2": ("O", 2), "o3": ("O", 3), "ao1": ("AO", 1), "ao2": ("AO", 2)}

GRENZE_KLAMMER_ENG = 0.1
GRENZE_KLAMMER_SEHR_ENG = 0.01
G_GUT = 0.01

FARBEN = {"belief": "#1f77b4", "fenster": "#8c564b", "blind": "#7f7f7f", "beste": "#2ca02c", "schranke": "#d62728", "optimum": "#000000",
          "band": "rgba(44,160,44,0.14)", "sim": "#ff7f0e"}

STUECKE = {
    "reflex": ("Reicht die letzte Meldung?", "verdeckter-zustand-demo"),
    "belief": ("Wie sicher muss man sein?", "belief-demo"),
    "wert": ("Was ist ein Belief wert?", "belief-wertfunktion-demo"),
    "punkte": ("Abkürzungen beim Entscheiden unter Unsicherheit", "punktbasiert-demo"),
    "fenster": ("Wie weit zurück?", "gedaechtnis-fenster-demo"),
    "lernen": ("Lernen, ohne alles zu sehen", "pomdp-lernen-demo"),
}


def link(schluessel):
    titel, repo = STUECKE[schluessel]
    return f"[{titel}]({GITHUB}/{repo})"
