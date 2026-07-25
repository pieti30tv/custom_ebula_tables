"""Auswahlmenü für das Terminal, bedienbar mit den Pfeiltasten.

Nachgebildet ist die Frageeingabe von Claude Code: Fragezeile, nummerierte
Einträge, Caret vor dem markierten Eintrag, gedimmte Zweitzeile, Fußzeile mit
den Tastenhinweisen.

Das Modul ist in drei Schichten aufgeteilt, damit nur die unterste ein echtes
Terminal braucht:

* :func:`lies_taste` liest einen Tastendruck — braucht ein Terminal.
* :func:`zeichne` baut die auszugebenden Zeilen — reine Funktion.
* :func:`waehle` verbindet beides — testbar, indem ``lies_taste`` ersetzt wird.
"""

from __future__ import annotations

import contextlib
import os
import re
import select
import shutil
import sys
from dataclasses import dataclass, replace

# --------------------------------------------------------------------------
# Tasten
# --------------------------------------------------------------------------

HOCH = "hoch"
RUNTER = "runter"
ENTER = "enter"
ESC = "esc"
ABBRUCH = "abbruch"
POS1 = "pos1"
ENDE = "ende"
RUECKTASTE = "ruecktaste"

#: Escape-Sequenzen der Pfeil- und Sprungtasten. Terminals senden sowohl die
#: Form mit ``[`` als auch die mit ``O``.
SEQUENZEN = {
    "[A": HOCH,
    "OA": HOCH,
    "[B": RUNTER,
    "OB": RUNTER,
    "[H": POS1,
    "OH": POS1,
    "[F": ENDE,
    "OF": ENDE,
    "[1~": POS1,
    "[4~": ENDE,
}

#: Wartezeit in Sekunden, um ein einzelnes Esc von einer Pfeiltasten-Sequenz
#: zu unterscheiden. Kommt in dieser Spanne nichts nach, war es ein Esc.
ESC_WARTEZEIT = 0.05

# --------------------------------------------------------------------------
# Darstellung
# --------------------------------------------------------------------------

CARET = "❯"

#: Textcursor im bearbeitbaren Eintrag.
TEXTCURSOR = "▏"

#: Höchstzahl gleichzeitig sichtbarer Einträge.
MAX_SICHTBAR = 10

#: Untergrenze, damit auf einem sehr kleinen Terminal nicht alles verschwindet.
MIN_SICHTBAR = 3

#: Zeilen, die neben den Einträgen gebraucht werden: Frage, Leerzeile,
#: Fußzeile und die beiden möglichen Hinweiszeilen.
RAHMENZEILEN = 6

FUSSZEILE = "Enter wählt · ↑/↓ navigiert · Esc bricht ab"

_FARBEN = {
    "frage": "\x1b[1;34m",
    "markiert": "\x1b[1m",
    "gedimmt": "\x1b[2m",
    "aus": "\x1b[0m",
}


class MenueNichtVerfuegbar(Exception):
    """Das Terminal lässt sich nicht in den Rohmodus schalten."""


@dataclass(frozen=True)
class Eintrag:
    """Ein Menüeintrag."""

    beschriftung: str
    wert: object = None
    zusatz: str = ""

    #: Bearbeitbarer Eintrag: ist er markiert, wird Getipptes zum Text und die
    #: Beschriftung dient nur noch als Platzhalter.
    editierbar: bool = False


# --------------------------------------------------------------------------
# Schicht 1: Tastenabfrage
# --------------------------------------------------------------------------


def _posix_moeglich() -> bool:
    try:
        import termios  # noqa: F401
        import tty  # noqa: F401
    except ImportError:
        return False
    try:
        # isatty() ist unverzichtbar: ein Dateideskriptor allein genügt nicht.
        # Auf einer Pipe wirft tty.setraw() "Inappropriate ioctl for device".
        sys.stdin.fileno()
        return bool(sys.stdin.isatty())
    except (AttributeError, ValueError, OSError):
        return False


def rohmodus_moeglich() -> bool:
    """Ob sich für die Tastenabfrage ein Rohmodus einrichten lässt."""
    if os.environ.get("TERM", "") == "dumb":
        return False
    if _posix_moeglich():
        return True
    try:
        import msvcrt  # noqa: F401
    except ImportError:
        return False
    try:
        return bool(sys.stdin.isatty())
    except (AttributeError, ValueError):
        return False


def _deute_sequenz(folge: str) -> str | None:
    """Übersetzt eine Escape-Sequenz in eine benannte Taste."""
    return SEQUENZEN.get(folge)


@contextlib.contextmanager
def rohmodus():
    """Schaltet das Terminal für die Dauer des Blocks in den Rohmodus.

    Der Rohmodus gilt bewusst für die ganze Menüschleife, nicht je Tastendruck:
    zwischen zwei Umschaltungen eintreffende Tastendrücke gingen sonst
    verloren, und das Terminal flackerte bei jedem Anschlag durch den
    Moduswechsel.
    """
    if not _posix_moeglich():
        yield  # Windows: msvcrt liest ohne Rohmodus
        return

    import termios
    import tty

    fd = sys.stdin.fileno()
    alt = termios.tcgetattr(fd)
    try:
        # TCSADRAIN statt des voreingestellten TCSAFLUSH: TCSAFLUSH verwirft
        # bereits eingetippte, noch nicht gelesene Zeichen.
        tty.setraw(fd, termios.TCSADRAIN)
        yield
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, alt)


def _lies_taste_posix() -> str:
    """Liest eine Taste. Setzt voraus, dass der Rohmodus bereits aktiv ist."""
    fd = sys.stdin.fileno()
    # Bewusst os.read statt sys.stdin.read: der gepufferte Textstrom würde
    # eine ganze Escape-Sequenz auf einmal einlesen, worauf select() den
    # Dateideskriptor für leer hielte und die Pfeiltaste als Esc gälte.
    zeichen = _ein_zeichen(fd)
    if not zeichen:
        return ABBRUCH  # Dateiende, entspricht Strg-D
    if zeichen != "\x1b":
        return _uebersetze_zeichen(zeichen)

    # Einzelnes Esc oder Beginn einer Sequenz? Kommt in der Wartezeit nichts
    # nach, war es Esc.
    if not select.select([fd], [], [], ESC_WARTEZEIT)[0]:
        return ESC
    folge = ""
    while len(folge) < 6:
        folge += _ein_zeichen(fd)
        gedeutet = _deute_sequenz(folge)
        if gedeutet:
            return gedeutet
        if not select.select([fd], [], [], ESC_WARTEZEIT)[0]:
            break
    return ""  # unbekannte Sequenz: verwerfen statt fehldeuten


def _ein_zeichen(fd: int) -> str:
    return os.read(fd, 1).decode("utf-8", errors="replace")


def _uebersetze_zeichen(zeichen: str) -> str:
    if zeichen in ("\r", "\n"):
        return ENTER
    if zeichen == "\x03":
        return ABBRUCH
    if zeichen == "\x04":
        return ABBRUCH
    if zeichen == "\x1b":
        return ESC
    if zeichen in ("\x7f", "\x08"):
        return RUECKTASTE
    return zeichen


def _lies_taste_windows() -> str:
    import msvcrt

    zeichen = msvcrt.getwch()
    if zeichen in ("\x00", "\xe0"):  # Sondertaste, zweiter Aufruf liefert den Code
        code = msvcrt.getwch()
        return {"H": HOCH, "P": RUNTER, "G": POS1, "O": ENDE}.get(code, "")
    return _uebersetze_zeichen(zeichen)


def lies_taste() -> str:
    """Liest genau einen Tastendruck und liefert eine benannte Taste."""
    if _posix_moeglich():
        return _lies_taste_posix()
    try:
        return _lies_taste_windows()
    except ImportError:
        raise MenueNichtVerfuegbar("Keine Tastenabfrage möglich.") from None


# --------------------------------------------------------------------------
# Schicht 2: Darstellung
# --------------------------------------------------------------------------


def farbe_an(strom=None) -> bool:
    """Ob ANSI-Farben verwendet werden dürfen."""
    if os.environ.get("NO_COLOR") is not None:
        return False
    if os.environ.get("TERM", "") == "dumb":
        return False
    strom = strom or sys.stdout
    try:
        return bool(strom.isatty())
    except (AttributeError, ValueError):
        return False


def _mal(text: str, rolle: str, farbig: bool) -> str:
    if not farbig or not text:
        return text
    return f"{_FARBEN[rolle]}{text}{_FARBEN['aus']}"


def sichtbare_zeilen(hoehe: int | None = None) -> int:
    """Wie viele Einträge gleichzeitig gezeigt werden."""
    if hoehe is None:
        hoehe = shutil.get_terminal_size().lines
    return max(MIN_SICHTBAR, min(MAX_SICHTBAR, hoehe - RAHMENZEILEN))


def fensterlage(markiert: int, anzahl: int, sichtbar: int, oben: int = 0) -> int:
    """Führt den Ausschnitt so nach, dass die Markierung sichtbar bleibt."""
    if anzahl <= sichtbar:
        return 0
    oben = max(0, min(oben, anzahl - sichtbar))
    if markiert < oben:
        oben = markiert
    elif markiert >= oben + sichtbar:
        oben = markiert - sichtbar + 1
    return oben


def _beschriftung(e: Eintrag, ist_markiert: bool, text: str, farbig: bool) -> str:
    """Beschriftung eines Eintrags, bei bearbeitbaren samt Textcursor."""
    if not (e.editierbar and ist_markiert):
        return e.beschriftung
    if text:
        return f"{text}{TEXTCURSOR}"
    # Noch nichts getippt: Cursor vor dem gedimmten Platzhalter.
    return f"{TEXTCURSOR}{_mal(e.beschriftung, 'gedimmt', farbig)}"


def zeichne(
    frage: str,
    eintraege: list[Eintrag],
    markiert: int,
    oben: int = 0,
    sichtbar: int | None = None,
    farbig: bool | None = None,
    text: str = "",
) -> list[str]:
    """Baut die Zeilen des Menüs, ohne sie auszugeben.

    ``text`` ist der bisher getippte Inhalt des bearbeitbaren Eintrags.
    """
    if farbig is None:
        farbig = farbe_an()
    if sichtbar is None:
        sichtbar = sichtbare_zeilen()

    oben = fensterlage(markiert, len(eintraege), sichtbar, oben)
    unten = min(len(eintraege), oben + sichtbar)
    breite = len(str(len(eintraege)))
    # Caret plus Leerzeichen, damit die Beschriftungen bündig stehen.
    einzug = " " * (len(CARET) + 1 + breite + 2)

    zeilen = [_mal(frage, "frage", farbig), ""]

    if oben > 0:
        zeilen.append(_mal(f"{einzug}↑ {oben} weitere", "gedimmt", farbig))

    for i in range(oben, unten):
        e = eintraege[i]
        kopf = CARET if i == markiert else " " * len(CARET)
        nummer = f"{i + 1:>{breite}}."
        beschriftung = _beschriftung(e, i == markiert, text, farbig)
        zeile = f"{kopf} {nummer} {beschriftung}"
        # Beim bearbeitbaren Eintrag bringt die Beschriftung ihre eigene
        # Färbung mit; sie darf nicht noch einmal überzogen werden.
        if i == markiert and not e.editierbar:
            zeile = _mal(zeile, "markiert", farbig)
        zeilen.append(zeile)
        if e.zusatz:
            zeilen.append(_mal(f"{einzug}{e.zusatz}", "gedimmt", farbig))

    rest = len(eintraege) - unten
    if rest > 0:
        zeilen.append(_mal(f"{einzug}↓ {rest} weitere", "gedimmt", farbig))

    zeilen.append("")
    zeilen.append(_mal(FUSSZEILE, "gedimmt", farbig))
    return zeilen


# --------------------------------------------------------------------------
# Schicht 3: Menüschleife
# --------------------------------------------------------------------------


def _schreibe(zeilen: list[str], strom) -> None:
    for zeile in zeilen:
        strom.write(f"\r\x1b[2K{zeile}\n")
    strom.flush()


def _zurueck(n: int, strom) -> None:
    if n:
        strom.write(f"\x1b[{n}A")
    strom.flush()


def _raeume_auf(n: int, strom) -> None:
    _zurueck(n, strom)
    for _ in range(n):
        strom.write("\r\x1b[2K\n")
    _zurueck(n, strom)
    strom.flush()


def waehle(
    frage: str,
    eintraege: list[Eintrag],
    strom=None,
    taste_lesen=None,
    vorbelegung: str = "",
) -> Eintrag | None:
    """Zeigt das Menü und liefert den gewählten Eintrag oder ``None``.

    ``None`` steht für Abbruch durch Esc oder Strg-C. Wird ein bearbeitbarer
    Eintrag bestätigt, tragen ``wert`` und ``beschriftung`` den getippten Text.
    ``vorbelegung`` füllt das Textfeld vor.
    """
    if not eintraege:
        return None

    strom = strom or sys.stdout
    if taste_lesen is None:
        # Nur der voreingestellte Leser braucht einen Rohmodus. Wird ein
        # eigener übergeben, liest der woher auch immer.
        if not rohmodus_moeglich():
            raise MenueNichtVerfuegbar("Kein Rohmodus für die Tastenabfrage.")
        taste_lesen = lies_taste
        modus = rohmodus()
    else:
        modus = contextlib.nullcontext()

    zustand = {"gezeichnet": 0, "versteckt": False}

    with modus:
        try:
            return _schleife(
                frage, eintraege, strom, taste_lesen, zustand, vorbelegung
            )
        finally:
            _raeume_auf(zustand["gezeichnet"], strom)
            if zustand["versteckt"]:
                strom.write("\x1b[?25h")  # Cursor an
            strom.flush()


def _schleife(
    frage, eintraege, strom, taste_lesen, zustand, vorbelegung=""
) -> Eintrag | None:
    """Die eigentliche Menüschleife. Rohmodus und Aufräumen liegen aussen."""
    markiert = 0
    oben = 0
    sichtbar = sichtbare_zeilen()
    text = vorbelegung

    if farbe_an(strom):
        strom.write("\x1b[?25l")  # Cursor aus
        zustand["versteckt"] = True

    while True:
        oben = fensterlage(markiert, len(eintraege), sichtbar, oben)
        zeilen = zeichne(frage, eintraege, markiert, oben, sichtbar, text=text)
        if zustand["gezeichnet"]:
            _zurueck(zustand["gezeichnet"], strom)
        _schreibe(zeilen, strom)
        # Bleibt die neue Ausgabe kürzer, die überzähligen Zeilen löschen.
        for _ in range(max(0, zustand["gezeichnet"] - len(zeilen))):
            strom.write("\r\x1b[2K\n")
        zustand["gezeichnet"] = max(zustand["gezeichnet"], len(zeilen))

        try:
            taste = taste_lesen()
        except OSError as fehler:
            # termios.error ist eine OSError-Unterart. Scheitert die
            # Umschaltung erst hier, soll der Aufrufer zurückfallen können
            # statt einen Absturz zu sehen.
            raise MenueNichtVerfuegbar(str(fehler)) from None

        # Auf einem bearbeitbaren Eintrag wird getippt statt gesprungen —
        # sonst liesse sich kein Pfad mit Ziffern eingeben.
        bearbeitet = eintraege[markiert].editierbar

        if taste == HOCH:
            markiert = (markiert - 1) % len(eintraege)
        elif taste == RUNTER:
            markiert = (markiert + 1) % len(eintraege)
        elif taste == POS1:
            markiert = 0
        elif taste == ENDE:
            markiert = len(eintraege) - 1
        elif taste in (ESC, ABBRUCH):
            return None
        elif taste == ENTER:
            if not bearbeitet:
                return eintraege[markiert]
            if text.strip():
                return replace(
                    eintraege[markiert], beschriftung=text, wert=text
                )
            # Leeres Textfeld: Enter tut nichts, statt einen leeren Pfad zu wählen.
        elif bearbeitet and taste == RUECKTASTE:
            text = text[:-1]
        elif bearbeitet and len(taste) == 1 and taste.isprintable():
            text += taste
        elif not bearbeitet and taste.isdigit():
            nr = int(taste)
            if 1 <= nr <= len(eintraege):
                return eintraege[nr - 1]


# --------------------------------------------------------------------------
# Titel einer Fahrplandatei
# --------------------------------------------------------------------------

#: Höchstzahl Zeilen, die für den Titel durchsucht werden.
TITEL_ZEILEN = 50

_TITEL = re.compile(r'^titel:\s*(.+?)\s*$')


def titel_von(pfad) -> str:
    """Liest den Wert von ``titel:`` aus den ersten Zeilen einer Datei.

    Bewusst ohne YAML-Parser: eine Datei mit einem Tippfehler soll auswählbar
    bleiben, damit der Fehler danach an der richtigen Stelle gemeldet wird.
    Jeder Fehler ergibt eine leere Zusatzinfo.
    """
    try:
        with open(pfad, encoding="utf-8") as datei:
            for nr, zeile in enumerate(datei):
                if nr >= TITEL_ZEILEN:
                    break
                treffer = _TITEL.match(zeile)
                if treffer:
                    return treffer.group(1).strip("\"'")
    except (OSError, UnicodeDecodeError):
        return ""
    return ""
