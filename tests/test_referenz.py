"""Vergleich der erzeugten Ausgabe mit dem Referenz-PDF FSN S1."""

from pathlib import Path

import fitz
import pytest

from bfp import daten, layout, render, vergleich

WURZEL = Path(__file__).resolve().parent.parent
REFERENZ = WURZEL / "vergleich" / "FSN S1 Frankfurt-Wiesbaden.pdf"
FIXTURE = WURZEL / "tests" / "fixtures" / "fsn_s1.yaml"

# Gemessener Istwert: 0.2389 % (22440 von 9393189 Pixeln bei 300 dpi).
#
# Die Restabweichung ist die Glyphenform: die Referenz ist in Arial gesetzt,
# das im Container nicht verfügbar ist. Arimo hat identische Vorschubweiten
# — alle Textpositionen stimmen auf 0.03 pt — aber leicht andere Umrisse,
# sichtbar als Haarlinie an jedem Buchstabenrand. Am deutlichsten weicht die
# Ziffer 1 ab. Dazu kommen die Enden der Zackenbänder: der Generator richtet
# sie am Zeilenraster aus, die Quelltabelle zählt stattdessen Zeichen ab.
#
# Wer Arial besitzt, kann es über --font übergeben.
#
# Die Schranke liegt knapp über dem Istwert, damit eine echte Verschlechterung
# auffällt, ohne dass Rundungen im Rasterer den Test flackern lassen.
SCHRANKE = 0.0030


@pytest.fixture(scope="module")
def erzeugt(tmp_path_factory):
    plan = daten.lies(FIXTURE)
    doc, warnungen = render.rendere(plan)
    assert warnungen == []
    ziel = tmp_path_factory.mktemp("ref") / "fsn_s1.pdf"
    render.schreibe(doc, ziel)
    return ziel


def test_fixture_ist_gueltig():
    plan = daten.lies(FIXTURE)
    assert plan.titel == "Frankfurt Hbf (tief) - Wiesbaden Hbf"
    assert plan.seiten == "einzelseite"


def test_gleiche_zeilenzahl_wie_das_original(erzeugt):
    trenner = _unterlinien(fitz.open(str(erzeugt))[0])
    referenz = _unterlinien(fitz.open(str(REFERENZ))[0])
    assert len(trenner) == len(referenz)


def test_gleiche_seitenmasse(erzeugt):
    a = fitz.open(str(erzeugt))[0].rect
    b = fitz.open(str(REFERENZ))[0].rect
    assert a.width == pytest.approx(b.width, abs=0.01)
    assert a.height == pytest.approx(b.height, abs=0.01)


def test_pixelvergleich_innerhalb_der_schranke(erzeugt):
    ergebnis = vergleich.vergleiche_seite(erzeugt, REFERENZ, 0)
    assert ergebnis.quote < SCHRANKE, (
        f"{ergebnis.quote * 100:.4f} % abweichende Pixel, erlaubt sind "
        f"{SCHRANKE * 100:.4f} %. Differenzbild mit "
        f"'bfp vergleichen <neu> \"{REFERENZ.name}\"' erzeugen."
    )


# ---------------------------------------------------------------------------
# Strukturprüfung: exakt, ohne Rastertoleranz
# ---------------------------------------------------------------------------


def _linien(seite):
    senkrecht, waagerecht = [], []
    for dr in seite.get_drawings():
        for it in dr["items"]:
            if it[0] != "l":
                continue
            a, b = it[1], it[2]
            if abs(a.x - b.x) < 0.3 and abs(a.y - b.y) > 50:
                senkrecht.append((a.x, dr["width"], tuple(dr["color"])))
            elif abs(a.y - b.y) < 0.3:
                waagerecht.append((a.y, a.x, b.x, dr["width"], tuple(dr["color"])))
    return sorted(senkrecht), sorted(waagerecht)


def _unterlinien(seite):
    _, waagerecht = _linien(seite)
    return [w for w in waagerecht if 100 < abs(w[2] - w[1]) < 200]


def _balken(seite):
    return sorted(
        (dr["rect"].x0, dr["rect"].y0, dr["rect"].y1)
        for dr in seite.get_drawings()
        if dr["fill"]
        and abs(dr["fill"][0] - layout.GRAU_BALKEN[0]) < 0.06
        and dr["rect"].width < 6
    )


def test_senkrechte_linien_entsprechen_den_konstanten(erzeugt):
    senkrecht, _ = _linien(fitz.open(str(erzeugt))[0])
    erwartet = sorted((x, b, layout.GRAU_LINIE) for x, b in layout.SENKRECHTE)
    assert len(senkrecht) == len(erwartet)
    for ist, soll in zip(senkrecht, erwartet):
        assert ist[0] == pytest.approx(soll[0], abs=0.001)
        assert ist[1] == pytest.approx(soll[1], abs=0.001)
        assert ist[2] == pytest.approx(soll[2], abs=0.001)


def test_senkrechte_linien_wie_in_der_referenz(erzeugt):
    ist, _ = _linien(fitz.open(str(erzeugt))[0])
    soll, _ = _linien(fitz.open(str(REFERENZ))[0])
    assert len(ist) == len(soll)
    for a, b in zip(ist, soll):
        assert a[0] == pytest.approx(b[0], abs=0.01)
        assert a[1] == pytest.approx(b[1], abs=0.01)
        assert a[2] == pytest.approx(b[2], abs=0.01)


def test_zeilentrennlinien_wie_in_der_referenz(erzeugt):
    ist = _unterlinien(fitz.open(str(erzeugt))[0])
    soll = _unterlinien(fitz.open(str(REFERENZ))[0])
    assert len(ist) == len(soll)
    for a, b in zip(ist, soll):
        for i in range(4):
            assert a[i] == pytest.approx(b[i], abs=0.05)
        assert a[4] == pytest.approx(b[4], abs=0.01)


def test_balken_entsprechen_der_leiterformel(erzeugt):
    plan = daten.lies(FIXTURE)
    absch = render.abschnitte(plan.zeilen)
    ist = _balken(fitz.open(str(erzeugt))[0])
    assert len(ist) == len(absch)
    for balken, a in zip(sorted(ist, key=lambda b: b[1]), absch):
        assert balken[0] == pytest.approx(layout.leiter_x(a.v), abs=0.001)


def test_balken_wie_in_der_referenz(erzeugt):
    ist = _balken(fitz.open(str(erzeugt))[0])
    soll = _balken(fitz.open(str(REFERENZ))[0])
    assert len(ist) == len(soll)
    for a, b in zip(ist, soll):
        for i in range(3):
            assert a[i] == pytest.approx(b[i], abs=0.02)


def test_inversfuellungen_wie_in_der_referenz(erzeugt):
    def fuell(seite):
        return sorted(
            (dr["rect"].x0, dr["rect"].x1, dr["rect"].y0, dr["rect"].y1)
            for dr in seite.get_drawings()
            if dr["fill"] == layout.SCHWARZ and dr["rect"].height < 20
        )

    ist = fuell(fitz.open(str(erzeugt))[0])
    soll = fuell(fitz.open(str(REFERENZ))[0])
    assert len(ist) == len(soll)
    for a, b in zip(ist, soll):
        for i in range(4):
            assert a[i] == pytest.approx(b[i], abs=0.02)


def test_textpositionen_wie_in_der_referenz(erzeugt):
    def spans(pfad):
        seite = fitz.open(str(pfad))[0]
        out = {}
        for block in seite.get_text("dict")["blocks"]:
            if block["type"]:
                continue
            for linie in block["lines"]:
                for s in linie["spans"]:
                    if s["text"].strip():
                        out[(round(s["origin"][1], 1), round(s["bbox"][0], 1))] = s
        return out

    ist, soll = spans(erzeugt), spans(REFERENZ)
    gemeinsam = set(ist) & set(soll)
    # Fast jeder Span muss an derselben Stelle stehen.
    assert len(gemeinsam) >= 0.9 * len(soll)
    for schluessel in gemeinsam:
        assert ist[schluessel]["size"] == pytest.approx(soll[schluessel]["size"], abs=0.01)
