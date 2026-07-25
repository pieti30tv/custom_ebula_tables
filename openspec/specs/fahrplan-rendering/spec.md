# fahrplan-rendering Specification

## Purpose
Das Erzeugen des PDF aus validierten Daten — Geschwindigkeits-Leiter-Berechnung, Seitenumbruch, Kopfwiederholung, CLI-Aufruf und Ausgabeoptionen.

## Requirements

### Requirement: Geschwindigkeits-Leiter wird aus dem Geschwindigkeitswert berechnet

Der Generator SHALL den grauen Leiterbalken der Geschwindigkeitsspalte allein aus dem Geschwindigkeitswert berechnen. Die linke Kante des Balkens SHALL sich nach `x = 92.88 + (v − 40) / 10 × 2.13` bestimmen; der Balken SHALL 2.56 pt breit und im Grauwert 0.6 (`#999999`) gefüllt sein.

#### Scenario: Balkenposition für belegte Werte

- **WHEN** eine Zeile die Geschwindigkeit 40, 80, 90, 100, 110, 120, 140 oder 160 setzt
- **THEN** liegt die linke Balkenkante bei 92.88, 101.40, 103.53, 105.66, 107.79, 109.92, 114.18 bzw. 118.44 mit einer Abweichung unter 0.05 pt

#### Scenario: Geklammerte Geschwindigkeit setzt den Balken

- **WHEN** eine Zeile die Geschwindigkeit `"(50)"` setzt
- **THEN** wird der Balken für den Wert 50 gezeichnet

### Requirement: Leiterbalken läuft bis zum nächsten Geschwindigkeitswechsel durch

Der Balken einer Geschwindigkeit SHALL ununterbrochen von der Zeile ihres Wechsels bis zur Zeile des nächsten Geschwindigkeitswechsels laufen. Aufeinanderfolgende Balken SHALL sich am Stoß um 0.42 pt überlappen. Der letzte Balken SHALL bis zur unteren Tabellenbegrenzung laufen.

#### Scenario: Durchlaufender Balken über mehrere Zeilen

- **WHEN** die Geschwindigkeit in Zeile 5 auf 100 wechselt und in Zeile 12 auf 120
- **THEN** ist zwischen Zeile 5 und Zeile 12 genau ein durchgehender Balken an der Position für 100 gezeichnet, ohne Lücke an Zeilengrenzen

#### Scenario: Balken bis Tabellenende

- **WHEN** nach dem letzten Geschwindigkeitswechsel noch Zeilen folgen
- **THEN** läuft dessen Balken bis zur unteren Tabellenbegrenzung durch

#### Scenario: Überlappung am Stoß

- **WHEN** zwei aufeinanderfolgende Balken vermessen werden
- **THEN** beginnt der zweite 0.42 pt oberhalb des Endes des ersten

### Requirement: Seitenumbruch mit wiederholtem Kopf im A4-Modus

Im Modus `a4` SHALL der Generator Seiten im Format 595.32 × 841.92 pt erzeugen und die Zeilen auf so viele Seiten verteilen, wie nötig sind. Jede Seite SHALL den vollständigen Kopfblock und die Spaltenkopfzeile wiederholen. Der Umbruch SHALL erfolgen, sobald die untere Tabellenbegrenzung erreicht wäre.

#### Scenario: Zweite Seite bei Überlauf

- **WHEN** eine Eingabe mehr Zeilen enthält, als auf eine Seite passen
- **THEN** entsteht eine zweite Seite mit vollständig wiederholtem Kopfblock und Spaltenkopfzeile

#### Scenario: Ein durchlaufender Balken über den Seitenumbruch

- **WHEN** ein Geschwindigkeitsbalken über einen Seitenumbruch hinweg gilt
- **THEN** wird er auf beiden Seiten gezeichnet, jeweils von der Tabellenoberkante bzw. bis zur Tabellenunterkante

#### Scenario: Letzte Seite nicht voll

- **WHEN** die letzte Seite weniger Zeilen enthält als eine volle Seite
- **THEN** wird die untere Tabellenbegrenzung unmittelbar unter der letzten Zeile gezogen und nicht am Seitenende

### Requirement: Einzelseitenmodus mit variabler Seitenhöhe

Im Modus `einzelseite` SHALL der Generator genau eine Seite der Breite 595.92 pt erzeugen, deren Höhe sich aus der Zeilenzahl ergibt, sodass alle Zeilen ohne Umbruch darauf Platz finden.

#### Scenario: Seitenhöhe folgt der Zeilenzahl

- **WHEN** eine Eingabe mit 200 Zeilen im Einzelseitenmodus gerendert wird
- **THEN** hat das PDF genau eine Seite, deren Höhe alle 200 Zeilen und die untere Tabellenbegrenzung aufnimmt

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

### Requirement: Deterministische Ausgabe

Zweimaliges Rendern derselben Eingabedatei SHALL byteweise identische PDF-Dateien ergeben. Zeitstempel und andere veränderliche Metadaten MÜSSEN aus dem Dokument entfernt oder auf einen festen Wert gesetzt werden.

#### Scenario: Wiederholtes Rendern

- **WHEN** dieselbe Eingabedatei zweimal hintereinander gerendert wird
- **THEN** sind die beiden Ausgabedateien byteweise identisch

### Requirement: Warnung bei Kollision der Leiter mit der Zahlenzelle

Der Generator SHALL eine Warnung ausgeben, wenn ein Leiterbalken bei hohen Geschwindigkeiten die linke Kante der Zahlenzelle bei x = 122.70 erreichen oder überschreiten würde. Die Ausgabe SHALL dennoch erzeugt werden.

#### Scenario: Sehr hohe Geschwindigkeit

- **WHEN** eine Zeile eine Geschwindigkeit setzt, deren Balken x = 122.70 erreicht oder überschreitet
- **THEN** wird eine Warnung mit Geschwindigkeitswert und betroffener Zeile ausgegeben und das PDF trotzdem erzeugt

### Requirement: Zackenband der Neigungsspalte

Im Stil `zacken` SHALL der Generator die Neigung als durchgehendes Zickzackband zeichnen. Aufeinanderfolgende Zeilen mit `neig >= 1` MÜSSEN zu einem Band zusammengefasst werden, das sich über den gesamten Zeilenbereich erstreckt; Zeilen mit `neig = 2` MÜSSEN zusätzlich ein zweites Band links daneben erhalten. Das Band SHALL als Vektorzug gezeichnet werden und DARF KEINE waagerechten Stücke enthalten.

Die Referenzen setzen das Band als gedrehte Zeichenkette aus Lucida Sans Unicode, deren Länge sich aus der Zahl der getippten Zeichen ergibt und deshalb nicht am Zeilenraster ausgerichtet ist. Der Generator richtet stattdessen am Zeilenraster aus: für eine Vorlage, in die zeilenweise eingetragen wird, ist das die brauchbarere Regel. Die Abweichung beträgt höchstens eine halbe Zeile an jedem Bandende.

#### Scenario: Zusammenhängendes Band

- **WHEN** drei aufeinanderfolgende Zeilen `neig: 1` führen
- **THEN** entsteht ein einziges durchgehendes Band über alle drei Zeilen, ohne Unterbrechung an den Zeilengrenzen

#### Scenario: Doppelte Neigung

- **WHEN** eine Zeile `neig: 2` führt
- **THEN** werden zwei Bänder nebeneinander gezeichnet

#### Scenario: Keine waagerechten Stücke

- **WHEN** ein Band an einer beliebigen Stelle endet
- **THEN** enthält kein Segment des Bands zwei Punkte mit gleicher y-Koordinate
