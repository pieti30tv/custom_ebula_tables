## 1. Tastenabfrage

- [x] 1.1 Modul `bfp/menue.py` anlegen mit benannten Tasten (`hoch`, `runter`, `enter`, `esc`, `abbruch`, `pos1`, `ende`) als Konstanten
- [x] 1.2 Kontextmanager `rohmodus()` für POSIX: `tty.setraw` mit `TCSADRAIN` um die ganze Schleife, alte Einstellungen mit `termios.tcgetattr` sichern und im `finally` zurücksetzen; `lies_taste()` liest mit `os.read` (Korrektur zu D1, siehe `design.md`)
- [x] 1.3 Escape-Sequenzen auswerten: `\x1b[A`/`\x1b[B` und `\x1bOA`/`\x1bOB` als hoch/runter, `\x1b[H`/`\x1b[F` als pos1/ende; unbekannte Sequenzen verwerfen
- [x] 1.4 Einzelnes `\x1b` ohne Folgezeichen als Esc werten — mit kurzer Wartezeit prüfen, ob noch etwas nachkommt
- [x] 1.5 Windows-Pfad über `msvcrt.getwch()` ergänzen; Importfehler führt zum Rückfall, nicht zum Absturz
- [x] 1.6 Funktion, die meldet, ob ein Rohmodus überhaupt möglich ist (Modul vorhanden, `fileno()` verfügbar, `TERM` nicht `dumb`)
- [x] 1.7 Tests für die Sequenzauswertung mit vorgegebenen Zeichenfolgen, ohne echtes Terminal

## 2. Darstellung

- [x] 2.1 Datenklasse für einen Menüeintrag: Beschriftung, Zusatzinfo, zugehöriger Wert
- [x] 2.2 `zeichne()` als reine Funktion: nimmt Einträge, Markierung und Fensterlage, liefert die Zeilen als Liste zurück, ohne zu drucken
- [x] 2.3 Fragezeile, Leerzeile, nummerierte Einträge, Caret `❯` beim markierten Eintrag, bündige Beschriftungen
- [x] 2.4 Gedimmte Zweitzeile je Eintrag mit Zusatzinfo; Einträge ohne Zusatzinfo erhalten keine Zweitzeile
- [x] 2.5 Gedimmte Fußzeile mit den Tastenhinweisen für Auswählen, Navigieren und Abbrechen
- [x] 2.6 Farbpalette für Frage, Markierung, gedimmten Text; Unterdrückung bei `NO_COLOR`, `TERM=dumb` oder fehlendem Terminal
- [x] 2.7 Tests: Zeilenaufbau, Caret nur beim markierten Eintrag, bündige Spalten, keine ANSI-Sequenzen bei unterdrückter Farbe

## 3. Scrollfenster

- [x] 3.1 Sichtbare Zeilenzahl aus `shutil.get_terminal_size()` berechnen: höchstens zehn, mindestens drei, abzüglich des Platzes für Rahmenzeilen
- [x] 3.2 Fensterlage so nachführen, dass die Markierung stets sichtbar bleibt
- [x] 3.3 Hinweiszeilen `↑ N weitere` und `↓ N weitere` nur einblenden, wenn dort tatsächlich Einträge liegen
- [x] 3.4 Tests: kurze Liste ohne Hinweise, Mitwandern über beide Ränder, Hinweiszahlen stimmen, sehr kleines Terminal zeigt drei Einträge

## 4. Menüschleife

- [x] 4.1 `waehle()` schreiben: zeichnen, Taste lesen, Markierung anpassen, neu zeichnen
- [x] 4.2 Neuzeichnen über `\x1b[{n}A` und `\x1b[2K` je Zeile; jede Zeile mit `\r` beginnen
- [x] 4.3 Umlauf der Markierung an beiden Listenenden
- [x] 4.4 Zifferntasten wählen unmittelbar aus; Ziffern außerhalb des Bereichs bleiben wirkungslos
- [x] 4.5 `Enter` wählt, `Esc` und `Strg-C` brechen ohne Auswahl ab
- [x] 4.6 Cursor beim Betreten ausblenden, beim Verlassen in jedem Fall wieder einblenden
- [x] 4.7 Menüzeilen beim Verlassen entfernen, vorher vorhandene Ausgabe unangetastet lassen
- [x] 4.8 Terminalzustand in einem `finally` wiederherstellen, das auch Ausnahmen und `KeyboardInterrupt` einschließt
- [x] 4.9 Tests mit vorgegebener Tastenfolge: Navigation, Umlauf, Auswahl per Enter, Auswahl per Ziffer, Abbruch per Esc und Strg-C
- [x] 4.10 Test: bei einer Ausnahme in der Schleife wird der Terminalzustand dennoch wiederhergestellt

## 5. Titel als Zusatzinfo

- [x] 5.1 Funktion, die den Wert von `titel:` aus den ersten 50 Zeilen einer Datei liest, ohne YAML zu laden
- [x] 5.2 Nur Schlüssel am Zeilenanfang berücksichtigen, damit auskommentierte Zeilen nicht greifen
- [x] 5.3 Jeden Fehler abfangen und als leere Zusatzinfo behandeln
- [x] 5.4 Tests: Titel wird gelesen, fehlender Titel ergibt leere Zusatzinfo, defekte Datei bleibt auswählbar, auskommentierte Zeile greift nicht

## 6. Anbindung an die Dateiwahl

- [x] 6.1 `frage_nach_datei()` in `bfp/cli.py` auf das Menü umstellen; Einträge aus `fahrplandateien()` plus Titel als Zusatzinfo
- [x] 6.2 Letzten Eintrag „Eigenen Pfad eingeben…" ergänzen, der in die Zeileneingabe führt
- [x] 6.3 Bei nicht verfügbarem Rohmodus auf die bestehende Zahleneingabe zurückfallen
- [x] 6.4 Bestehende Zahleneingabe als eigene Funktion erhalten, damit sie weiter für sich testbar bleibt
- [x] 6.5 Esc im Menü führt zu Abbruch mit Rückgabewert ungleich 0, ohne Ausgabedatei
- [x] 6.6 Bestehende 26 Tests in `tests/test_dateiwahl.py` prüfen und dort anpassen, wo sie die Zahleneingabe als Vorgabe voraussetzen
- [x] 6.7 Tests: Auswahl über das Menü erzeugt das PDF; Eintrag für eigenen Pfad führt in die Pfadfrage; Rückfall funktioniert

## 7. Dokumentation

- [x] 7.1 `README.md`, Abschnitt „Aufruf": Beispielausgabe durch das Menü ersetzen, Tastenbelegung nennen
- [x] 7.2 In der `README.md` den Rückfall auf die Zahleneingabe und die Wirkung von `NO_COLOR` festhalten
- [x] 7.3 Vermerken, dass der Windows-Pfad vorhanden, aber nicht selbst geprüft ist

## 8. Prüfung am echten Terminal

- [x] 8.1 Test-Fixture mit `pty.openpty()`, die `sys.stdin` an ein Pseudo-Terminal hängt
- [x] 8.2 Tests für den echten Rohmodus-Pfad: Pfeiltasten, Enter, Strg-C, Ziffer, einzelnes Esc
- [x] 8.3 Test, dass mehrere schnell aufeinanderfolgende Tasten nicht verloren gehen
- [x] 8.4 Tests, dass die Terminaleinstellungen nach dem Block und nach einer Ausnahme wiederhergestellt sind
- [x] 8.5 Gesamtlauf mit und ohne pytest-Capture (`-s`) prüfen — beides muss ohne Hänger durchlaufen

## 9. Eigenen Pfad unmittelbar eintippen

- [x] 9.1 `Eintrag` um das Merkmal `editierbar` erweitern
- [x] 9.2 `zeichne()`: Textcursor vor gedimmtem Platzhalter bei leerem Feld, hinter dem Text sobald getippt wurde, kein Cursor ohne Markierung
- [x] 9.3 Schleife: druckbare Zeichen anhängen, Rücktaste löscht, `Enter` bestätigt, leeres Feld bleibt wirkungslos
- [x] 9.4 Ziffern auf einem bearbeitbaren Eintrag tippen statt springen
- [x] 9.5 Navigation und Abbruch wirken auch im Textfeld; getippter Text überlebt das Navigieren
- [x] 9.6 `waehle()` um `vorbelegung` erweitern
- [x] 9.7 `_frage_per_menue()`: getippten Pfad prüfen, bei Fehlschlag mit Vorbelegung erneut anbieten, Obergrenze beachten
- [x] 9.8 Tests für Darstellung, Tippen, Ziffern, Rücktaste, leeres Feld, Abbruch, Vorbelegung
- [x] 9.9 Probe am Pseudo-Terminal: tippen und bestätigen, Strg-C beim Tippen, nicht vorhandener Pfad
- [x] 9.10 `README.md` auf die neue Bedienung anpassen
