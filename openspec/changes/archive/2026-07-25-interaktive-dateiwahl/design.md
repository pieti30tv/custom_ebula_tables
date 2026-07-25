## Context

`bfp/cli.py` baut die Argumente heute so auf: ein Unterbefehl `bauen` mit dem Pflichtargument `eingabe`, ein Unterbefehl `vergleichen`, und davor eine kleine Vorverarbeitung, die einen fehlenden Unterbefehl zu `bauen` ergänzt, damit `bfp plan.yaml` funktioniert.

```python
if argv and argv[0] not in {"bauen", "vergleichen", "-h", "--help"}:
    argv = ["bauen", *argv]

args = p.parse_args(argv)
if not getattr(args, "fn", None):
    p.print_help()
    return 2
```

Ohne jedes Argument ist `argv` leer, die Vorverarbeitung greift nicht, argparse liefert einen Namensraum ohne `fn`, und die Funktion druckt die Hilfe. Genau dieser Zweig wird ersetzt.

Im Arbeitsverzeichnis liegen derzeit vier YAML-Dateien: `plaene/frankenbahn.yaml`, `plaene/vorlage.yaml`, `plaene/Beispiele/test.yaml` und `tests/fixtures/fsn_s1.yaml`. Die ersten drei sind Fahrpläne, die vierte ist eine Testfixture. Die Suche muss also rekursiv sein, aber auf `plaene/` begrenzt bleiben.

## Goals / Non-Goals

**Goals:**

- Ein Aufruf ohne Argument führt im Terminal zu einer Abfrage statt zu einer Fehlermeldung.
- Die Abfrage ist mit einem Tastendruck bedienbar, wenn die gewünschte Datei in der Liste steht.
- Ein Aufruf ohne Terminal wartet nie auf Eingabe.
- Abbruch per Strg-C oder Strg-D erzeugt keinen Traceback.
- Bestehende Aufrufe mit Argument verhalten sich unverändert.

**Non-Goals:**

- Keine Abfrage des Ausgabepfads, keine Abfrage von `--font`. Nur der Eingabepfad wird erfragt.
- Keine Tab-Vervollständigung. `readline` verhält sich je nach Plattform und Terminal unterschiedlich und ist für drei bis fünf Dateien den Aufwand nicht wert.
- Keine Vollbild-Oberfläche, kein Pfeiltastenmenü, keine externe Bibliothek.
- Der Unterbefehl `vergleichen` bekommt keine Abfrage.

## Decisions

### D1 — Abfrage nur bei interaktivem Terminal, geprüft über `sys.stdin.isatty()`

**Gewählt:** Die Abfrage greift nur, wenn `sys.stdin.isatty()` wahr ist.

Rationale: Ein blockierendes `input()` in einem Skript oder in CI hängt, bis der Prozess abgeschossen wird — das ist deutlich schlimmer als die bisherige Fehlermeldung. `isatty()` ist die Standardprüfung dafür, braucht keine Abhängigkeit und lässt sich im Test durch Monkeypatching setzen.

Alternativen: Eine Umgebungsvariable wie `BFP_INTERAKTIV` wäre explizit, aber niemand setzt sie; eine Option `--interaktiv` widerspricht dem Zweck, weil man dann wieder etwas tippen muss.

### D2 — Kandidatensuche rekursiv unter `plaene/`, sortiert, Testfixtures ausgeschlossen

**Gewählt:** `sorted(Path("plaene").rglob("*.yaml"))`, relativ zum aktuellen Arbeitsverzeichnis.

Rationale: `plaene/` ist laut README das Verzeichnis, in dem gearbeitet wird; der Nutzer hat dort bereits einen Unterordner `Beispiele/` angelegt, also muss die Suche rekursiv sein. `tests/fixtures/fsn_s1.yaml` ist eine automatisch erzeugte Fixture und gehört nicht in die Auswahl — sie liegt außerhalb von `plaene/` und fällt damit von selbst heraus. Sortierung macht die Nummerierung zwischen zwei Aufrufen stabil, was wichtig ist, wenn man sich „die 2" merkt.

Liegt `plaene/` nicht vor oder ist leer, wird keine Liste gezeigt, sondern nur nach einem Pfad gefragt.

Alternative *im ganzen Baum suchen*: würde Fixtures und die OpenSpec-Dateien einsammeln und die Liste unbrauchbar machen.

### D3 — Eingabe wird zuerst als Nummer, sonst als Pfad gelesen

**Gewählt:** Eine Eingabe, die vollständig aus Ziffern besteht und im Bereich der Liste liegt, wählt den entsprechenden Eintrag. Jede andere nichtleere Eingabe wird als Pfad behandelt. Leere Eingabe übernimmt die Vorgabe.

Rationale: Das deckt beide Fälle mit einer einzigen Eingabezeile ab, ohne Moduswechsel. Die Reihenfolge ist eindeutig, weil ein Dateiname, der nur aus Ziffern besteht, praktisch nicht vorkommt — und falls doch, hilft `./42` oder die Endung `42.yaml`.

Randfall: Eine Ziffer außerhalb des Listenbereichs (etwa `9` bei drei Einträgen) wird **nicht** als Pfad interpretiert, sondern als Fehleingabe gemeldet. Das ist die freundlichere Auslegung — wer `9` tippt, meint die Liste und hat sich vertan.

### D4 — Wiederholen statt Abbrechen, mit begrenzter Zahl an Versuchen

**Gewählt:** Bei ungültiger Eingabe wird die Frage erneut gestellt. Nach einer festen Obergrenze bricht die Schleife mit Rückgabewert ungleich 0 ab.

Rationale: Wiederholen ist das erwartete Verhalten einer Abfrage. Die Obergrenze verhindert, dass ein Test oder ein fehlgeleiteter Eingabestrom eine Endlosschleife erzeugt — `isatty()` kann in Randfällen wahr melden, obwohl keine sinnvolle Eingabe mehr kommt.

### D5 — Die Abfrage liefert nur den Pfad zurück und sitzt hinter argparse

**Ursprünglich gewählt:** Eine eigene Funktion ermittelt den Pfad; ist `argv` leer und ein Terminal vorhanden, wird das Ergebnis als `argv = ["bauen", pfad]` in den bestehenden Ablauf eingespeist — also **vor** argparse.

**Beim Umsetzen korrigiert:** Das Positionsargument `eingabe` bekommt `nargs="?"`, und die Abfrage sitzt **in** `_bauen`, wenn `args.eingabe is None` ist.

Rationale für die Korrektur: Die Vorabvariante deckt den Fall `bfp -o ziel.pdf` nicht ab. Dort ist `argv` nicht leer, die Vorverarbeitung ergänzt `bauen`, und argparse bricht mit „the following arguments are required: eingabe" ab, bevor die Abfrage je erreicht wird. Um das vor argparse zu lösen, müsste der Code selbst entscheiden, welche Elemente von `argv` Optionen mit Wert sind und welche Positionsargumente — die Optionsnamen stünden damit ein zweites Mal im Code und liefen beim nächsten neuen Flag auseinander.

Mit `nargs="?"` bleibt argparse die einzige Stelle, die die Optionen kennt, und der Fall „keine Eingabe angegeben" ist ein schlichtes `None`. Der Rest der Begründung trägt weiterhin: `_bauen`, Fehlerbehandlung und Rückgabewerte bleiben unverändert, und die Abfragefunktion ist für sich testbar, ohne argparse zu bemühen.

Alternative *Vorabprüfung mit eigener Optionsliste*: verworfen wegen der doppelten Wahrheit über die Optionsnamen.

### D6 — Existenzprüfung schon in der Abfrage

**Gewählt:** Ein eingetippter Pfad wird sofort auf Existenz geprüft; erst ein vorhandener Pfad beendet die Abfrage.

Rationale: Ein Tippfehler soll in der Abfrage auffallen, wo er mit einem erneuten Versuch behoben ist, nicht erst danach als Fehlermeldung mit Programmende. Inhaltliche Fehler in der Datei bleiben Sache von `daten.lies` und melden sich wie gewohnt.

## Risks / Trade-offs

- **`isatty()` meldet in manchen Umgebungen wahr, obwohl keine Eingabe kommt** (bestimmte CI-Runner, Editor-Terminals) → Die Versuchsobergrenze aus D4 begrenzt den Schaden auf wenige Zeilen Ausgabe statt eines hängenden Prozesses.
- **Die Nummerierung verschiebt sich, wenn Dateien hinzukommen** → Sortierung hält die Reihenfolge wenigstens deterministisch; wer sich vertippt, sieht den gewählten Pfad in der Erfolgsmeldung und merkt es sofort.
- **Relative Suche hängt am Arbeitsverzeichnis**: Wer aus einem Unterordner startet, findet `plaene/` nicht → Dann entfällt die Liste und es wird nur nach einem Pfad gefragt; die freie Eingabe funktioniert weiterhin.
- **Testbarkeit der Abfrage**: `input()` lässt sich in pytest über `monkeypatch.setattr("builtins.input", ...)` ersetzen, `isatty` ebenso. Das ist erprobt und braucht keine zusätzliche Abstraktion.

## Open Questions

Keine. Interaktionsstil (Liste mit freier Pfadeingabe) und Umgang mit dem Ausgabepfad (nicht abfragen) sind mit dem Nutzer geklärt.
