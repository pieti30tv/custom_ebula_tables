## Context

`bfp/cli.py` enthält seit der Änderung `interaktive-dateiwahl`:

- `fahrplandateien()` — sucht rekursiv unter `plaene/` nach `*.yaml`, sortiert
- `frage_nach_datei()` — gibt die Liste nummeriert aus und liest über `input()` eine Nummer, einen Pfad oder eine leere Eingabe für die Vorgabe
- `_ist_terminal()` — kapselt `sys.stdin.isatty()`
- `MAX_VERSUCHE`, `PLAN_VERZEICHNIS` — Konstanten

`_bauen()` ruft `frage_nach_datei()`, wenn `args.eingabe is None` ist und ein Terminal vorliegt. 26 Tests in `tests/test_dateiwahl.py` decken das ab; sie ersetzen `input()` per Monkeypatching.

Das Vorbild ist die Frageeingabe von Claude Code (Screenshot `claude_code_question_input.jpg` im Projektwurzelverzeichnis): eine Fragezeile, darunter nummerierte Einträge, der markierte mit einem Caret und hervorgehoben, unter jedem Eintrag eine gedimmte Beschreibungszeile, am Ende ein Eintrag für freie Eingabe, ganz unten eine gedimmte Fußzeile `Enter to select · Tab/Arrow keys to navigate · Esc to cancel`.

## Goals / Non-Goals

**Goals:**

- Auswahl mit `↑`/`↓` und `Enter`, ohne etwas zu tippen.
- Darstellung, die dem Vorbild erkennbar entspricht.
- Der Titel der jeweiligen Datei ist ohne Öffnen sichtbar.
- Funktioniert in gewöhnlichen Terminals unter Linux und macOS, ohne zusätzliche Abhängigkeit.
- Wo das nicht geht, bleibt die bisherige Zahleneingabe vollständig nutzbar.
- Das Menü ist ohne echtes Terminal testbar.

**Non-Goals:**

- Keine Mausunterstützung, kein Suchfeld, keine Mehrfachauswahl.
- Kein Vollbildmodus, kein alternativer Bildschirmpuffer. Das Menü zeichnet an Ort und Stelle und räumt hinter sich auf.
- Keine Auswahl für andere Zwecke — der Vergleichsmodus bekommt kein Menü.
- Keine Farbthemen. Eine feste, zurückhaltende Palette.

## Decisions

### D1 — Rohmodus über `termios`/`tty`, kein `curses` und keine externe Bibliothek

**Gewählt:** Unter POSIX schaltet `tty.setraw()` auf dem Dateideskriptor von `sys.stdin` in den Rohmodus, alte Einstellungen werden mit `termios.tcgetattr`/`tcsetattr` gesichert und in einem `finally` zurückgesetzt. Unter Windows liest `msvcrt.getwch()`.

Rationale: Beides ist Standardbibliothek. `curses` würde den Bildschirm übernehmen, das Terminal löschen und die vorherige Ausgabe verdecken — das Vorbild zeichnet aber in den laufenden Text hinein. Externe Bibliotheken wie `questionary` oder `prompt_toolkit` wären für ein Menü mit vier Einträgen unverhältnismäßig und würden die bisher schlanke Abhängigkeitsliste (`PyMuPDF`, `PyYAML`) aufblähen.

Das Zurücksetzen im `finally` ist nicht verhandelbar: bleibt das Terminal im Rohmodus, ist die Shell danach unbenutzbar.

**Beim Umsetzen präzisiert — zwei Fehler, die erst ein Test am echten Terminal gezeigt hat:**

1. **Der Rohmodus gilt für die ganze Menüschleife, nicht je Tastendruck.** Zunächst schaltete `lies_taste()` selbst um und wieder zurück. `tty.setraw()` verwendet voreingestellt `TCSAFLUSH`, und das **verwirft anstehende, noch nicht gelesene Eingaben**. Wer zwei Tasten schnell hintereinander drückt, verliert damit die zweite; zusätzlich flackert das Terminal bei jedem Anschlag durch den Moduswechsel. Der Rohmodus liegt deshalb als Kontextmanager `rohmodus()` um die ganze Schleife, und die Umschaltung nutzt `TCSADRAIN`.
2. **Gelesen wird mit `os.read()` auf dem Dateideskriptor, nicht mit `sys.stdin.read()`.** Der gepufferte Textstrom liest eine ganze Escape-Sequenz auf einmal ein; `select()` hielte den Dateideskriptor danach für leer, und `\x1b[A` würde als Esc gedeutet statt als Pfeiltaste — die Pfeiltasten wären damit unbenutzbar gewesen.

Beide Fehler waren mit eingespritztem Tastenleser unsichtbar. Sie kamen erst zum Vorschein, als ein Test über ein Pseudo-Terminal (`pty.openpty()`) den echten Pfad durchlief. Solche Tests sind deshalb Bestandteil der Prüfung, nicht Beiwerk.

### D2 — Menülogik und Terminal-Ein-/Ausgabe getrennt

**Gewählt:** Ein neues Modul `bfp/menue.py` mit drei Schichten:

1. `lies_taste()` — liest genau einen Tastendruck und liefert eine benannte Taste (`hoch`, `runter`, `enter`, `esc`, `abbruch`, `pos1`, `ende`) oder das Zeichen selbst.
2. `zeichne()` — baut aus Einträgen und Markierung die auszugebenden Zeilen und liefert sie als Liste zurück, ohne zu drucken.
3. `waehle()` — die Schleife, die beides verbindet.

Rationale: Nur Schicht 1 braucht ein echtes Terminal. Schicht 2 ist eine reine Funktion und damit ohne Klimmzüge prüfbar — der Test vergleicht die erzeugten Zeilen. Schicht 3 wird getestet, indem `lies_taste` durch eine Folge vorgegebener Tasten ersetzt wird. Das ist derselbe Ansatz, mit dem `input()` in den bestehenden Tests ersetzt wird.

### D3 — Neuzeichnen durch Cursorbewegung, nicht durch Bildschirmlöschen

**Gewählt:** Nach der ersten Ausgabe merkt sich das Menü die Zeilenzahl. Vor jedem Neuzeichnen fährt es mit `\x1b[{n}A` an den Anfang zurück und überschreibt jede Zeile, wobei `\x1b[2K` den Zeilenrest löscht. Am Ende werden die Menüzeilen weggeräumt und nur das Ergebnis stehen gelassen.

Rationale: So bleibt alles erhalten, was vorher im Terminal stand — genau wie im Vorbild. `\x1b[2K` je Zeile verhindert Reste, wenn eine neue Zeile kürzer ist als die alte.

Randfall: Ist der Cursor nicht in Spalte 1, verrutscht die Ausgabe. Deshalb beginnt jede gezeichnete Zeile mit `\r`.

### D4 — Scrollfenster mit höchstens zehn Einträgen

**Gewählt:** Sichtbar sind `min(10, Terminalhöhe − 6)` Einträge, mindestens jedoch drei. Die Markierung bleibt beim Navigieren im Fenster; erst am Rand scrollt das Fenster mit. Ober- und unterhalb erscheint bei Bedarf ein gedimmter Hinweis `↑ N weitere` beziehungsweise `↓ N weitere`.

Rationale: Sechs Zeilen sind für Frage, Leerzeile, Fußzeile und die beiden Hinweiszeilen reserviert. Die Obergrenze von zehn hält das Menü auch auf einem hohen Terminal überschaubar. Der Rückfall auf drei Einträge verhindert, dass bei einem sehr kleinen Terminal gar nichts mehr dargestellt wird.

Die Terminalhöhe kommt aus `shutil.get_terminal_size()`, das einen brauchbaren Vorgabewert liefert, wenn die Größe nicht zu ermitteln ist.

### D5 — Der Titel wird zeilenweise gelesen, nicht per YAML-Parser

**Gewählt:** Für die Zweitzeile liest eine Funktion die ersten Zeilen der Datei und greift den Wert von `titel:` per einfachem Zeilenabgleich ab. Fehler jeder Art führen zu einer leeren Zweitzeile.

Rationale: `daten.lies()` würde die ganze Datei prüfen und bei einem Fehler eine Ausnahme werfen — im Menü wäre das falsch: eine Datei mit einem Tippfehler soll man ja gerade auswählen können, um den Fehler danach gemeldet zu bekommen. Außerdem wären für drei bis dreißig Kandidaten ebenso viele vollständige Ladevorgänge nötig, bevor überhaupt etwas zu sehen ist. Der Zeilenabgleich ist billig und kann nicht scheitern.

Begrenzung: Es werden höchstens die ersten 50 Zeilen betrachtet; steht `titel:` weiter unten, bleibt die Zweitzeile leer. Das ist zumutbar, weil die Vorlage den Titel oben führt.

### D6 — Farbe über eine kleine feste Palette, abschaltbar

**Gewählt:** Vier Rollen — Frage, markierter Eintrag, gedimmter Text, Fußzeile — mit festen ANSI-Sequenzen. Farbe wird unterdrückt, wenn `NO_COLOR` gesetzt ist, `TERM` den Wert `dumb` hat oder die Ausgabe kein Terminal ist. Ohne Farbe bleibt das Menü vollständig bedienbar; der markierte Eintrag ist dann allein am Caret erkennbar.

Rationale: `NO_COLOR` ist die verbreitete Übereinkunft dafür. Da das Caret die Markierung schon ohne Farbe trägt, ist die farblose Darstellung kein Notbehelf, sondern gleichwertig.

### D7 — Rückfall auf die bestehende Zahleneingabe

**Gewählt:** `frage_nach_datei()` versucht zuerst das Menü. Ist kein Rohmodus möglich — `termios` nicht importierbar, `sys.stdin` ohne `fileno()`, `TERM=dumb`, oder `tcgetattr` schlägt fehl —, fällt es auf die bisherige Zahleneingabe zurück. Diese bleibt unverändert erhalten und weiterhin durch ihre Tests abgedeckt.

Rationale: Das Menü ist eine Bequemlichkeit, keine Voraussetzung. Ein Terminal, das keinen Rohmodus kann, darf nicht dazu führen, dass sich der Generator gar nicht mehr bedienen lässt. Die bestehende Eingabe ist erprobt und kostet nichts, wenn sie liegen bleibt.

### D8 — Zifferntasten wählen sofort aus

**Gewählt:** Eine Zifferntaste, die auf einen vorhandenen Eintrag zeigt, wählt diesen unmittelbar aus, ohne dass Enter nötig wäre.

Rationale: So entspricht es dem Vorbild und erhält die Muskelerinnerung derer, die bisher eine Zahl getippt haben. Zweistellige Auswahl über Ziffern ist bewusst nicht vorgesehen — ab zehn Einträgen navigiert man mit den Pfeiltasten oder tippt einen Pfad.

## Risks / Trade-offs

- **Terminal bleibt im Rohmodus, wenn das Programm unsanft endet** → Wiederherstellung in einem `finally`, das auch `KeyboardInterrupt` einschließt. Zusätzlich wird der Cursor am Ende in jedem Fall wieder sichtbar geschaltet.
- **Escape-Sequenzen der Pfeiltasten sind mehrteilig** (`\x1b`, `[`, `A`): Ein einzelnes `\x1b` kann sowohl Esc als auch der Anfang einer Pfeiltaste sein → Nach einem `\x1b` wird mit kurzer Wartezeit geprüft, ob weitere Zeichen folgen; kommt nichts, gilt es als Esc.
- **Unterschiedliche Terminals senden abweichende Sequenzen** (etwa `\x1bOA` statt `\x1b[A`) → Beide Formen werden erkannt; unbekannte Sequenzen werden verworfen statt fehlgedeutet.
- **Windows ist nicht selbst geprüft** → Der `msvcrt`-Pfad ist vorhanden, aber ungetestet; schlägt der Import fehl, greift D7. Das ist ehrlicher, als Windows-Unterstützung zu behaupten.
- **Titel-Zweitzeile kann in die Irre führen**, wenn jemand `titel:` in einem Kommentar stehen hat → Der Abgleich verlangt den Schlüssel am Zeilenanfang; ein Kommentarzeichen davor schließt die Zeile aus.
- **Der Screenshot ist Vorbild, nicht Vorgabe**: Ziel ist erkennbare Ähnlichkeit, nicht pixelgleiche Nachbildung. Anders als beim Buchfahrplan gibt es hier keinen Pixelvergleich — geprüft wird der erzeugte Zeilenaufbau.

## Open Questions

Keine. Inhalt der Zweitzeile (Titel aus der Datei) und Verhalten bei vielen Dateien (mitscrollendes Fenster) sind mit dem Nutzer geklärt.
