## Why

Für die Train-Sim-World-Strecke **Frankenbahn (Stuttgart – Heilbronn)** existiert kein von der Community erstellter Buchfahrplan, weil die Strecke erst seit ca. einem halben Jahr verfügbar ist. Die vorhandenen Community-Pläne (DRA Dresden–Riesa, FSN S1/S8 Frankfurt–Wiesbaden, SEM Wr. Neustadt–Mürzzuschlag) sind handgepflegte Google-Sheets-Tabellen, die als PDF gedruckt wurden. Dieses Vorgehen ist bei 100+ km Strecke fehleranfällig und mühsam: die Geschwindigkeits-„Leiter" muss zellgenau von Hand gesetzt werden, Seitenumbrüche verrutschen, und jede Korrektur bedeutet Nacharbeit an der Formatierung.

Ziel ist eine wiederverwendbare Vorlage, in die nur noch **Daten** (km, Betriebsstellen, Signale, Geschwindigkeiten, Höhen, Neigungen) eingetragen werden und die daraus ein PDF erzeugt, das von den Referenzplänen **optisch nicht unterscheidbar** ist.

## What Changes

- **Neues Projekt-Artefakt**: ein Python-Generator `bfp.py`, der aus einer YAML-Datendatei ein Buchfahrplan-PDF rendert.
- **Datenformat**: eine dokumentierte, handpflegbare YAML-Struktur (Kopfdaten + Zeilenliste). Eine Zeile = eine Tabellenzeile im PDF. Alle Darstellungsvarianten der Referenzen sind über Felder erreichbar: fette Betriebsstellen vs. normale Streckenpunkte, Vmax mit Leiterbalken, invers (weiß auf schwarz) gesetzte Geschwindigkeiten, geklammerte Geschwindigkeiten `(50)`, Höhenangabe, Neigungszeichen `⟨`/`⟨⟨`, Symbolspalte `▽ ← ⊢`, Sonderzeichen `¥`.
- **Pixelgenaues Layout**: die Spaltengeometrie, Linienstärken/-farben, Schriftgrößen und der Zeilenraster werden 1:1 aus den Referenz-PDFs übernommen (siehe `design.md`), nicht neu erfunden.
- **Geschwindigkeits-Leiter automatisch**: der graue Balken wird aus dem Vmax-Wert berechnet (linear, 10 km/h je Rasterschritt) statt manuell in eine Spalte getippt. Die Balkenkette läuft automatisch bis zur nächsten Geschwindigkeitsänderung durch.
- **Seitenumbruch automatisch**: A4-Mehrseitenausgabe mit wiederholtem Kopf, alternativ eine einzelne überlange Seite wie bei den FSN-Referenzen.
- **Verifikation**: ein Vergleichsmodus, der eine Referenzstrecke nachbaut und das Ergebnis pixelweise gegen das Original-PDF diffed — damit „kein Unterschied merkbar" nachprüfbar statt behauptet ist.
- **Startdatensatz**: eine ausgefüllte, aber unvollständige `frankenbahn.yaml` als Arbeitsvorlage plus eine leere `vorlage.yaml` mit kommentierten Beispielen aller Zeilentypen.

Kein BREAKING Change — das Repository enthält bisher nur die Referenz-PDFs.

## Capabilities

### New Capabilities

- `fahrplan-datenformat`: Struktur, Felder, Validierung und Fehlermeldungen der YAML-Eingabedatei; Regeln, wie Zeilen, Geschwindigkeitswechsel, Höhen und Neigungen beschrieben werden.
- `fahrplan-layout`: Die pixelgenaue Reproduktion des Referenz-Layouts — Seitengeometrie, Spaltenraster, Zeilenraster, Schriften, Linien, Farben, Kopfblock und die Darstellungsvarianten einzelner Zellen.
- `fahrplan-rendering`: Das Erzeugen des PDF aus validierten Daten — Geschwindigkeits-Leiter-Berechnung, Seitenumbruch, Kopfwiederholung, CLI-Aufruf und Ausgabeoptionen.
- `layout-verifikation`: Der Nachweis der optischen Gleichheit — Referenzdatensätze, Renderer-zu-PDF-Vergleich, Toleranzen und Reporting.

### Modified Capabilities

Keine — dies ist die erste Capability-Definition in diesem Repository.

## Impact

- **Neue Dateien**: `bfp.py` (bzw. Paket `bfp/`), `vorlage.yaml`, `frankenbahn.yaml`, `tests/`, `pyproject.toml`, `README.md`.
- **Abhängigkeiten**: Python 3.12 (im Container vorhanden), `PyMuPDF` zum Rendern und Vergleichen, `PyYAML` zum Lesen der Daten, `pytest` für Tests. Installation via `uv` in ein projektlokales venv.
- **Schriften**: das Layout braucht Arial (bzw. metrisch identisches Liberation Sans) sowie einen Font mit den Zeichen `▽ ⊢ ⟨` (Cambria Math in den Referenzen; Ersatz muss geprüft werden). Fonts werden ins PDF eingebettet, damit die Ausgabe unabhängig vom System gleich aussieht.
- **Bestehende Dateien**: die vier Referenz-PDFs bleiben unverändert und dienen als Testfixtures.
- **Kein Einfluss** auf andere Systeme; das Ergebnis ist eine lokal erzeugte PDF-Datei zum Ausdrucken bzw. Anzeigen neben dem Simulator.
