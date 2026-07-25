"""Prüft die Kommandozeile."""

import fitz
import pytest

from bfp import cli

GUELTIG = """
titel: "A - B"
zeilen:
  - km: 0.0
    bf: "A"
    v: 100
  - km: 1.0
    punkt: "Esig"
"""


@pytest.fixture
def eingabe(tmp_path):
    p = tmp_path / "plan.yaml"
    p.write_text(GUELTIG, encoding="utf-8")
    return p


def test_aufruf_mit_ausgabepfad(eingabe, tmp_path, capsys):
    ziel = tmp_path / "raus.pdf"
    assert cli.main([str(eingabe), "-o", str(ziel)]) == 0
    assert ziel.is_file()
    ausgabe = capsys.readouterr().out
    assert "1 Seite" in ausgabe
    assert "2 Zeile" in ausgabe


def test_aufruf_ohne_ausgabepfad(eingabe):
    assert cli.main([str(eingabe)]) == 0
    assert eingabe.with_suffix(".pdf").is_file()


def test_unterbefehl_bauen_ist_optional(eingabe, tmp_path):
    ziel = tmp_path / "x.pdf"
    assert cli.main(["bauen", str(eingabe), "-o", str(ziel)]) == 0
    assert ziel.is_file()


def test_fehlerhafte_eingabe(tmp_path, capsys):
    kaputt = tmp_path / "kaputt.yaml"
    kaputt.write_text('titel: "A"\nzeilen:\n  - neig: 9\n', encoding="utf-8")
    assert cli.main([str(kaputt)]) == 1
    assert "Fehler" in capsys.readouterr().err
    assert not kaputt.with_suffix(".pdf").exists()


def test_fehlende_datei(tmp_path, capsys):
    assert cli.main([str(tmp_path / "gibtsnicht.yaml")]) != 0


def test_warnung_erscheint_und_datei_entsteht(tmp_path, capsys):
    p = tmp_path / "schnell.yaml"
    p.write_text('titel: "A"\nzeilen:\n  - v: 200\n', encoding="utf-8")
    assert cli.main([str(p)]) == 0
    assert "Warnung" in capsys.readouterr().err
    assert p.with_suffix(".pdf").is_file()


def test_vergleichsmodus(eingabe, tmp_path, capsys):
    a, b = tmp_path / "a.pdf", tmp_path / "b.pdf"
    cli.main([str(eingabe), "-o", str(a)])
    cli.main([str(eingabe), "-o", str(b)])
    diag = tmp_path / "diag"
    assert cli.main(["vergleichen", str(a), str(b), "--diagnose", str(diag)]) == 0
    ausgabe = capsys.readouterr().out
    assert "0.0000 %" in ausgabe
    assert (diag / "seite1.png").is_file()


def test_vergleich_bei_unterschiedlicher_seitenzahl(eingabe, tmp_path, capsys):
    eine = tmp_path / "eine.pdf"
    cli.main([str(eingabe), "-o", str(eine)])

    viele_quelle = tmp_path / "viele.yaml"
    zeilen = "\n".join(f'  - {{km: {i / 10}, punkt: "P{i}"}}' for i in range(150))
    viele_quelle.write_text(f'titel: "A"\nzeilen:\n{zeilen}\n', encoding="utf-8")
    viele = tmp_path / "viele.pdf"
    cli.main([str(viele_quelle), "-o", str(viele)])
    assert fitz.open(str(viele)).page_count == 3

    assert cli.main(["vergleichen", str(eine), str(viele)]) == 1
    assert "Seitenzahl" in capsys.readouterr().err


def test_eigene_schriftdatei(eingabe, tmp_path):
    ziel = tmp_path / "font.pdf"
    schrift = "bfp/fonts/Arimo-Regular.ttf"
    assert (
        cli.main([str(eingabe), "-o", str(ziel), "--font", schrift]) == 0
    )
    assert ziel.is_file()


def test_unbekannte_schriftdatei(eingabe, tmp_path, capsys):
    assert cli.main([str(eingabe), "-o", str(tmp_path / "x.pdf"), "--font", "/gibts/nicht.ttf"]) == 1
    assert "Schriftdatei" in capsys.readouterr().err
