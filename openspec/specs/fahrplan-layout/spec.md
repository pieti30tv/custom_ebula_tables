# fahrplan-layout Specification

## Purpose
Die pixelgenaue Reproduktion des Referenz-Layouts — Seitengeometrie, Spaltenraster, Zeilenraster, Schriften, Linien, Farben, Kopfblock und die Darstellungsvarianten einzelner Zellen.

## Requirements

### Requirement: Layoutkonstanten liegen isoliert und tragen die vermessenen Werte

Sämtliche Geometrie-, Schrift- und Farbwerte des Layouts SHALL in einem eigenen Modul als benannte Konstanten liegen. Dieses Modul DARF KEINEN Zeichen- oder Ablaufcode enthalten. Zeichnender Code DARF KEINE Zahlenliterale für Positionen, Größen, Linienstärken oder Farben enthalten, sondern MUSS sie aus diesem Modul beziehen.

#### Scenario: Keine Magic Numbers im Renderer

- **WHEN** der zeichnende Code auf Zahlenliterale geprüft wird
- **THEN** enthält er keine Positions-, Größen-, Linienstärken- oder Farbwerte außerhalb des Layoutmoduls

### Requirement: Spaltenraster entspricht den vermessenen Kanten

Das Spaltenraster SHALL den aus `FSN S1 Frankfurt-Wiesbaden.pdf` vermessenen Kanten in PDF-Punkten entsprechen: linker Inhaltsrand 49.80; Geschwindigkeitsspalte 92.88 bis 144.43 mit der Zahlenzelle ab 122.70; km-Spalte 144.43 bis 174.20; leere Grafikspalte 174.20 bis 188.95; leere Spalte 188.95 bis 197.89; Symbolspalte 197.89 bis 213.90; Namensspalte 213.90 bis 356.60 mit Textbeginn bei 215.57; Neigungsspalte 356.60 bis 372.35; drei leere Spalten 372.35 bis 415.38, 415.38 bis 458.41 und 458.41 bis 544.90.

#### Scenario: Senkrechte Linien an den Sollpositionen

- **WHEN** ein erzeugtes PDF auf senkrechte Linien untersucht wird
- **THEN** liegen Linien bei x = 92.88, 144.43, 188.95, 197.89, 372.35, 415.38 und 458.41, jeweils mit einer Abweichung unter 0.05 pt

#### Scenario: Linienstärken je Spaltenkante

- **WHEN** die senkrechten Linien auf ihre Strichstärke geprüft werden
- **THEN** hat die Linie bei x = 197.89 die Stärke 1.28 pt, die Linie bei x = 188.95 die Stärke 0.43 pt und alle übrigen die Stärke 0.85 pt

#### Scenario: Linienfarbe

- **WHEN** eine senkrechte Rasterlinie, die Kopftrennlinie oder eine Tabellenbegrenzung auf ihre Farbe geprüft wird
- **THEN** ist sie im Grauwert 0.4 (`#666666`) gezeichnet, nicht schwarz

### Requirement: Jede Linienart trägt ihre eigene Farbe

Die drei Linienarten der Tabelle SHALL unterschiedlich eingefärbt werden, wie in der Referenz gemessen: Spaltenkanten, Kopftrennlinie und Tabellenbegrenzung im Grauwert 0.4; die Zeilentrennlinie unter der Namenszelle im Grauwert 0.8; die waagerechte Begrenzung einer Geschwindigkeitswechsel-Zelle in Schwarz.

Die Strichstärke allein bestimmt die Farbe also nicht: Zeilentrennlinie und Tempo-Kastenlinie sind beide 0.426 pt stark, aber verschieden gefärbt.

#### Scenario: Zeilentrennlinie ist hell

- **WHEN** eine Zeilentrennlinie unter der Namenszelle geprüft wird
- **THEN** ist sie im Grauwert 0.8 gezeichnet

#### Scenario: Tempo-Kastenlinie ist schwarz

- **WHEN** die waagerechte Linie am Kopf einer Geschwindigkeitswechsel-Zelle geprüft wird
- **THEN** ist sie in Schwarz gezeichnet

### Requirement: Zeilenraster und Tabellenbegrenzung

Die Tabelle SHALL bei y = 85.85 mit einer 1.28 pt starken Linie beginnen. Jede Tabellenzeile SHALL eine Höhe von 10.651 pt haben. Unter jeder Zeile SHALL eine 0.43 pt starke Trennlinie ausschließlich über die Breite der Namensspalte (x 213.90 bis 356.60) gezeichnet werden. Die Tabelle SHALL mit einer 1.28 pt starken Linie unterhalb der letzten Zeile abgeschlossen werden. Die senkrechten Rasterlinien SHALL von y = 86.48 bis 0.64 pt oberhalb der Abschlusslinie laufen.

#### Scenario: Zeilenhöhe

- **WHEN** die Trennlinien zweier aufeinanderfolgender Zeilen gemessen werden
- **THEN** beträgt ihr Abstand 10.651 pt mit einer Abweichung unter 0.01 pt

#### Scenario: Trennlinie nur unter der Namensspalte

- **WHEN** eine Zeilentrennlinie vermessen wird
- **THEN** beginnt sie bei x = 213.90 und endet bei x = 356.60 und reicht nicht über die anderen Spalten

#### Scenario: Tabellenabschluss bei 70 Zeilen

- **WHEN** eine Seite 70 Zeilen enthält
- **THEN** liegt die untere 1.28-pt-Linie bei y = 831.41

### Requirement: Kopfblock der Seite

Über der Tabelle SHALL ein Kopfblock stehen mit: der Titelzeile in fetter Schrift der Größe 6.25 bei x = 215.57 und y = 55.69; der Untertitelzeile in derselben Schrift bei y = 66.35; dem Wort `Data:` bei x = 460.12 und y = 56.21 sowie dessen Wert bei x = 503.15 in normaler Schrift der Größe 5.68; dem Hinweistext bei x = 460.12 und y = 66.86; einer 0.85 pt starken Linie über x 49.80 bis 544.90 bei y = 74.98.

#### Scenario: Kopfblock vollständig

- **WHEN** die erste Seite eines erzeugten PDF geprüft wird
- **THEN** finden sich Titel, Untertitel, `Data:` mit Wert und Hinweistext an den angegebenen Positionen mit einer Abweichung unter 0.1 pt

#### Scenario: Leerer Untertitel

- **WHEN** das Kopffeld `untertitel` leer ist
- **THEN** bleibt die Untertitelzeile leer, und alle übrigen Kopf- und Tabellenpositionen bleiben unverändert

### Requirement: Spaltenkopfzeile

Zwischen Kopfblock und Tabellenoberkante SHALL eine Spaltenkopfzeile in fetter Schrift der Größe 4.54 stehen: `Geschwindigkeit` zentriert über x 92.88 bis 144.43, `km` zentriert über x 144.43 bis 188.95, der konfigurierte Namensspaltenkopf linksbündig bei x = 215.57. Die Beschriftung `Höhe` SHALL nur erscheinen, wenn mindestens eine Zeile eine Höhenangabe führt — die FSN-Referenzen führen keine, die Referenz DRA schon.

#### Scenario: Konfigurierbarer Namensspaltenkopf

- **WHEN** das Kopffeld `kopf_name` den Wert `Streckenpunkte` hat
- **THEN** erscheint `Streckenpunkte` statt `Betriebsstelle` an derselben Position

#### Scenario: Höhenkopf nur bei Höhenangaben

- **WHEN** kein Zeileneintrag eine Höhe führt
- **THEN** erscheint die Beschriftung `Höhe` nicht

#### Scenario: Höhenkopf bei vorhandener Höhe

- **WHEN** mindestens ein Zeileneintrag eine Höhe führt
- **THEN** erscheint `Höhe` rechtsbündig am rechten Rand der Namensspalte

#### Scenario: Zentrierung der Kopfbeschriftungen

- **WHEN** die Beschriftung `Geschwindigkeit` vermessen wird
- **THEN** liegt ihre horizontale Mitte bei x = 118.66 mit einer Abweichung unter 0.5 pt

### Requirement: Schriftarten und Schriftgrößen

Das Layout SHALL genau die vermessenen Schriftgrößen verwenden: 6.82 für Geschwindigkeitszahlen, ganze Kilometer und Sonderzeichen; 6.25 für Titel, Untertitel und Namen; 5.68 für Kilometer-Nachkommastellen, Höhenangaben und den rechten Kopfblock; 4.54 für die Spaltenkopfzeile. Die Basisschrift MUSS metrisch mit Arial übereinstimmen und in normaler und fetter Variante vorliegen. Alle verwendeten Schriften MÜSSEN in das erzeugte PDF eingebettet werden.

#### Scenario: Eingebettete Schriften

- **WHEN** ein erzeugtes PDF auf seine Schriftressourcen geprüft wird
- **THEN** sind alle verwendeten Schriften eingebettet, und es wird keine Schrift extern referenziert

#### Scenario: Vom Nutzer bereitgestellte Schriftdatei

- **WHEN** dem Generator über eine Option der Pfad zu einer Arial-Schriftdatei übergeben wird
- **THEN** verwendet er diese anstelle der mitgelieferten metrisch gleichwertigen Schrift

### Requirement: Darstellung der km-Zelle

Die km-Zelle SHALL den ganzzahligen Teil in fetter Schrift der Größe 6.82 rechtsbündig und die Nachkommastelle in normaler Schrift der Größe 5.68 bei x = 169.14 ausgeben. Beide Teile MÜSSEN auf derselben Grundlinie stehen.

#### Scenario: Zerlegung des km-Werts

- **WHEN** eine Zeile den Wert `km: 40.7` hat
- **THEN** erscheint `40` fett rechtsbündig und `7` in kleinerer normaler Schrift rechts daneben bei x = 169.14

#### Scenario: Ganze Kilometer

- **WHEN** eine Zeile den Wert `km: 12.0` hat
- **THEN** erscheint `12` fett und `0` als Nachkommastelle

### Requirement: Darstellung der Geschwindigkeitszelle

Eine Zeile mit Geschwindigkeitsänderung SHALL die Geschwindigkeitszahl rechtsbündig in fetter Schrift der Größe 6.82 in der Zelle x 122.70 bis 144.43 ausgeben und die Zelle mit 0.43 pt starken waagerechten Linien über x 93.30 bis 144.00 ober- und unterhalb begrenzen. Ist die Inversdarstellung gewählt, SHALL die Fläche x 122.70 bis 138.00 sowie die zugehörige km-Zelle x 144.43 bis 174.20 schwarz gefüllt und die Schrift weiß gesetzt werden; die Füllhöhe beträgt 11.08 pt.

#### Scenario: Normale Geschwindigkeitszelle

- **WHEN** eine Zeile den Wert `v: 120` ohne Inversschalter hat
- **THEN** steht `120` schwarz auf weiß rechtsbündig in der Zahlenzelle, umrahmt von zwei 0.43-pt-Linien über x 93.30 bis 144.00

#### Scenario: Inverse Geschwindigkeitszelle

- **WHEN** eine Zeile den Wert `v: 90` mit gesetztem Inversschalter hat
- **THEN** sind die Flächen x 122.70 bis 138.00 und x 144.43 bis 174.20 dieser Zeile schwarz gefüllt und Geschwindigkeit wie Kilometerangabe weiß gesetzt

#### Scenario: Zeile ohne Geschwindigkeitsänderung

- **WHEN** eine Zeile kein Geschwindigkeitsfeld hat
- **THEN** bleibt die Zahlenzelle leer und es werden keine begrenzenden Linien gezeichnet
