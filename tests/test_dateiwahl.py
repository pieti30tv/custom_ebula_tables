"""Prüft die Abfrage des Eingabepfads bei fehlendem Argument."""

from pathlib import Path

import pytest

from bfp import cli

PLAN = """
titel: "A - B"
zeilen:
  - km: 0.0
    bf: "A"
    v: 100
"""


@pytest.fixture
def projekt(tmp_path, monkeypatch):
    """Ein Arbeitsverzeichnis mit plaene/ und Dateien ausserhalb davon."""
    (tmp_path / "plaene" / "Beispiele").mkdir(parents=True)
    for rel in ("plaene/eins.yaml", "plaene/zwei.yaml", "plaene/Beispiele/drei.yaml"):
        (tmp_path / rel).write_text(PLAN, encoding="utf-8")
    # Ausserhalb von plaene/ — darf nicht in der Auswahl auftauchen.
    (tmp_path / "tests" / "fixtures").mkdir(parents=True)
    (tmp_path / "tests" / "fixtures" / "fixture.yaml").write_text(PLAN, encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    return tmp_path


def antworten(monkeypatch, *eingaben):
    """Legt die angegebenen Eingaben für input() bereit."""
    folge = iter(eingaben)
    monkeypatch.setattr("builtins.input", lambda _frage="": next(folge))


def terminal(monkeypatch, an=True):
    monkeypatch.setattr(cli, "_ist_terminal", lambda: an)


# ---------------------------------------------------------------------------
# Kandidatensuche
# ---------------------------------------------------------------------------


def test_findet_dateien_rekursiv_und_sortiert(projekt):
    gefunden = cli.fahrplandateien()
    assert gefunden == sorted(gefunden)
    assert Path("plaene/Beispiele/drei.yaml") in gefunden
    assert len(gefunden) == 3


def test_findet_nichts_ausserhalb_von_plaene(projekt):
    gefunden = cli.fahrplandateien()
    assert all("fixtures" not in str(p) for p in gefunden)


def test_nummerierung_ist_zwischen_aufrufen_stabil(projekt):
    assert cli.fahrplandateien() == cli.fahrplandateien()


def test_fehlendes_verzeichnis_liefert_leere_liste(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert cli.fahrplandateien() == []


def test_leeres_verzeichnis_liefert_leere_liste(tmp_path, monkeypatch):
    (tmp_path / "plaene").mkdir()
    monkeypatch.chdir(tmp_path)
    assert cli.fahrplandateien() == []


# ---------------------------------------------------------------------------
# Auswertung der Eingabe
# ---------------------------------------------------------------------------


def test_auswahl_per_nummer(projekt, monkeypatch):
    antworten(monkeypatch, "2")
    assert cli.frage_per_zeile() == cli.fahrplandateien()[1]


def test_leere_eingabe_nimmt_die_vorgabe(projekt, monkeypatch):
    antworten(monkeypatch, "")
    assert cli.frage_per_zeile() == cli.fahrplandateien()[0]


def test_auswahl_per_pfad_ausserhalb_der_liste(projekt, monkeypatch):
    antworten(monkeypatch, "tests/fixtures/fixture.yaml")
    assert cli.frage_per_zeile() == Path("tests/fixtures/fixture.yaml")


def test_nummer_ausserhalb_der_liste_fragt_erneut(projekt, monkeypatch, capsys):
    antworten(monkeypatch, "9", "1")
    assert cli.frage_per_zeile() == cli.fahrplandateien()[0]
    fehler = capsys.readouterr().err
    assert "zwischen 1 und 3" in fehler


def test_nummer_ausserhalb_wird_nicht_als_pfad_gelesen(projekt, monkeypatch, capsys):
    """Wer 9 tippt, meint die Liste — nicht eine Datei namens '9'."""
    Path("9").write_text(PLAN, encoding="utf-8")
    antworten(monkeypatch, "9", "1")
    assert cli.frage_per_zeile() == cli.fahrplandateien()[0]
    assert "zwischen 1 und 3" in capsys.readouterr().err


def test_nicht_vorhandener_pfad_fragt_erneut(projekt, monkeypatch, capsys):
    antworten(monkeypatch, "gibtsnicht.yaml", "2")
    assert cli.frage_per_zeile() == cli.fahrplandateien()[1]
    assert "nicht gefunden" in capsys.readouterr().err


def test_obergrenze_bricht_ab(projekt, monkeypatch, capsys):
    antworten(monkeypatch, *["gibtsnicht.yaml"] * cli.MAX_VERSUCHE)
    assert cli.frage_per_zeile() is None
    assert f"Nach {cli.MAX_VERSUCHE} Versuchen" in capsys.readouterr().err


# ---------------------------------------------------------------------------
# Ohne Auswahlliste
# ---------------------------------------------------------------------------


def test_ohne_kandidaten_nur_pfadfrage(tmp_path, monkeypatch):
    (tmp_path / "plan.yaml").write_text(PLAN, encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    antworten(monkeypatch, "plan.yaml")
    assert cli.frage_per_zeile() == Path("plan.yaml")


def test_ohne_kandidaten_bricht_leere_eingabe_ab(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    antworten(monkeypatch, "")
    assert cli.frage_per_zeile() is None
    assert "Abgebrochen" in capsys.readouterr().err


def test_ohne_kandidaten_ist_eine_ziffer_ein_dateiname(tmp_path, monkeypatch):
    (tmp_path / "7").write_text(PLAN, encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    antworten(monkeypatch, "7")
    assert cli.frage_per_zeile() == Path("7")


# ---------------------------------------------------------------------------
# Abbruch
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("fehler", [KeyboardInterrupt, EOFError])
def test_abbruch_ohne_traceback(projekt, monkeypatch, capsys, fehler):
    def wirft(_frage=""):
        raise fehler()

    monkeypatch.setattr("builtins.input", wirft)
    assert cli.frage_per_zeile() is None
    ausgabe = capsys.readouterr()
    assert "Abgebrochen" in ausgabe.err
    assert "Traceback" not in ausgabe.err + ausgabe.out


@pytest.mark.parametrize("fehler", [KeyboardInterrupt, EOFError])
def test_abbruch_erzeugt_keine_datei(projekt, monkeypatch, fehler):
    def wirft(_frage=""):
        raise fehler()

    monkeypatch.setattr("builtins.input", wirft)
    terminal(monkeypatch)
    assert cli.main([]) == 2
    assert not list(Path("plaene").rglob("*.pdf"))


# ---------------------------------------------------------------------------
# Einbindung in main
# ---------------------------------------------------------------------------


def test_aufruf_ohne_argument_im_terminal(projekt, monkeypatch, capsys):
    terminal(monkeypatch)
    antworten(monkeypatch, "2")
    assert cli.main([]) == 0
    gewaehlt = cli.fahrplandateien()[1]
    assert gewaehlt.with_suffix(".pdf").is_file()
    assert str(gewaehlt.with_suffix(".pdf")) in capsys.readouterr().out


def test_ohne_terminal_wird_nicht_gefragt(projekt, monkeypatch, capsys):
    terminal(monkeypatch, an=False)

    def darf_nicht(_frage=""):
        raise AssertionError("es wurde gefragt, obwohl kein Terminal vorliegt")

    monkeypatch.setattr("builtins.input", darf_nicht)
    assert cli.main([]) == 2
    assert "Kein Eingabepfad" in capsys.readouterr().err


def test_aufruf_mit_argument_fragt_nicht(projekt, monkeypatch):
    terminal(monkeypatch)

    def darf_nicht(_frage=""):
        raise AssertionError("es wurde gefragt, obwohl ein Pfad übergeben wurde")

    monkeypatch.setattr("builtins.input", darf_nicht)
    assert cli.main(["plaene/eins.yaml"]) == 0
    assert Path("plaene/eins.pdf").is_file()


def test_nur_optionen_ohne_pfad_fragt(projekt, monkeypatch, tmp_path):
    terminal(monkeypatch)
    antworten(monkeypatch, "1")
    ziel = tmp_path / "eigenes.pdf"
    assert cli.main(["-o", str(ziel)]) == 0
    assert ziel.is_file()


def test_ausgabepfad_wird_aus_der_auswahl_abgeleitet(projekt, monkeypatch):
    terminal(monkeypatch)
    antworten(monkeypatch, "3")
    assert cli.main([]) == 0
    gewaehlt = cli.fahrplandateien()[2]
    assert gewaehlt.with_suffix(".pdf").is_file()


def test_unterbefehl_bauen_ohne_pfad_fragt(projekt, monkeypatch):
    terminal(monkeypatch)
    antworten(monkeypatch, "1")
    assert cli.main(["bauen"]) == 0
    assert cli.fahrplandateien()[0].with_suffix(".pdf").is_file()


def test_vergleichen_bleibt_unveraendert(projekt, monkeypatch):
    """Der Vergleichsmodus bekommt keine Abfrage."""
    terminal(monkeypatch)

    def darf_nicht(_frage=""):
        raise AssertionError("vergleichen darf nicht fragen")

    monkeypatch.setattr("builtins.input", darf_nicht)
    with pytest.raises(SystemExit):
        cli.main(["vergleichen"])


# ---------------------------------------------------------------------------
# Menü-Pfad (statt der Zeileneingabe)
# ---------------------------------------------------------------------------


def menue_mit(monkeypatch, *folge):
    """Erzwingt den Menüpfad und spielt eine Tastenfolge ein."""
    import io

    from bfp import menue

    monkeypatch.setattr(menue, "rohmodus_moeglich", lambda: True)
    it = iter(folge)
    echt = menue.waehle

    def gefuehrt(frage, eintraege, strom=None, taste_lesen=None, vorbelegung=""):
        return echt(
            frage,
            eintraege,
            strom=io.StringIO(),
            taste_lesen=lambda: next(it),
            vorbelegung=vorbelegung,
        )

    monkeypatch.setattr(menue, "waehle", gefuehrt)


def menue_liefert(monkeypatch, auswahl):
    """Ersetzt das Menü durch eine feste Antwort und merkt sich die Einträge."""
    from bfp import menue

    gesehen = {}
    monkeypatch.setattr(menue, "rohmodus_moeglich", lambda: True)

    def merke(frage, eintraege, strom=None, taste_lesen=None, vorbelegung=""):
        gesehen["eintraege"] = eintraege
        return auswahl(eintraege)

    monkeypatch.setattr(menue, "waehle", merke)
    return gesehen


def test_menue_auswahl_erzeugt_pdf(projekt, monkeypatch):
    from bfp import menue

    terminal(monkeypatch)
    menue_mit(monkeypatch, menue.RUNTER, menue.ENTER)
    assert cli.main([]) == 0
    assert cli.fahrplandateien()[1].with_suffix(".pdf").is_file()


def test_menue_zeigt_titel_als_zusatzinfo(projekt, monkeypatch):
    gesehen = menue_liefert(monkeypatch, lambda e: e[0])
    cli.frage_nach_datei()
    zusatz = [e.zusatz for e in gesehen["eintraege"] if not e.editierbar]
    assert zusatz and all(z == "A - B" for z in zusatz)


def test_menue_hat_bearbeitbaren_eintrag_am_ende(projekt, monkeypatch):
    gesehen = menue_liefert(monkeypatch, lambda e: e[0])
    cli.frage_nach_datei()
    letzter = gesehen["eintraege"][-1]
    assert letzter.beschriftung == cli.EIGENER_PFAD
    assert letzter.editierbar is True


def test_esc_im_menue_bricht_ab(projekt, monkeypatch, capsys):
    terminal(monkeypatch)
    menue_liefert(monkeypatch, lambda e: None)
    assert cli.main([]) == 2
    assert "Abgebrochen" in capsys.readouterr().err
    assert not list(Path("plaene").rglob("*.pdf"))


def test_rueckfall_auf_zeileneingabe(projekt, monkeypatch):
    """Ohne Rohmodus greift die bisherige Zahleneingabe."""
    from bfp import menue

    monkeypatch.setattr(menue, "rohmodus_moeglich", lambda: False)
    antworten(monkeypatch, "2")
    assert cli.frage_nach_datei() == cli.fahrplandateien()[1]


def test_rueckfall_wenn_menue_mitten_drin_scheitert(projekt, monkeypatch):
    from bfp import menue

    def scheitert(*a, **kw):
        raise menue.MenueNichtVerfuegbar("kein Rohmodus")

    monkeypatch.setattr(menue, "waehle", scheitert)
    antworten(monkeypatch, "1")
    assert cli.frage_nach_datei() == cli.fahrplandateien()[0]


# ---------------------------------------------------------------------------
# Eigenen Pfad im Menü tippen
# ---------------------------------------------------------------------------


def tippe(text):
    """Tastenfolge, die einen Text eintippt."""
    return list(text)


def test_getippter_pfad_wird_uebernommen(projekt, monkeypatch):
    from bfp import menue

    ziel = "tests/fixtures/fixture.yaml"
    menue_mit(monkeypatch, menue.ENDE, *tippe(ziel), menue.ENTER)
    assert cli.frage_nach_datei() == Path(ziel)


def test_ziffern_landen_im_text_statt_zu_springen(projekt, monkeypatch):
    """Auf dem bearbeitbaren Eintrag muss '1' getippt und nicht gesprungen werden."""
    from bfp import menue

    Path("plaene/9.yaml").write_text(PLAN, encoding="utf-8")
    menue_mit(monkeypatch, menue.ENDE, *tippe("plaene/9.yaml"), menue.ENTER)
    assert cli.frage_nach_datei() == Path("plaene/9.yaml")


def test_ruecktaste_loescht_zeichen(projekt, monkeypatch):
    from bfp import menue

    folge = [menue.ENDE, *tippe("plaene/einsX"), menue.RUECKTASTE, *tippe(".yaml"),
             menue.ENTER]
    menue_mit(monkeypatch, *folge)
    assert cli.frage_nach_datei() == Path("plaene/eins.yaml")


def test_enter_bei_leerem_textfeld_waehlt_nichts(projekt, monkeypatch):
    """Enter auf dem leeren Textfeld darf keinen leeren Pfad liefern."""
    from bfp import menue

    menue_mit(monkeypatch, menue.ENDE, menue.ENTER, menue.POS1, menue.ENTER)
    assert cli.frage_nach_datei() == cli.fahrplandateien()[0]


def test_strg_c_beim_tippen_bricht_ab(projekt, monkeypatch, capsys):
    from bfp import menue

    menue_mit(monkeypatch, menue.ENDE, *tippe("plae"), menue.ABBRUCH)
    assert cli.frage_nach_datei() is None
    assert "Abgebrochen" in capsys.readouterr().err


def test_nicht_vorhandener_getippter_pfad_fragt_erneut(projekt, monkeypatch, capsys):
    """Das Getippte bleibt beim erneuten Anzeigen stehen."""
    from bfp import menue

    gesehen = []
    monkeypatch.setattr(menue, "rohmodus_moeglich", lambda: True)
    antwortenfolge = iter(["gibtsnicht.yaml", "plaene/eins.yaml"])

    def merke(frage, eintraege, strom=None, taste_lesen=None, vorbelegung=""):
        gesehen.append(vorbelegung)
        from dataclasses import replace

        text = next(antwortenfolge)
        return replace(eintraege[-1], beschriftung=text, wert=text)

    monkeypatch.setattr(menue, "waehle", merke)
    assert cli.frage_nach_datei() == Path("plaene/eins.yaml")
    assert "nicht gefunden" in capsys.readouterr().err
    # Beim zweiten Anlauf war das Getippte vorbelegt.
    assert gesehen == ["", "gibtsnicht.yaml"]
