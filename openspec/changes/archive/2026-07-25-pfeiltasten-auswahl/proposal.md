## Why

Die Abfrage aus der Änderung `interaktive-dateiwahl` verlangt, dass man eine Nummer tippt und mit Enter bestätigt. Das ist zweckmäßig, aber man muss die Liste lesen, die richtige Zahl finden und sie eingeben — drei Schritte für eine Auswahl aus drei Einträgen.

Ein Menü, das sich mit den Pfeiltasten bedienen lässt, macht daraus einen: hoch oder runter, Enter. Als Vorbild dient die Frageeingabe von Claude Code, die im Terminal seit Jahren erprobt ist: Caret am gewählten Eintrag, gedimmte Zweitzeile mit Zusatzinfo, ein Eintrag für freie Eingabe, eine Fußzeile mit den Tastenhinweisen.

Zusätzlich zeigt die gedimmte Zweitzeile künftig den `titel:` aus der jeweiligen Datei. Damit sieht man, welche Strecke sich hinter `test.yaml` verbirgt, ohne die Datei zu öffnen.

## What Changes

- **Pfeiltasten-Menü als neue Vorgabe** der interaktiven Dateiauswahl: `↑`/`↓` bewegen die Markierung, `Enter` wählt, `Esc` und `Strg-C` brechen ab.
- **Darstellung im Stil der Claude-Code-Frageeingabe**: Fragezeile, nummerierte Einträge, Caret `❯` vor dem markierten Eintrag, gedimmte Zweitzeile, Fußzeile mit Tastenhinweisen.
- **Zweitzeile zeigt den Titel** aus der jeweiligen YAML-Datei. Fehlt er oder ist die Datei unlesbar, bleibt die Zeile leer — das Menü funktioniert weiter.
- **Zifferntasten wählen direkt**: `2` springt auf den zweiten Eintrag, wie in der Vorlage.
- **Eintrag „Eigenen Pfad eingeben…"** am Listenende führt in eine Zeileneingabe für Pfade außerhalb von `plaene/`.
- **Mitscrollendes Fenster**: Es werden höchstens so viele Einträge gezeigt, wie sicher ins Terminal passen; darüber und darunter weist ein gedimmter Hinweis auf weitere Einträge hin.
- **Farbe nur, wenn sinnvoll**: ANSI-Sequenzen werden unterdrückt, wenn `NO_COLOR` gesetzt ist oder das Terminal sie nicht trägt.
- **Rückfall auf die bestehende Abfrage**, wenn kein Rohmodus möglich ist — etwa unter einem `TERM=dumb`, in einer eingeschränkten Konsole oder wenn `termios` fehlt. Die Zahleneingabe aus `interaktive-dateiwahl` bleibt dafür vollständig erhalten.

Kein BREAKING Change: Aufrufe mit Pfadargument und der nicht-interaktive Betrieb bleiben unberührt.

## Capabilities

### New Capabilities

- `auswahlmenue`: Das Pfeiltasten-Menü als solches — Darstellung, Tastenbelegung, Scrollfenster, Farbbehandlung, Rohmodus des Terminals und der Rückfall auf die Zeileneingabe.

### Modified Capabilities

- `interaktive-dateiwahl`: Die Abfrage nutzt künftig das Menü als Vorgabe und die bisherige Zahleneingabe nur noch als Rückfall. Betroffen sind die Anforderungen zur Auswahlliste und zur Auswertung der Eingabe; die Anforderungen zu Kandidatensuche, nicht-interaktivem Betrieb und Abbruch bleiben inhaltlich bestehen.

## Impact

- **Geänderte Dateien**: `bfp/cli.py` (Anbindung), `tests/test_dateiwahl.py`, `README.md`.
- **Neue Dateien**: `bfp/menue.py` (Menü und Terminalsteuerung), `tests/test_menue.py`.
- **Keine neuen Abhängigkeiten**: Rohmodus über `termios`/`tty` aus der Standardbibliothek, unter Windows über `msvcrt`. Bewusst kein `curses`, kein `prompt_toolkit`, kein `questionary`.
- **Plattform**: Entwickelt und geprüft unter Linux und macOS. Unter Windows greift der `msvcrt`-Pfad; lässt er sich nicht laden, greift der Rückfall.
- **Unberührt** bleiben `bfp/layout.py`, `bfp/daten.py`, `bfp/render.py` und `bfp/vergleich.py`.
