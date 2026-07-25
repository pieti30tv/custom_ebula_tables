"""Prüft Rendering, Seitenumbruch, Sonderzeichen und Bestimmtheit."""

import hashlib

import fitz
import pytest

from bfp import daten, layout, render


def plan(zeilen, **kopf):
    return daten.aus_dict({"titel": "T", "zeilen": zeilen, **kopf})


def bau(zeilen, **kopf):
    doc, warnungen = render.rendere(plan(zeilen, **kopf))
    return doc, warnungen


# ---------------------------------------------------------------------------
# Leiterabschnitte
# ---------------------------------------------------------------------------


def test_abschnitt_laeuft_bis_zum_naechsten_wechsel():
    zeilen = plan(
        [{"v": 100}] + [{}] * 6 + [{"v": 120}] + [{}] * 3
    ).zeilen
    a = render.abschnitte(zeilen)
    assert [(x.v, x.von, x.bis) for x in a] == [(100, 0, 7), (120, 7, 11)]


def test_letzter_abschnitt_laeuft_bis_zum_ende():
    zeilen = plan([{"v": 80}, {}, {}]).zeilen
    assert render.abschnitte(zeilen)[-1].bis == 3


def test_balken_ist_durchgehend_ohne_luecke():
    doc, _ = bau([{"v": 100}] + [{}] * 6 + [{"v": 120}] + [{}] * 3)
    balken = [
        dr["rect"]
        for dr in doc[0].get_drawings()
        if dr["fill"] and abs(dr["fill"][0] - 0.6) < 0.06 and dr["rect"].width < 6
    ]
    assert len(balken) == 2
    erster = min(balken, key=lambda r: r.y0)
    assert erster.height == pytest.approx(
        7 * layout.ZEILE_H + 2 * layout.BALKEN_UEBERSTAND, abs=0.01
    )


def test_balken_ueberlappen_am_stoss():
    doc, _ = bau([{"v": 100}, {}, {"v": 120}, {}])
    balken = sorted(
        (
            dr["rect"]
            for dr in doc[0].get_drawings()
            if dr["fill"] and abs(dr["fill"][0] - 0.6) < 0.06 and dr["rect"].width < 6
        ),
        key=lambda r: r.y0,
    )
    ueberlappung = balken[0].y1 - balken[1].y0
    assert ueberlappung == pytest.approx(2 * layout.BALKEN_UEBERSTAND, abs=0.01)


def test_warnung_bei_kollision_mit_der_zahlenzelle():
    _, warnungen = bau([{"v": 200}])
    assert warnungen and "200" in warnungen[0]


def test_keine_warnung_im_belegten_bereich():
    _, warnungen = bau([{"v": 160}])
    assert warnungen == []


# ---------------------------------------------------------------------------
# Seitenumbruch
# ---------------------------------------------------------------------------


def test_a4_umbricht_und_wiederholt_den_kopf():
    doc, _ = bau([{"km": i / 10, "punkt": f"P{i}"} for i in range(150)])
    assert doc.page_count == 3
    for seite in doc:
        text = seite.get_text()
        assert "Geschwindigkeit" in text
        assert "Betriebsstelle" in text
        assert "Not for real use" in text
        assert seite.rect.height == pytest.approx(layout.A4_HOEHE, abs=0.01)


def test_letzte_seite_endet_unter_der_letzten_zeile():
    doc, _ = bau([{"punkt": f"P{i}"} for i in range(75)])
    letzte = doc[1]
    starke = [
        it[1].y
        for dr in letzte.get_drawings()
        for it in dr["items"]
        if it[0] == "l"
        and abs(dr["width"] - layout.STRICH_STARK) < 0.01
        and abs(it[1].y - it[2].y) < 0.3
    ]
    unten = layout.TABELLE_OBEN + 5 * layout.ZEILE_H
    assert max(starke) == pytest.approx(unten, abs=0.01)


def test_balken_ueber_den_seitenumbruch():
    doc, _ = bau([{"v": 100}] + [{}] * 99)
    for seite in doc:
        balken = [
            dr["rect"]
            for dr in seite.get_drawings()
            if dr["fill"] and abs(dr["fill"][0] - 0.6) < 0.06 and dr["rect"].width < 6
        ]
        assert len(balken) == 1
        assert balken[0].x0 == pytest.approx(layout.leiter_x(100), abs=0.001)


def test_einzelseite_hoehe_folgt_der_zeilenzahl():
    doc, _ = bau([{"punkt": f"P{i}"} for i in range(200)], seiten="einzelseite")
    assert doc.page_count == 1
    erwartet = (
        layout.TABELLE_OBEN + 200 * layout.ZEILE_H + layout.EINZELSEITE_UNTERRAND
    )
    assert doc[0].rect.height == pytest.approx(erwartet, abs=0.01)


# ---------------------------------------------------------------------------
# Sonderzeichen
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("zeichen", daten.SYMBOLE)
def test_symbol_erzeugt_sichtbare_pixel(zeichen):
    doc, _ = bau([{"sym": zeichen}])
    oben = layout.TABELLE_OBEN
    feld = fitz.Rect(
        layout.STARK_X + 0.7, oben + 0.7, layout.NAME_LINKS, oben + layout.ZEILE_H
    )
    pix = doc[0].get_pixmap(dpi=600, clip=feld, colorspace=fitz.csGRAY)
    dunkel = sum(1 for w in pix.samples if w < 128)
    assert dunkel > 20, f"{zeichen!r} hinterlässt keine Tinte"


def test_neigungszeichen_erzeugt_sichtbare_pixel():
    doc, _ = bau([{"neig": 1}], neigung_stil="winkel")
    oben = layout.TABELLE_OBEN
    feld = fitz.Rect(
        layout.NAME_RECHTS, oben, layout.NEIGUNG_RECHTS - 0.7, oben + layout.ZEILE_H
    )
    pix = doc[0].get_pixmap(dpi=600, clip=feld, colorspace=fitz.csGRAY)
    assert sum(1 for w in pix.samples if w < 128) > 20


def test_kein_ersatzzeichen_fuer_die_sonderzeichen():
    schriften = render.Schriften.laden()
    for zeichen in daten.SYMBOLE + (render.WINKEL,):
        font = (
            schriften.sonder
            if zeichen in render.SYMBOL_AUS_DEJAVU or zeichen == render.WINKEL
            else schriften.fett
        )
        assert font.has_glyph(ord(zeichen)), f"{zeichen!r} fehlt in {font.name}"


def test_zackenband_wird_gezeichnet():
    doc, _ = bau([{"neig": 2}, {"neig": 2}])
    linien = [
        it
        for dr in doc[0].get_drawings()
        for it in dr["items"]
        if it[0] == "l" and 360 < it[1].x < 372 and 360 < it[2].x < 372
    ]
    assert len(linien) >= 8  # zwei Spuren über zwei Zeilen


def test_zackenband_hat_keine_waagerechten_stuecke():
    doc, _ = bau([{"neig": 1}] * 3)
    for dr in doc[0].get_drawings():
        for it in dr["items"]:
            if it[0] == "l" and 360 < it[1].x < 372 and 360 < it[2].x < 372:
                assert abs(it[1].y - it[2].y) > 0.01


# ---------------------------------------------------------------------------
# Zellen
# ---------------------------------------------------------------------------


def test_inverse_zeile_faerbt_tempo_und_km():
    doc, _ = bau([{"km": 1.0, "v": 90, "invers": True}])
    fuell = [
        dr["rect"]
        for dr in doc[0].get_drawings()
        if dr["fill"] == layout.SCHWARZ and dr["rect"].height < 20
    ]
    assert len(fuell) == 2
    assert {round(r.x0, 2) for r in fuell} == {
        round(layout.TEMPO_FUELL_LINKS, 2),
        round(layout.KM_FUELL_LINKS, 2),
    }


def test_hoehenkopf_nur_bei_hoehenangaben():
    ohne, _ = bau([{"punkt": "A"}])
    mit, _ = bau([{"punkt": "A", "hoehe": 297}])
    assert "Höhe" not in ohne[0].get_text()
    assert "Höhe" in mit[0].get_text()


def test_kopf_name_ist_konfigurierbar():
    doc, _ = bau([{"punkt": "A"}], kopf_name="Streckenpunkte")
    assert "Streckenpunkte" in doc[0].get_text()


def test_km_wird_in_ganz_und_dezimale_zerlegt():
    doc, _ = bau([{"km": 40.7}])
    spans = [
        s
        for b in doc[0].get_text("dict")["blocks"]
        if not b["type"]
        for l in b["lines"]
        for s in l["spans"]
        if s["text"].strip() in {"40", "7"}
    ]
    nach_text = {s["text"].strip(): s for s in spans}
    assert nach_text["40"]["size"] == pytest.approx(layout.GR_ZAHL, abs=0.01)
    assert nach_text["7"]["size"] == pytest.approx(layout.GR_KLEIN, abs=0.01)
    assert nach_text["7"]["bbox"][0] == pytest.approx(layout.KM_DEZ_LINKS, abs=0.05)
    assert nach_text["40"]["origin"][1] == pytest.approx(
        nach_text["7"]["origin"][1], abs=0.01
    )


# ---------------------------------------------------------------------------
# Bestimmtheit
# ---------------------------------------------------------------------------


def test_zweimal_rendern_ergibt_dieselbe_datei(tmp_path):
    hashes = []
    for i in range(2):
        doc, _ = bau([{"km": 1.0, "bf": "A", "v": 100}, {"km": 2.0, "punkt": "B"}])
        ziel = tmp_path / f"d{i}.pdf"
        render.schreibe(doc, ziel)
        hashes.append(hashlib.sha256(ziel.read_bytes()).hexdigest())
    assert hashes[0] == hashes[1]


def test_schriften_sind_eingebettet(tmp_path):
    doc, _ = bau([{"bf": "A"}, {"punkt": "B", "sym": "▽"}])
    ziel = tmp_path / "e.pdf"
    render.schreibe(doc, ziel)
    geoeffnet = fitz.open(str(ziel))
    schriften = geoeffnet[0].get_fonts(full=True)
    assert schriften
    for f in schriften:
        assert geoeffnet.extract_font(f[0])[3], f"{f[3]} ist nicht eingebettet"


@pytest.mark.parametrize("v,warnt", [(160, False), (170, True), (200, True)])
def test_kollisionsgrenze_der_leiter(v, warnt):
    """160 ist der letzte Wert ohne Warnung, ab 170 berührt der Balken die Zelle."""
    _, warnungen = bau([{"v": v}])
    assert bool(warnungen) is warnt


def test_leiter_unterer_rand_bleibt_auf_der_seite():
    x = layout.leiter_x(layout.V_MIN)
    assert x > layout.INHALT_LINKS
    assert x < layout.TEMPO_LINKS
