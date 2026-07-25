## Why

Wer `bfp` ohne Dateiargument startet, bekommt derzeit die argparse-Hilfe und den Rückgabewert 2 — also eine Fehlermeldung, obwohl der Aufruf eine völlig normale Absicht ausdrückt: „bau mir einen Fahrplan". Der Pfad muss beim nächsten Versuch vollständig getippt werden, samt Verzeichnis und Endung.

Beim Arbeiten an der Frankenbahn wird derselbe Befehl dutzende Male aufgerufen, immer auf eine von wenigen Dateien unter `plaene/`. Eine Abfrage beim Start spart das Tippen und macht den Generator ohne Blick in die README bedienbar.

## What Changes

- **Abfrage statt Fehler**: Wird `bfp` ohne Eingabepfad aufgerufen und läuft dabei in einem Terminal, sucht der Generator rekursiv in `plaene/` nach `.yaml`-Dateien, zeigt sie nummeriert an und fragt nach Nummer oder Pfad.
- **Vorbelegung**: Gibt es genau einen Fund, ist der als Vorgabe vorbelegt — Enter genügt. Bei mehreren Funden ist der erste vorbelegt.
- **Freie Eingabe**: Statt einer Nummer darf jederzeit ein beliebiger Pfad eingetippt werden, auch außerhalb von `plaene/`.
- **Wiederholung bei Fehleingabe**: Eine ungültige Nummer oder ein nicht existierender Pfad führt zu einer erneuten Frage, nicht zum Abbruch.
- **Sauberer Abbruch**: Leere Eingabe ohne Vorgabe sowie Strg-C und Strg-D beenden ohne Traceback.
- **Nicht-interaktiver Betrieb bleibt unverändert**: Läuft der Aufruf ohne Terminal (Pipe, Skript, CI) oder findet sich keine Datei, verhält sich der Generator wie bisher — Hilfe bzw. Fehlermeldung und Rückgabewert ungleich 0. Es wird nie blockierend gewartet, wo niemand antworten kann.
- **Der Ausgabepfad wird nicht abgefragt**: Er wird wie bisher aus dem Eingabepfad abgeleitet; `-o` funktioniert unverändert.

Kein BREAKING Change: jeder bisherige Aufruf mit Argument verhält sich identisch.

## Capabilities

### New Capabilities

- `interaktive-dateiwahl`: Die Abfrage des Eingabepfads beim Start — wann sie greift, wie die Kandidaten gefunden und angeboten werden, wie Eingaben ausgewertet werden und wie sich der Generator ohne Terminal verhält.

### Modified Capabilities

- `fahrplan-rendering`: Die Anforderung „Kommandozeilenaufruf" beschreibt bisher nur den Aufruf mit Pfadargument. Sie wird um das Verhalten ohne Argument erweitert und trennt dabei den interaktiven vom nicht-interaktiven Fall.

## Impact

- **Geänderte Dateien**: `bfp/cli.py` (Abfrage und Kandidatensuche), `README.md` (Aufrufabschnitt), `tests/test_cli.py`.
- **Keine neuen Abhängigkeiten**: Die Abfrage nutzt `input()` und `sys.stdin.isatty()` aus der Standardbibliothek.
- **Unberührt bleiben** `bfp/layout.py`, `bfp/daten.py`, `bfp/render.py` und `bfp/vergleich.py` — die Änderung betrifft ausschließlich die Kommandozeile.
- **Der Unterbefehl `vergleichen`** bleibt unverändert; er verlangt weiterhin beide PDF-Pfade als Argument.
