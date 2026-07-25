"""Prüft die Leiterformel gegen die in den Referenz-PDFs gemessenen Balken."""

import pytest

from bfp import layout

# Linke Balkenkanten aus den beiden Chrome-Drucken FSN S1 und FSN S8.
# Beide teilen denselben Druckmassstab, ihre Werte sind direkt vergleichbar.
GEMESSEN_FSN = {
    40: 92.88,
    60: 97.14,
    80: 101.40,
    90: 103.53,
    100: 105.66,
    110: 107.79,
    120: 109.92,
    130: 112.05,
    140: 114.18,
    160: 118.44,
}

# DRA und SEM stammen aus "Print To PDF" mit abweichender Seitenhöhe und damit
# leicht verschobenem Nullpunkt der Leiter (DRA 93.15, SEM 93.00 gegenüber
# 92.88 bei FSN). Ihre absoluten Balkenpositionen sind deshalb nicht mit der
# Formel vergleichbar — prüfbar ist nur, dass die Schrittweite dieselbe ist.
GEMESSEN_VEKTOR = {
    "DRA": [95.28, 110.16, 112.32],
    "SEM": [97.32, 99.48, 101.52, 118.56],
}


@pytest.mark.parametrize("v,soll", sorted(GEMESSEN_FSN.items()))
def test_leiter_x_trifft_gemessene_balken(v, soll):
    assert layout.leiter_x(v) == pytest.approx(soll, abs=0.05)


@pytest.mark.parametrize("quelle", sorted(GEMESSEN_VEKTOR))
def test_schrittweite_auch_in_den_vektor_referenzen(quelle):
    kanten = GEMESSEN_VEKTOR[quelle]
    for links, rechts in zip(kanten, kanten[1:]):
        schritte = (rechts - links) / layout.LEITER_SCHRITT
        assert schritte == pytest.approx(round(schritte), abs=0.06)


def test_leiter_ist_linear():
    schritte = [
        layout.leiter_x(v + 10) - layout.leiter_x(v)
        for v in range(layout.V_MIN, layout.V_MAX, layout.V_SCHRITT)
    ]
    for schritt in schritte:
        assert schritt == pytest.approx(layout.LEITER_SCHRITT)


def test_fuellhoehe_folgt_aus_zeilenhoehe():
    erwartet = layout.ZEILE_H + 2 * layout.BALKEN_UEBERSTAND
    assert layout.FUELL_H == pytest.approx(erwartet, abs=0.01)


def test_a4_zeilenzahl_passt_in_die_seite():
    unten = layout.TABELLE_OBEN + layout.ZEILEN_PRO_A4 * layout.ZEILE_H
    assert unten == pytest.approx(831.41, abs=0.01)
    assert unten < layout.A4_HOEHE
