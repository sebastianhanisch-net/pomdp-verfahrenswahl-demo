"""Reiter 1: reine Funktion Antworten -> Blatt des Entscheidungsbaums."""

MODELL_JA, MODELL_NEIN = "ja", "nein"
MERKEN_JA, MERKEN_NEIN = "ja", "nein"
MODELL_OPTIONEN = {MODELL_JA: "Ja, ich kenne das Modell", MODELL_NEIN: "Nein, ich kann nur ausprobieren"}
MERKEN_OPTIONEN = {MERKEN_JA: "Ja, sie darf einen Zustand mitführen", MERKEN_NEIN: "Nein, nur ein Fenster der letzten Schritte"}

BLAETTER = ("lernen", "fenster", "regeln")


def blatt(modell, merken):
    """Schlüssel des Blatts. Ohne Modell zählt die zweite Antwort nicht: gemessen ist nur Lernen auf Fenstern."""
    if modell not in MODELL_OPTIONEN or merken not in MERKEN_OPTIONEN:
        raise ValueError(f"unbekannte Antwort: {modell}, {merken}")
    if modell == MODELL_NEIN:
        return "lernen"
    return "regeln" if merken == MERKEN_JA else "fenster"
