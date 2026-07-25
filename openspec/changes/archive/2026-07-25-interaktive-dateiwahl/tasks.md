## 1. Kandidatensuche

- [x] 1.1 In `bfp/cli.py` eine Funktion ergänzen, die rekursiv unter `plaene/` nach `*.yaml` sucht und die Treffer sortiert zurückgibt
- [x] 1.2 Konstante für das durchsuchte Verzeichnis (`plaene`) und für die Versuchsobergrenze der Abfrage anlegen
- [x] 1.3 Test: mehrere Dateien inkl. Unterverzeichnis werden gefunden, sortiert, fortlaufend ab 1 nummeriert
- [x] 1.4 Test: Dateien außerhalb von `plaene/` (etwa `tests/fixtures/`) erscheinen nicht
- [x] 1.5 Test: fehlendes oder leeres `plaene/` liefert eine leere Liste, ohne Fehler

## 2. Abfrage

- [x] 2.1 Funktion ergänzen, die die Liste ausgibt und den gewählten Pfad zurückliefert; ohne Treffer nur die Pfadfrage stellen
- [x] 2.2 Eingabe auswerten: reine Ziffernfolge im Listenbereich wählt den Eintrag, sonst wird als Pfad gelesen, leer übernimmt die Vorgabe
- [x] 2.3 Vorgabe ist der erste Listeneintrag; ohne Liste gibt es keine Vorgabe, und leere Eingabe bricht ab
- [x] 2.4 Nummer außerhalb des Bereichs als Fehleingabe zur Liste melden, nicht als Pfad auswerten, und erneut fragen
- [x] 2.5 Nicht vorhandenen Pfad melden und erneut fragen
- [x] 2.6 Nach der Versuchsobergrenze abbrechen und einen Rückgabewert ungleich 0 liefern
- [x] 2.7 `KeyboardInterrupt` und `EOFError` abfangen, kurze Abbruchmeldung ausgeben, kein Traceback

## 3. Einbindung in den Ablauf

- [x] 3.1 `eingabe` auf `nargs="?"` umstellen und die Abfrage in `_bauen` aufrufen, wenn kein Pfad übergeben wurde (Korrektur zu D5, siehe `design.md`)
- [x] 3.2 Ohne Terminal weiterhin Hilfe ausgeben und mit Rückgabewert ungleich 0 enden, ohne auf Eingabe zu warten
- [x] 3.3 Sicherstellen, dass die Abfrage auch dann greift, wenn nur Optionen ohne Eingabepfad übergeben wurden (etwa `-o ziel.pdf`)
- [x] 3.4 Sicherstellen, dass ein Aufruf mit Eingabepfad keine Abfrage auslöst

## 4. Tests

- [x] 4.1 Test: Aufruf ohne Argument mit gesetztem TTY und Eingabe `2` verarbeitet den zweiten Listeneintrag
- [x] 4.2 Test: leere Eingabe übernimmt die Vorgabe
- [x] 4.3 Test: freie Pfadeingabe außerhalb der Liste wird verarbeitet
- [x] 4.4 Test: ungültige Nummer und nicht vorhandener Pfad führen zu erneuter Frage, danach Erfolg
- [x] 4.5 Test: ohne TTY wird nicht gefragt, nicht blockiert, Rückgabewert ungleich 0
- [x] 4.6 Test: `KeyboardInterrupt` und `EOFError` ergeben Rückgabewert ungleich 0 ohne Traceback und ohne Ausgabedatei
- [x] 4.7 Test: Versuchsobergrenze bricht die Schleife ab
- [x] 4.8 Test: Aufruf mit Argument löst keine Abfrage aus (Abfragefunktion wird nicht betreten)
- [x] 4.9 Test: `-o` bleibt nach einer Abfrage wirksam, sonst wird der Ausgabepfad aus der Auswahl abgeleitet
- [x] 4.10 Bestehende Tests in `tests/test_cli.py` prüfen — keiner darf durch die Änderung hängen bleiben

## 5. Dokumentation

- [x] 5.1 `README.md`, Abschnitt „Aufruf": den argumentlosen Start mit Beispielausgabe der Abfrage ergänzen
- [x] 5.2 In der README festhalten, dass ohne Terminal nicht gefragt wird und `plaene/` das durchsuchte Verzeichnis ist
