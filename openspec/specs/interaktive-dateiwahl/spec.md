# interaktive-dateiwahl Specification

## Purpose
Die Abfrage des Eingabepfads beim Start — wann sie greift, wie die Kandidaten gefunden und angeboten werden, wie Eingaben ausgewertet werden und wie sich der Generator ohne Terminal verhält.

## Requirements

### Requirement: Abfrage des Eingabepfads bei fehlendem Argument

Wird der Generator ohne Eingabepfad aufgerufen und ist die Standardeingabe ein Terminal, SHALL er nach dem Pfad der zu verarbeitenden YAML-Datei fragen, statt die Hilfe auszugeben. Der ermittelte Pfad SHALL anschließend genauso verarbeitet werden, als wäre er als Argument übergeben worden.

Ein Aufruf mit Eingabepfad DARF NICHT zu einer Abfrage führen.

#### Scenario: Aufruf ohne Argument im Terminal

- **WHEN** der Generator ohne Argumente aufgerufen wird und die Standardeingabe ein Terminal ist
- **THEN** erscheint eine Abfrage nach der Fahrplandatei, und nach gültiger Eingabe wird das PDF erzeugt wie bei einem Aufruf mit Argument

#### Scenario: Aufruf mit Argument bleibt unverändert

- **WHEN** der Generator mit einem Eingabepfad aufgerufen wird
- **THEN** erscheint keine Abfrage

#### Scenario: Optionen ohne Eingabepfad

- **WHEN** der Generator nur mit Optionen wie `-o ziel.pdf`, aber ohne Eingabepfad aufgerufen wird
- **THEN** erscheint die Abfrage, und die übergebenen Optionen bleiben wirksam

### Requirement: Ohne Terminal wird nicht gefragt

Ist die Standardeingabe kein Terminal, SHALL sich der Generator bei fehlendem Eingabepfad wie bisher verhalten: Hilfe beziehungsweise Fehlermeldung ausgeben und mit einem Rückgabewert ungleich 0 enden. Er DARF NICHT auf eine Eingabe warten.

Damit bleiben Aufrufe aus Skripten, Pipelines und automatisierten Läufen blockierungsfrei.

#### Scenario: Aufruf aus einem Skript

- **WHEN** der Generator ohne Argumente aufgerufen wird und die Standardeingabe kein Terminal ist
- **THEN** wird keine Abfrage gestellt, es wird nicht auf Eingabe gewartet, und der Rückgabewert ist ungleich 0

### Requirement: Auswahlliste der gefundenen Fahrplandateien

Für die Abfrage SHALL der Generator rekursiv im Verzeichnis `plaene/` nach Dateien mit der Endung `.yaml` suchen und die Fundstellen aufsteigend sortiert und fortlaufend ab 1 nummeriert anzeigen. Die Sortierung MUSS bei unveränderter Dateilage zwischen zwei Aufrufen dieselbe Nummerierung ergeben.

Verzeichnisse außerhalb von `plaene/` DÜRFEN NICHT durchsucht werden, damit Testfixtures und Planungsdateien nicht in der Auswahl erscheinen.

#### Scenario: Mehrere Fahrplandateien

- **WHEN** unter `plaene/` mehrere YAML-Dateien liegen, auch in Unterverzeichnissen
- **THEN** werden alle gefunden und sortiert mit fortlaufenden Nummern ab 1 angezeigt

#### Scenario: Stabile Nummerierung

- **WHEN** die Abfrage bei unveränderter Dateilage zweimal gestellt wird
- **THEN** trägt jede Datei beide Male dieselbe Nummer

#### Scenario: Fixtures erscheinen nicht

- **WHEN** außerhalb von `plaene/` YAML-Dateien liegen, etwa unter `tests/fixtures/`
- **THEN** erscheinen sie nicht in der Auswahlliste

#### Scenario: Kein Verzeichnis plaene

- **WHEN** kein Verzeichnis `plaene/` vorhanden ist oder es keine YAML-Datei enthält
- **THEN** wird keine Liste angezeigt, sondern nur nach einem Pfad gefragt

### Requirement: Eingabe als Nummer, Pfad oder Vorgabe

Die Abfrage SHALL eine Eingabe, die vollständig aus Ziffern besteht und im Bereich der angezeigten Liste liegt, als Auswahl des entsprechenden Listeneintrags auswerten. Jede andere nichtleere Eingabe SHALL als Dateipfad ausgewertet werden. Eine leere Eingabe SHALL die angebotene Vorgabe übernehmen.

Als Vorgabe SHALL der erste Eintrag der Liste angeboten werden; gibt es keine Liste, SHALL keine Vorgabe angeboten werden.

#### Scenario: Auswahl per Nummer

- **WHEN** die Liste drei Einträge hat und `2` eingegeben wird
- **THEN** wird der zweite Eintrag der Liste verarbeitet

#### Scenario: Auswahl per Pfad

- **WHEN** ein vorhandener Pfad eingegeben wird, der nicht in der Liste steht
- **THEN** wird diese Datei verarbeitet

#### Scenario: Vorgabe per Enter

- **WHEN** die Liste mindestens einen Eintrag hat und die Eingabe leer bleibt
- **THEN** wird der erste Eintrag der Liste verarbeitet

#### Scenario: Leere Eingabe ohne Vorgabe

- **WHEN** keine Liste angeboten wird und die Eingabe leer bleibt
- **THEN** endet der Generator ohne Ausgabedatei und mit einem Rückgabewert ungleich 0

### Requirement: Erneute Frage bei ungültiger Eingabe

Bei einer Nummer außerhalb des Listenbereichs oder einem Pfad, der nicht auf eine vorhandene Datei zeigt, SHALL die Abfrage eine Meldung ausgeben und erneut fragen. Nach einer festen Obergrenze an Versuchen SHALL sie mit einem Rückgabewert ungleich 0 abbrechen, damit kein Aufruf endlos weiterfragt.

Eine Zahl außerhalb des Listenbereichs SHALL als Fehleingabe zur Liste gemeldet und NICHT als Dateipfad ausgewertet werden.

#### Scenario: Nummer außerhalb der Liste

- **WHEN** die Liste drei Einträge hat und `9` eingegeben wird
- **THEN** wird eine Meldung zum gültigen Nummernbereich ausgegeben und erneut gefragt

#### Scenario: Nicht vorhandener Pfad

- **WHEN** ein Pfad eingegeben wird, unter dem keine Datei liegt
- **THEN** wird gemeldet, dass die Datei nicht gefunden wurde, und erneut gefragt

#### Scenario: Gültige Eingabe nach Fehlversuch

- **WHEN** nach einer ungültigen Eingabe eine gültige folgt
- **THEN** wird die gewählte Datei verarbeitet

#### Scenario: Obergrenze an Versuchen

- **WHEN** fortlaufend ungültige Eingaben kommen
- **THEN** bricht die Abfrage nach der festgelegten Zahl an Versuchen ab und der Rückgabewert ist ungleich 0

### Requirement: Abbruch ohne Traceback

Wird die Abfrage mit Strg-C oder Strg-D beendet, SHALL der Generator eine kurze Meldung ausgeben und mit einem Rückgabewert ungleich 0 enden. Es DARF KEIN Traceback auf der Ausgabe erscheinen und keine Ausgabedatei entstehen.

#### Scenario: Abbruch mit Strg-C

- **WHEN** die Abfrage mit Strg-C beendet wird
- **THEN** erscheint eine Abbruchmeldung ohne Traceback und der Rückgabewert ist ungleich 0

#### Scenario: Abbruch mit Strg-D

- **WHEN** die Abfrage mit Strg-D beendet wird
- **THEN** erscheint eine Abbruchmeldung ohne Traceback und der Rückgabewert ist ungleich 0
