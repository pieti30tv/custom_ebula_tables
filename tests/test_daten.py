"""Prüft Einlesen und Validierung der YAML-Eingabe."""

from decimal import Decimal

import pytest

from bfp import daten
from bfp.daten import DatenFehler


def lies(text: str, **kw):
    return daten.aus_dict(
        __import__("yaml").load(text, Loader=daten._ZeilenLader), **kw
    )


MINIMAL = """
titel: "A - B"
zeilen:
  - km: 0.0
    bf: "A"
"""


def test_minimale_datei_und_vorgabewerte():
    fp = lies(MINIMAL)
    assert fp.titel == "A - B"
    assert fp.untertitel == ""
    assert fp.data == "noir"
    assert fp.hinweis == "Not for real use"
    assert fp.kopf_name == "Betriebsstelle"
    assert fp.seiten == "a4"
    assert len(fp.zeilen) == 1


@pytest.mark.parametrize("fehlt", ["titel", "zeilen"])
def test_fehlendes_pflichtfeld(fehlt):
    roh = {"titel": "A", "zeilen": []}
    del roh[fehlt]
    with pytest.raises(DatenFehler, match=fehlt):
        daten.aus_dict(roh)


def test_unbekanntes_kopffeld_nennt_feld_und_erlaubte():
    with pytest.raises(DatenFehler) as e:
        daten.aus_dict({"titel": "A", "zeilen": [], "farbe": "rot"})
    assert "farbe" in str(e.value)
    assert "kopf_name" in str(e.value)


def test_unbekanntes_zeilenfeld_nennt_quellzeile():
    text = 'titel: "A"\nzeilen:\n  - km: 1.0\n    nahme: "X"\n'
    with pytest.raises(DatenFehler) as e:
        lies(text, herkunft="plan.yaml")
    assert "nahme" in str(e.value)
    assert "plan.yaml:3" in str(e.value)


def test_reihenfolge_bleibt_erhalten():
    fp = lies('titel: "A"\nzeilen:\n  - punkt: "x"\n  - punkt: "y"\n  - punkt: "z"\n')
    assert [z.name for z in fp.zeilen] == ["x", "y", "z"]


def test_leerzeile():
    fp = lies('titel: "A"\nzeilen:\n  - {}\n')
    z = fp.zeilen[0]
    assert z.name == "" and z.km is None and z.v is None


def test_zeile_ohne_km():
    fp = lies('titel: "A"\nzeilen:\n  - punkt: "Esig"\n')
    assert fp.zeilen[0].km is None
    assert fp.zeilen[0].name == "Esig"


def test_bf_ist_fett_punkt_nicht():
    fp = lies('titel: "A"\nzeilen:\n  - bf: "S-Feuerbach"\n  - punkt: "Esig"\n')
    assert fp.zeilen[0].fett is True
    assert fp.zeilen[1].fett is False


def test_bf_und_punkt_gleichzeitig():
    with pytest.raises(DatenFehler, match="schliessen einander aus"):
        lies('titel: "A"\nzeilen:\n  - bf: "X"\n    punkt: "Y"\n')


def test_normale_geschwindigkeit():
    z = lies('titel: "A"\nzeilen:\n  - v: 100\n').zeilen[0]
    assert z.v == 100 and z.v_text == "100" and z.invers is False


def test_geklammerte_geschwindigkeit():
    z = lies('titel: "A"\nzeilen:\n  - v: "(50)"\n').zeilen[0]
    assert z.v == 50 and z.v_text == "(50)"


def test_inverse_geschwindigkeit():
    z = lies('titel: "A"\nzeilen:\n  - v: 90\n    invers: true\n').zeilen[0]
    assert z.v == 90 and z.invers is True


def test_invers_ohne_v():
    with pytest.raises(DatenFehler, match="nur zusammen mit 'v'"):
        lies('titel: "A"\nzeilen:\n  - invers: true\n')


@pytest.mark.parametrize("v", [95, 250, 5])
def test_unzulaessige_geschwindigkeit(v):
    with pytest.raises(DatenFehler):
        lies(f'titel: "A"\nzeilen:\n  - v: {v}\n')


def test_hoehe():
    z = lies('titel: "A"\nzeilen:\n  - hoehe: 297\n').zeilen[0]
    assert z.hoehe == 297


@pytest.mark.parametrize("n", [1, 2])
def test_neigung(n):
    assert lies(f'titel: "A"\nzeilen:\n  - neig: {n}\n').zeilen[0].neig == n


def test_unzulaessige_neigung():
    with pytest.raises(DatenFehler, match="1 oder 2"):
        lies('titel: "A"\nzeilen:\n  - neig: 3\n')


@pytest.mark.parametrize("s", daten.SYMBOLE)
def test_zulaessige_symbole(s):
    assert lies(f'titel: "A"\nzeilen:\n  - sym: "{s}"\n').zeilen[0].sym == s


def test_unzulaessiges_symbol():
    with pytest.raises(DatenFehler) as e:
        lies('titel: "A"\nzeilen:\n  - sym: "@"\n')
    assert "▽" in str(e.value)


def test_fallende_kilometrierung():
    fp = lies('titel: "A"\nzeilen:\n  - km: 116.1\n  - km: 115.7\n  - km: 114.9\n')
    assert [z.km for z in fp.zeilen] == [
        Decimal("116.1"),
        Decimal("115.7"),
        Decimal("114.9"),
    ]


def test_sprung_in_der_kilometrierung():
    fp = lies('titel: "A"\nzeilen:\n  - km: 65.8\n  - km: 116.4\n')
    assert [z.km for z in fp.zeilen] == [Decimal("65.8"), Decimal("116.4")]


def test_zu_viele_nachkommastellen():
    with pytest.raises(DatenFehler, match="Nachkommastelle"):
        lies('titel: "A"\nzeilen:\n  - km: 12.345\n')


def test_ganze_kilometer_behalten_die_nachkommastelle():
    assert lies('titel: "A"\nzeilen:\n  - km: 12\n').zeilen[0].km == Decimal("12")


def test_unzulaessiger_seitenmodus():
    with pytest.raises(DatenFehler, match="einzelseite"):
        daten.aus_dict({"titel": "A", "zeilen": [], "seiten": "a3"})


def test_neigung_stil_wahlbar():
    fp = daten.aus_dict({"titel": "A", "zeilen": [], "neigung_stil": "winkel"})
    assert fp.neigung_stil == "winkel"


def test_vorlage_ist_unveraendert_lauffaehig(tmp_path):
    """vorlage.yaml muss ohne Bearbeitung fehlerfrei rendern."""
    from pathlib import Path

    from bfp import render

    wurzel = Path(__file__).resolve().parent.parent
    plan = daten.lies(wurzel / "plaene" / "vorlage.yaml")
    doc, warnungen = render.rendere(plan)
    assert warnungen == []
    render.schreibe(doc, tmp_path / "vorlage.pdf")
    assert (tmp_path / "vorlage.pdf").is_file()


def test_frankenbahn_geruest_ist_lauffaehig(tmp_path):
    from pathlib import Path

    from bfp import render

    wurzel = Path(__file__).resolve().parent.parent
    plan = daten.lies(wurzel / "plaene" / "frankenbahn.yaml")
    doc, warnungen = render.rendere(plan)
    assert warnungen == []
    render.schreibe(doc, tmp_path / "frankenbahn.pdf")
    assert (tmp_path / "frankenbahn.pdf").is_file()
