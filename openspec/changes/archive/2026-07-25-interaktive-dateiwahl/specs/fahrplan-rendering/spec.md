## MODIFIED Requirements

### Requirement: Kommandozeilenaufruf

Der Generator SHALL über die Kommandozeile mit dem Pfad zur YAML-Datei aufgerufen werden. Fehlt der Pfad, SHALL er bei interaktiver Standardeingabe danach fragen und ansonsten mit Hilfe beziehungsweise Fehlermeldung und einem Rückgabewert ungleich 0 enden; das Verhalten der Abfrage regelt die Capability `interaktive-dateiwahl`.

Er SHALL eine Option zur Angabe des Ausgabepfads unterstützen; ohne diese SHALL der Ausgabepfad aus dem Eingabepfad mit der Endung `.pdf` gebildet werden — auch dann, wenn der Eingabepfad aus der Abfrage stammt. Der Ausgabepfad SHALL NICHT abgefragt werden.

Er SHALL bei Erfolg den Ausgabepfad und die Zahl der erzeugten Seiten und Zeilen melden und mit Rückgabewert 0 enden; bei Fehlern SHALL er mit einem Rückgabewert ungleich 0 enden.

#### Scenario: Aufruf mit Ausgabepfad

- **WHEN** der Generator mit einer gültigen YAML-Datei und einer Ausgabeoption aufgerufen wird
- **THEN** entsteht das PDF am angegebenen Pfad, es wird eine Erfolgsmeldung mit Seiten- und Zeilenzahl ausgegeben und der Rückgabewert ist 0

#### Scenario: Aufruf ohne Ausgabepfad

- **WHEN** der Generator mit `frankenbahn.yaml` ohne Ausgabeoption aufgerufen wird
- **THEN** entsteht `frankenbahn.pdf` im selben Verzeichnis

#### Scenario: Fehlerhafte Eingabe

- **WHEN** die YAML-Datei ungültig ist
- **THEN** wird eine Fehlermeldung auf die Fehlerausgabe geschrieben, keine PDF-Datei angelegt und der Rückgabewert ist ungleich 0

#### Scenario: Ausgabepfad nach einer Abfrage

- **WHEN** der Eingabepfad über die Abfrage ermittelt wurde und keine Ausgabeoption angegeben ist
- **THEN** wird der Ausgabepfad aus dem gewählten Eingabepfad abgeleitet und nicht abgefragt
