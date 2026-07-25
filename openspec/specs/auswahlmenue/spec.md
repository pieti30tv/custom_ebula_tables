# auswahlmenue Specification

## Purpose
Das Pfeiltasten-Menü als solches — Darstellung, Tastenbelegung, Scrollfenster, Farbbehandlung, Rohmodus des Terminals und der Rückfall auf die Zeileneingabe.

## Requirements

### Requirement: Auswahl mit den Pfeiltasten

Das Menü SHALL eine Liste von Einträgen anzeigen, von denen genau einer markiert ist. `↑` und `↓` SHALL die Markierung um einen Eintrag verschieben, `Enter` SHALL den markierten Eintrag auswählen und das Menü beenden.

Die Markierung SHALL an den Listenenden umlaufen: `↑` auf dem ersten Eintrag springt auf den letzten, `↓` auf dem letzten auf den ersten.

Beim Start SHALL der erste Eintrag markiert sein.

#### Scenario: Navigation nach unten

- **WHEN** der erste Eintrag markiert ist und `↓` gedrückt wird
- **THEN** ist der zweite Eintrag markiert

#### Scenario: Navigation nach oben

- **WHEN** der zweite Eintrag markiert ist und `↑` gedrückt wird
- **THEN** ist der erste Eintrag markiert

#### Scenario: Umlauf am Listenende

- **WHEN** der letzte Eintrag markiert ist und `↓` gedrückt wird
- **THEN** ist der erste Eintrag markiert

#### Scenario: Umlauf am Listenanfang

- **WHEN** der erste Eintrag markiert ist und `↑` gedrückt wird
- **THEN** ist der letzte Eintrag markiert

#### Scenario: Auswahl mit Enter

- **WHEN** ein Eintrag markiert ist und `Enter` gedrückt wird
- **THEN** liefert das Menü diesen Eintrag zurück und beendet sich

### Requirement: Zifferntasten wählen unmittelbar aus

Ist ein nicht bearbeitbarer Eintrag markiert, SHALL eine Zifferntaste, die auf einen vorhandenen Eintrag zeigt, diesen unmittelbar auswählen, ohne dass zusätzlich `Enter` gedrückt werden muss. Eine Zifferntaste außerhalb des Listenbereichs SHALL wirkungslos bleiben.

Ist ein bearbeitbarer Eintrag markiert, SHALL eine Zifferntaste stattdessen in dessen Textfeld geschrieben werden — sonst ließe sich kein Pfad eingeben, der Ziffern enthält.

#### Scenario: Direktauswahl per Ziffer

- **WHEN** die Liste vier Einträge hat und `2` gedrückt wird
- **THEN** liefert das Menü den zweiten Eintrag zurück, ohne auf `Enter` zu warten

#### Scenario: Ziffer außerhalb der Liste

- **WHEN** die Liste vier Einträge hat und `9` gedrückt wird
- **THEN** bleibt die Markierung unverändert und das Menü läuft weiter

#### Scenario: Ziffer auf einem bearbeitbaren Eintrag

- **WHEN** ein bearbeitbarer Eintrag markiert ist und `1` gedrückt wird
- **THEN** erscheint `1` im Textfeld und die Markierung springt nicht

### Requirement: Bearbeitbarer Eintrag nimmt Getipptes unmittelbar auf

Ein Eintrag KANN als bearbeitbar gekennzeichnet sein. Ist ein solcher Eintrag markiert, SHALL jedes getippte druckbare Zeichen unmittelbar an seinen Text angehängt werden, ohne dass zuvor ein Bearbeitungsmodus zu betreten wäre.

Solange nichts getippt wurde, SHALL die Beschriftung als gedimmter Platzhalter erscheinen, dem ein Textcursor vorangestellt ist. Sobald Text vorliegt, SHALL dieser den Platzhalter ersetzen und der Textcursor hinter dem Text stehen. Ist der Eintrag nicht markiert, SHALL kein Textcursor erscheinen.

Die Rücktaste SHALL das letzte Zeichen entfernen; auf leerem Textfeld SHALL sie wirkungslos bleiben. `Enter` SHALL den getippten Text als Ergebnis liefern; ist das Textfeld leer oder enthält es nur Leerraum, SHALL `Enter` wirkungslos bleiben, statt ein leeres Ergebnis zu liefern.

Navigation mit `↑`, `↓`, `Pos1` und `Ende` SHALL auch bei markiertem bearbeitbarem Eintrag wirken; bereits getippter Text SHALL dabei erhalten bleiben.

#### Scenario: Tippen ersetzt den Platzhalter

- **WHEN** ein bearbeitbarer Eintrag markiert ist und `a`, `b`, `c` getippt werden
- **THEN** zeigt der Eintrag `abc` mit Textcursor dahinter, und der Platzhalter erscheint nicht mehr

#### Scenario: Platzhalter mit Cursor bei leerem Textfeld

- **WHEN** ein bearbeitbarer Eintrag markiert ist und nichts getippt wurde
- **THEN** erscheint der Textcursor vor dem gedimmten Platzhalter

#### Scenario: Kein Cursor ohne Markierung

- **WHEN** ein bearbeitbarer Eintrag nicht markiert ist
- **THEN** erscheint an ihm kein Textcursor

#### Scenario: Bestätigen mit Enter

- **WHEN** in einem bearbeitbaren Eintrag Text steht und `Enter` gedrückt wird
- **THEN** liefert das Menü diesen Eintrag mit dem getippten Text als Wert zurück

#### Scenario: Enter bei leerem Textfeld

- **WHEN** ein bearbeitbarer Eintrag markiert, sein Textfeld aber leer ist und `Enter` gedrückt wird
- **THEN** liefert das Menü nichts zurück und läuft weiter

#### Scenario: Rücktaste löscht

- **WHEN** im Textfeld `ab` steht und die Rücktaste gedrückt wird
- **THEN** steht dort noch `a`

#### Scenario: Text überlebt das Navigieren

- **WHEN** Text getippt, dann zu einem anderen Eintrag und zurück navigiert wird
- **THEN** steht der zuvor getippte Text unverändert im Textfeld

#### Scenario: Abbruch beim Tippen

- **WHEN** während des Tippens `Strg-C` oder `Esc` gedrückt wird
- **THEN** endet das Menü ohne Auswahl

### Requirement: Vorbelegung des Textfelds

Das Menü SHALL sich mit einem vorbelegten Text für den bearbeitbaren Eintrag aufrufen lassen, damit ein Aufrufer nach einer verworfenen Eingabe erneut fragen kann, ohne dass das Getippte verloren geht.

#### Scenario: Vorbelegter Text

- **WHEN** das Menü mit einer Vorbelegung aufgerufen wird
- **THEN** steht diese im Textfeld des bearbeitbaren Eintrags und lässt sich unmittelbar mit `Enter` bestätigen

### Requirement: Darstellung nach dem Vorbild der Claude-Code-Frageeingabe

Das Menü SHALL folgende Zeilen erzeugen: eine Fragezeile, eine Leerzeile, je Eintrag eine Zeile aus laufender Nummer und Beschriftung, darunter bei vorhandener Zusatzinfo eine gedimmte Zweitzeile, sowie abschließend eine gedimmte Fußzeile mit den Tastenhinweisen.

Der markierte Eintrag SHALL durch ein vorangestelltes Caret `❯` gekennzeichnet sein; nicht markierte Einträge SHALL an dieser Stelle Leerraum tragen, sodass die Beschriftungen bündig stehen.

Die Fußzeile MUSS die Tasten für Auswählen, Navigieren und Abbrechen nennen.

#### Scenario: Aufbau der Ausgabe

- **WHEN** das Menü mit drei Einträgen gezeichnet wird
- **THEN** enthalten die erzeugten Zeilen die Fragezeile, drei nummerierte Einträge und die Fußzeile mit den Tastenhinweisen

#### Scenario: Caret nur beim markierten Eintrag

- **WHEN** der zweite von drei Einträgen markiert ist
- **THEN** trägt genau die Zeile des zweiten Eintrags das Caret, und die Beschriftungen aller Einträge beginnen an derselben Spalte

#### Scenario: Gedimmte Zweitzeile

- **WHEN** ein Eintrag eine Zusatzinfo führt
- **THEN** erscheint sie in einer eigenen Zeile unter dem Eintrag

#### Scenario: Eintrag ohne Zusatzinfo

- **WHEN** ein Eintrag keine Zusatzinfo führt
- **THEN** wird für ihn keine Zweitzeile erzeugt

### Requirement: Mitscrollendes Fenster bei langen Listen

Übersteigt die Zahl der Einträge den verfügbaren Platz, SHALL das Menü nur einen Ausschnitt anzeigen. Sichtbar SHALL höchstens die kleinere der beiden Größen sein: zehn Einträge oder die Terminalhöhe abzüglich des Platzes für Frage, Leerzeile, Fußzeile und Hinweiszeilen. Es SHALL jedoch immer mindestens drei Einträge zeigen.

Bewegt sich die Markierung über den Rand des Ausschnitts hinaus, SHALL der Ausschnitt mitwandern, sodass die Markierung sichtbar bleibt. Liegen Einträge außerhalb des Ausschnitts, SHALL ober- beziehungsweise unterhalb ein gedimmter Hinweis mit der Zahl der verborgenen Einträge erscheinen.

#### Scenario: Kurze Liste ohne Ausschnitt

- **WHEN** weniger Einträge vorliegen als der Ausschnitt fasst
- **THEN** werden alle Einträge gezeigt und es erscheint kein Hinweis auf weitere

#### Scenario: Ausschnitt wandert mit

- **WHEN** die Markierung über den unteren Rand des Ausschnitts hinaus bewegt wird
- **THEN** wandert der Ausschnitt mit und die Markierung bleibt sichtbar

#### Scenario: Hinweis auf verborgene Einträge

- **WHEN** Einträge ober- und unterhalb des Ausschnitts liegen
- **THEN** erscheint oben und unten je ein Hinweis mit der Zahl der dort verborgenen Einträge

#### Scenario: Sehr kleines Terminal

- **WHEN** die Terminalhöhe rechnerisch weniger als drei Einträge zuließe
- **THEN** werden dennoch drei Einträge gezeigt

### Requirement: Abbruch über Esc und Strg-C

`Esc` und `Strg-C` SHALL das Menü ohne Auswahl beenden. Das Menü SHALL in diesem Fall kenntlich machen, dass nichts ausgewählt wurde.

Ein einzelnes `Esc` DARF NICHT mit dem einleitenden Zeichen einer Pfeiltasten-Sequenz verwechselt werden.

#### Scenario: Abbruch mit Esc

- **WHEN** `Esc` gedrückt wird
- **THEN** endet das Menü ohne Auswahl

#### Scenario: Abbruch mit Strg-C

- **WHEN** `Strg-C` gedrückt wird
- **THEN** endet das Menü ohne Auswahl

#### Scenario: Esc wird nicht mit einer Pfeiltaste verwechselt

- **WHEN** `Esc` gedrückt wird und keine weiteren Zeichen folgen
- **THEN** wird es als Abbruch und nicht als Beginn einer Pfeiltasten-Sequenz gewertet

### Requirement: Terminal wird in jedem Fall wiederhergestellt

Für die Tastenabfrage SHALL das Menü das Terminal in den Rohmodus schalten und die vorherigen Einstellungen sichern. Diese SHALL es beim Verlassen in jedem Fall wiederherstellen — auch bei Abbruch, bei einer Ausnahme und bei `Strg-C`. Ein zuvor ausgeblendeter Cursor MUSS wieder sichtbar geschaltet werden.

Nach dem Verlassen SHALL das Menü seine Zeilen aus dem Terminal entfernen, sodass nur das Ergebnis stehen bleibt und vorher vorhandene Ausgabe erhalten bleibt.

#### Scenario: Wiederherstellung nach Auswahl

- **WHEN** das Menü regulär mit einer Auswahl endet
- **THEN** sind die Terminaleinstellungen wiederhergestellt und der Cursor ist sichtbar

#### Scenario: Wiederherstellung nach einer Ausnahme

- **WHEN** während der Menüschleife eine Ausnahme auftritt
- **THEN** sind die Terminaleinstellungen wiederhergestellt, bevor die Ausnahme weitergereicht wird

#### Scenario: Vorherige Ausgabe bleibt erhalten

- **WHEN** vor dem Menü Text im Terminal stand
- **THEN** ist dieser Text nach dem Verlassen des Menüs noch vorhanden

### Requirement: Farbe ist abschaltbar und nicht notwendig

Das Menü SHALL Farbe nur verwenden, wenn die Ausgabe an einem Terminal hängt, die Umgebungsvariable `NO_COLOR` nicht gesetzt ist und `TERM` nicht den Wert `dumb` hat. Ohne Farbe SHALL das Menü unverändert bedienbar bleiben; der markierte Eintrag MUSS dann allein am Caret erkennbar sein.

#### Scenario: NO_COLOR unterdrückt Farbe

- **WHEN** `NO_COLOR` gesetzt ist
- **THEN** enthalten die erzeugten Zeilen keine ANSI-Farbsequenzen

#### Scenario: TERM=dumb unterdrückt Farbe

- **WHEN** `TERM` den Wert `dumb` hat
- **THEN** enthalten die erzeugten Zeilen keine ANSI-Farbsequenzen

#### Scenario: Markierung ohne Farbe erkennbar

- **WHEN** Farbe unterdrückt ist
- **THEN** ist der markierte Eintrag am Caret erkennbar

### Requirement: Rückfall, wenn kein Rohmodus möglich ist

Lässt sich das Terminal nicht in den Rohmodus schalten — etwa weil das Modul dafür fehlt, die Standardeingabe keinen Dateideskriptor hat oder die Umschaltung scheitert —, SHALL das Menü dies melden, ohne eine Ausnahme nach außen zu geben, damit der Aufrufer auf eine Zeileneingabe zurückfallen kann.

#### Scenario: Rohmodus nicht verfügbar

- **WHEN** die Umschaltung in den Rohmodus scheitert
- **THEN** endet das Menü ohne Ausnahme und meldet, dass es nicht verwendbar ist

#### Scenario: Standardeingabe ohne Dateideskriptor

- **WHEN** die Standardeingabe keinen Dateideskriptor besitzt
- **THEN** meldet das Menü, dass es nicht verwendbar ist
