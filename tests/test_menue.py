"""Prüft das Pfeiltasten-Menü."""

import io
import sys

import pytest

from bfp import menue
from bfp.menue import Eintrag

DREI = [
    Eintrag("eins.yaml", wert=1, zusatz="A - B"),
    Eintrag("zwei.yaml", wert=2, zusatz="C - D"),
    Eintrag("drei.yaml", wert=3),
]


@pytest.fixture(autouse=True)
def ohne_farbe(monkeypatch):
    """Vorgabe für alle Tests: keine ANSI-Sequenzen im Weg."""
    monkeypatch.setenv("NO_COLOR", "1")


def tasten(*folge):
    """Ersetzt lies_taste durch eine feste Tastenfolge."""
    it = iter(folge)
    return lambda: next(it)


def lauf(*folge, eintraege=None, frage="Frage?"):
    strom = io.StringIO()
    gewaehlt = menue.waehle(
        frage, eintraege or DREI, strom=strom, taste_lesen=tasten(*folge)
    )
    return gewaehlt, strom.getvalue()


# ---------------------------------------------------------------------------
# Sequenzauswertung
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "folge,erwartet",
    [
        ("[A", menue.HOCH),
        ("OA", menue.HOCH),
        ("[B", menue.RUNTER),
        ("OB", menue.RUNTER),
        ("[H", menue.POS1),
        ("[F", menue.ENDE),
    ],
)
def test_bekannte_sequenzen(folge, erwartet):
    assert menue._deute_sequenz(folge) == erwartet


def test_unbekannte_sequenz_wird_verworfen():
    assert menue._deute_sequenz("[Z") is None


@pytest.mark.parametrize(
    "zeichen,erwartet",
    [
        ("\r", menue.ENTER),
        ("\n", menue.ENTER),
        ("\x03", menue.ABBRUCH),
        ("\x04", menue.ABBRUCH),
        ("\x1b", menue.ESC),
        ("2", "2"),
    ],
)
def test_einzelzeichen(zeichen, erwartet):
    assert menue._uebersetze_zeichen(zeichen) == erwartet


# ---------------------------------------------------------------------------
# Darstellung
# ---------------------------------------------------------------------------


def test_aufbau_der_ausgabe():
    zeilen = menue.zeichne("Welche Datei?", DREI, 0, farbig=False, sichtbar=10)
    text = "\n".join(zeilen)
    assert zeilen[0] == "Welche Datei?"
    assert zeilen[1] == ""
    assert "1. eins.yaml" in text
    assert "2. zwei.yaml" in text
    assert "3. drei.yaml" in text
    assert zeilen[-1] == menue.FUSSZEILE


def test_fusszeile_nennt_die_tasten():
    assert "Enter" in menue.FUSSZEILE
    assert "↑" in menue.FUSSZEILE and "↓" in menue.FUSSZEILE
    assert "Esc" in menue.FUSSZEILE


def test_caret_nur_beim_markierten_eintrag():
    zeilen = menue.zeichne("F", DREI, 1, farbig=False, sichtbar=10)
    mit_caret = [z for z in zeilen if menue.CARET in z]
    assert len(mit_caret) == 1
    assert "zwei.yaml" in mit_caret[0]


def test_beschriftungen_stehen_buendig():
    zeilen = menue.zeichne("F", DREI, 1, farbig=False, sichtbar=10)
    spalten = [z.index(".yaml") for z in zeilen if ".yaml" in z]
    assert len(set(spalten)) == 1


def test_zusatzinfo_als_eigene_zeile():
    zeilen = menue.zeichne("F", DREI, 0, farbig=False, sichtbar=10)
    assert any(z.strip() == "A - B" for z in zeilen)


def test_eintrag_ohne_zusatzinfo_bekommt_keine_zweitzeile():
    zeilen = menue.zeichne("F", DREI, 0, farbig=False, sichtbar=10)
    # drei.yaml hat keine Zusatzinfo -> direkt danach kommt die Leerzeile
    i = next(n for n, z in enumerate(zeilen) if "drei.yaml" in z)
    assert zeilen[i + 1] == ""


# ---------------------------------------------------------------------------
# Farbe
# ---------------------------------------------------------------------------


def test_no_color_unterdrueckt_farbe(monkeypatch):
    monkeypatch.setenv("NO_COLOR", "1")
    assert menue.farbe_an(io.StringIO()) is False
    zeilen = menue.zeichne("F", DREI, 0, sichtbar=10)
    assert not any("\x1b[" in z for z in zeilen)


def test_term_dumb_unterdrueckt_farbe(monkeypatch):
    monkeypatch.delenv("NO_COLOR", raising=False)
    monkeypatch.setenv("TERM", "dumb")
    assert menue.farbe_an(io.StringIO()) is False


def test_markierung_ohne_farbe_erkennbar():
    zeilen = menue.zeichne("F", DREI, 2, farbig=False, sichtbar=10)
    markiert = [z for z in zeilen if menue.CARET in z]
    assert markiert and "drei.yaml" in markiert[0]


def test_farbe_erzeugt_sequenzen():
    zeilen = menue.zeichne("F", DREI, 0, farbig=True, sichtbar=10)
    assert any("\x1b[" in z for z in zeilen)


# ---------------------------------------------------------------------------
# Scrollfenster
# ---------------------------------------------------------------------------


def test_sichtbare_zeilen_obergrenze():
    assert menue.sichtbare_zeilen(hoehe=200) == menue.MAX_SICHTBAR


def test_sichtbare_zeilen_untergrenze():
    assert menue.sichtbare_zeilen(hoehe=4) == menue.MIN_SICHTBAR


def test_kurze_liste_ohne_hinweise():
    zeilen = menue.zeichne("F", DREI, 0, farbig=False, sichtbar=10)
    assert not any("weitere" in z for z in zeilen)


def test_fenster_wandert_nach_unten_mit():
    viele = [Eintrag(f"d{i}.yaml") for i in range(20)]
    oben = menue.fensterlage(markiert=12, anzahl=20, sichtbar=5, oben=0)
    assert oben <= 12 < oben + 5


def test_fenster_wandert_nach_oben_mit():
    oben = menue.fensterlage(markiert=2, anzahl=20, sichtbar=5, oben=10)
    assert oben == 2


def test_hinweise_auf_verborgene_eintraege():
    viele = [Eintrag(f"d{i}.yaml") for i in range(20)]
    zeilen = menue.zeichne("F", viele, 10, oben=8, sichtbar=5, farbig=False)
    text = "\n".join(zeilen)
    assert "↑ 8 weitere" in text
    assert "↓ 7 weitere" in text


def test_keine_hinweiszeile_am_listenanfang():
    viele = [Eintrag(f"d{i}.yaml") for i in range(20)]
    zeilen = menue.zeichne("F", viele, 0, oben=0, sichtbar=5, farbig=False)
    assert not any("↑" in z and "weitere" in z for z in zeilen)


# ---------------------------------------------------------------------------
# Menüschleife
# ---------------------------------------------------------------------------


def test_navigation_nach_unten():
    gewaehlt, _ = lauf(menue.RUNTER, menue.ENTER)
    assert gewaehlt.wert == 2


def test_navigation_nach_oben():
    gewaehlt, _ = lauf(menue.RUNTER, menue.HOCH, menue.ENTER)
    assert gewaehlt.wert == 1


def test_umlauf_am_listenende():
    gewaehlt, _ = lauf(menue.RUNTER, menue.RUNTER, menue.RUNTER, menue.ENTER)
    assert gewaehlt.wert == 1


def test_umlauf_am_listenanfang():
    gewaehlt, _ = lauf(menue.HOCH, menue.ENTER)
    assert gewaehlt.wert == 3


def test_pos1_und_ende():
    assert lauf(menue.ENDE, menue.ENTER)[0].wert == 3
    assert lauf(menue.ENDE, menue.POS1, menue.ENTER)[0].wert == 1


def test_auswahl_mit_enter():
    gewaehlt, _ = lauf(menue.ENTER)
    assert gewaehlt.wert == 1


def test_direktauswahl_per_ziffer():
    gewaehlt, _ = lauf("2")
    assert gewaehlt.wert == 2


def test_ziffer_ausserhalb_bleibt_wirkungslos():
    gewaehlt, _ = lauf("9", menue.ENTER)
    assert gewaehlt.wert == 1


def test_abbruch_mit_esc():
    gewaehlt, _ = lauf(menue.ESC)
    assert gewaehlt is None


def test_abbruch_mit_strg_c():
    gewaehlt, _ = lauf(menue.ABBRUCH)
    assert gewaehlt is None


def test_leere_liste_ergibt_keine_auswahl():
    assert menue.waehle("F", [], strom=io.StringIO(), taste_lesen=tasten()) is None


def test_cursor_wird_wieder_eingeblendet(monkeypatch):
    """Auch bei einer Ausnahme in der Schleife."""

    def wirft():
        raise RuntimeError("Fehler in der Schleife")

    strom = io.StringIO()
    with pytest.raises(RuntimeError):
        menue.waehle("F", DREI, strom=strom, taste_lesen=wirft)
    ausgabe = strom.getvalue()
    # Wurde der Cursor ausgeblendet, muss er auch wieder an sein.
    assert ausgabe.count("\x1b[?25l") == ausgabe.count("\x1b[?25h")


def test_menue_raeumt_seine_zeilen_weg():
    _, ausgabe = lauf(menue.ENTER)
    assert "\x1b[2K" in ausgabe  # Zeilen wurden gelöscht


def test_nicht_verfuegbar_ohne_rohmodus(monkeypatch):
    """Ohne eigenen Tastenleser und ohne Rohmodus meldet das Menü sich ab."""
    monkeypatch.setattr(menue, "rohmodus_moeglich", lambda: False)
    with pytest.raises(menue.MenueNichtVerfuegbar):
        menue.waehle("F", DREI, strom=io.StringIO())


def test_eigener_tastenleser_braucht_keinen_rohmodus(monkeypatch):
    monkeypatch.setattr(menue, "rohmodus_moeglich", lambda: False)
    gewaehlt = menue.waehle(
        "F", DREI, strom=io.StringIO(), taste_lesen=tasten(menue.ENTER)
    )
    assert gewaehlt.wert == 1


def test_rohmodus_unmoeglich_bei_term_dumb(monkeypatch):
    monkeypatch.setenv("TERM", "dumb")
    assert menue.rohmodus_moeglich() is False


# ---------------------------------------------------------------------------
# Titel
# ---------------------------------------------------------------------------


def test_titel_wird_gelesen(tmp_path):
    p = tmp_path / "p.yaml"
    p.write_text('titel: "Stuttgart Hbf - Heilbronn Hbf"\nzeilen: []\n', encoding="utf-8")
    assert menue.titel_von(p) == "Stuttgart Hbf - Heilbronn Hbf"


def test_titel_ohne_anfuehrungszeichen(tmp_path):
    p = tmp_path / "p.yaml"
    p.write_text("titel: A - B\n", encoding="utf-8")
    assert menue.titel_von(p) == "A - B"


def test_fehlender_titel_ergibt_leer(tmp_path):
    p = tmp_path / "p.yaml"
    p.write_text("zeilen: []\n", encoding="utf-8")
    assert menue.titel_von(p) == ""


def test_auskommentierter_titel_greift_nicht(tmp_path):
    p = tmp_path / "p.yaml"
    p.write_text('# titel: "Kommentar"\nzeilen: []\n', encoding="utf-8")
    assert menue.titel_von(p) == ""


def test_defekte_datei_ergibt_leer(tmp_path):
    p = tmp_path / "p.yaml"
    p.write_bytes(b"\xff\xfe kaputt")
    assert menue.titel_von(p) == ""


def test_fehlende_datei_ergibt_leer(tmp_path):
    assert menue.titel_von(tmp_path / "gibtsnicht.yaml") == ""


def test_titel_zu_weit_unten_wird_nicht_gelesen(tmp_path):
    p = tmp_path / "p.yaml"
    p.write_text("\n" * 60 + 'titel: "Spät"\n', encoding="utf-8")
    assert menue.titel_von(p) == ""


def test_defekte_datei_bleibt_auswaehlbar(tmp_path):
    """Ein Tippfehler in der YAML darf die Datei nicht aus der Liste werfen."""
    p = tmp_path / "kaputt.yaml"
    p.write_text("titel: [unvollstaendig\n", encoding="utf-8")
    zusatz = menue.titel_von(p)
    eintrag = Eintrag(str(p), wert=p, zusatz=zusatz)
    zeilen = menue.zeichne("F", [eintrag], 0, farbig=False, sichtbar=10)
    assert any("kaputt.yaml" in z for z in zeilen)


# ---------------------------------------------------------------------------
# Echtes Terminal: prüft den Rohmodus-Pfad, den die übrigen Tests umgehen
# ---------------------------------------------------------------------------


@pytest.fixture
def pseudoterminal(monkeypatch):
    """Hängt sys.stdin an ein Pseudo-Terminal, damit der Rohmodus greift."""
    import os
    import pty

    monkeypatch.delenv("TERM", raising=False)
    haupt, neben = pty.openpty()
    stdin = os.fdopen(neben, "r", buffering=1)
    monkeypatch.setattr(sys, "stdin", stdin)

    def sende(text):
        os.write(haupt, text.encode())

    yield sende
    stdin.close()
    os.close(haupt)


@pytest.mark.parametrize(
    "folge,erwartet",
    [
        ("\x1b[A", menue.HOCH),
        ("\x1b[B", menue.RUNTER),
        ("\x1bOA", menue.HOCH),
        ("\x1bOB", menue.RUNTER),
        ("\r", menue.ENTER),
        ("\x03", menue.ABBRUCH),
        ("5", "5"),
    ],
)
def test_lies_taste_am_echten_terminal(pseudoterminal, folge, erwartet):
    with menue.rohmodus():
        pseudoterminal(folge)
        assert menue.lies_taste() == erwartet


def test_einzelnes_esc_am_echten_terminal(pseudoterminal):
    """Esc ohne Folgezeichen darf nicht als Pfeiltaste gelten."""
    with menue.rohmodus():
        pseudoterminal("\x1b")
        assert menue.lies_taste() == menue.ESC


def test_mehrere_tasten_hintereinander(pseudoterminal):
    """Im Rohmodus dürfen zwischendurch eintreffende Tasten nicht verloren gehen."""
    with menue.rohmodus():
        pseudoterminal("\x1b[B\x1b[B\r")
        assert menue.lies_taste() == menue.RUNTER
        assert menue.lies_taste() == menue.RUNTER
        assert menue.lies_taste() == menue.ENTER


def test_rohmodus_moeglich_am_echten_terminal(pseudoterminal):
    assert menue.rohmodus_moeglich() is True


def test_terminal_wird_wiederhergestellt(pseudoterminal):
    import termios

    fd = sys.stdin.fileno()
    vorher = termios.tcgetattr(fd)
    with menue.rohmodus():
        assert termios.tcgetattr(fd) != vorher  # im Rohmodus
    assert termios.tcgetattr(fd) == vorher


def test_terminal_wird_auch_nach_ausnahme_wiederhergestellt(pseudoterminal):
    import termios

    fd = sys.stdin.fileno()
    vorher = termios.tcgetattr(fd)
    with pytest.raises(RuntimeError):
        with menue.rohmodus():
            raise RuntimeError("Fehler im Rohmodus")
    assert termios.tcgetattr(fd) == vorher


# ---------------------------------------------------------------------------
# Bearbeitbarer Eintrag
# ---------------------------------------------------------------------------

MIT_TEXTFELD = [
    Eintrag("eins.yaml", wert=1),
    Eintrag("zwei.yaml", wert=2),
    Eintrag("Eigenen Pfad eingeben…", editierbar=True),
]


def lauf2(*folge, vorbelegung=""):
    strom = io.StringIO()
    gewaehlt = menue.waehle(
        "Frage?",
        MIT_TEXTFELD,
        strom=strom,
        taste_lesen=tasten(*folge),
        vorbelegung=vorbelegung,
    )
    return gewaehlt


def test_platzhalter_mit_cursor_wenn_markiert_und_leer():
    zeilen = menue.zeichne("F", MIT_TEXTFELD, 2, farbig=False, sichtbar=10)
    zeile = next(z for z in zeilen if menue.CARET in z)
    assert menue.TEXTCURSOR + "Eigenen Pfad eingeben…" in zeile


def test_getippter_text_ersetzt_den_platzhalter():
    zeilen = menue.zeichne(
        "F", MIT_TEXTFELD, 2, farbig=False, sichtbar=10, text="plaene/x.yaml"
    )
    zeile = next(z for z in zeilen if menue.CARET in z)
    assert "plaene/x.yaml" + menue.TEXTCURSOR in zeile
    assert "Eigenen Pfad eingeben" not in zeile


def test_kein_cursor_wenn_nicht_markiert():
    zeilen = menue.zeichne("F", MIT_TEXTFELD, 0, farbig=False, sichtbar=10, text="abc")
    textzeile = next(z for z in zeilen if "Eigenen Pfad" in z)
    assert menue.TEXTCURSOR not in textzeile


def test_tippen_liefert_den_text():
    gewaehlt = lauf2(menue.ENDE, "a", "b", "c", menue.ENTER)
    assert gewaehlt.wert == "abc"
    assert gewaehlt.editierbar is True


def test_ziffern_werden_getippt_nicht_gesprungen():
    gewaehlt = lauf2(menue.ENDE, "1", "2", menue.ENTER)
    assert gewaehlt.wert == "12"


def test_ziffern_springen_auf_nicht_bearbeitbarem_eintrag():
    gewaehlt = lauf2("2")
    assert gewaehlt.wert == 2


def test_ruecktaste_loescht():
    gewaehlt = lauf2(menue.ENDE, "a", "b", menue.RUECKTASTE, "c", menue.ENTER)
    assert gewaehlt.wert == "ac"


def test_ruecktaste_auf_leerem_feld_ist_harmlos():
    gewaehlt = lauf2(menue.ENDE, menue.RUECKTASTE, "x", menue.ENTER)
    assert gewaehlt.wert == "x"


def test_enter_bei_leerem_feld_waehlt_nichts():
    """Enter auf dem leeren Textfeld läuft weiter, statt leer zu liefern."""
    gewaehlt = lauf2(menue.ENDE, menue.ENTER, menue.POS1, menue.ENTER)
    assert gewaehlt.wert == 1


def test_nur_leerzeichen_gilt_als_leer():
    gewaehlt = lauf2(menue.ENDE, " ", menue.ENTER, menue.POS1, menue.ENTER)
    assert gewaehlt.wert == 1


def test_leerzeichen_im_pfad_erlaubt():
    gewaehlt = lauf2(menue.ENDE, *"a b.yaml", menue.ENTER)
    assert gewaehlt.wert == "a b.yaml"


def test_abbruch_beim_tippen():
    assert lauf2(menue.ENDE, "a", menue.ABBRUCH) is None
    assert lauf2(menue.ENDE, "a", menue.ESC) is None


def test_vorbelegung_wird_uebernommen():
    gewaehlt = lauf2(menue.ENDE, menue.ENTER, vorbelegung="plaene/x.yaml")
    assert gewaehlt.wert == "plaene/x.yaml"


def test_text_bleibt_beim_navigieren_erhalten():
    gewaehlt = lauf2(menue.ENDE, "a", menue.HOCH, menue.RUNTER, "b", menue.ENTER)
    assert gewaehlt.wert == "ab"


def test_navigation_funktioniert_auch_im_textfeld():
    gewaehlt = lauf2(menue.ENDE, "a", menue.POS1, menue.ENTER)
    assert gewaehlt.wert == 1
