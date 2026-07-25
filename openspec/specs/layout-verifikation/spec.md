# layout-verifikation Specification

## Purpose
Der Nachweis der optischen Gleichheit — Referenzdatensätze, Renderer-zu-PDF-Vergleich, Toleranzen und Reporting.

## Requirements

### Requirement: Referenzdatensatz bildet ein Referenz-PDF nach

Das Projekt SHALL einen Referenzdatensatz bereitstellen, der den Inhalt von `FSN S1 Frankfurt-Wiesbaden.pdf` vollständig als YAML-Eingabe nachbildet: alle Zeilen mit ihren Kilometrierungen, Namen, Geschwindigkeitswechseln, Inversmarkierungen, Symbolen und Neigungszeichen. `FSN S1` ist zu wählen, weil es als einziges Referenz-PDF eine auswertbare Textebene besitzt und Abweichungen dadurch auf einzelne Elemente zurückführbar sind.

#### Scenario: Referenzdatensatz ist gültig

- **WHEN** der Referenzdatensatz an den Generator übergeben wird
- **THEN** wird er ohne Fehler oder Warnungen verarbeitet

#### Scenario: Gleiche Zeilenzahl wie das Original

- **WHEN** der Referenzdatensatz gerendert wird
- **THEN** hat die Ausgabe dieselbe Zahl an Tabellenzeilen wie das Original-PDF

### Requirement: Pixelvergleich gegen das Original

Es SHALL einen automatisierten Vergleich geben, der die aus dem Referenzdatensatz erzeugte Ausgabe und das Original-PDF bei 300 dpi rastert und pixelweise vergleicht. Beide Raster MÜSSEN zunächst an der Grenze zwischen Papier und Farbe binarisiert werden; als abweichend zählt ein Pixel, das in einem Bild Farbe trägt und im anderen nicht. Der Vergleich SHALL den Anteil abweichender Pixel und die größte Graustufenabweichung unter diesen Pixeln ermitteln und gegen einen im Test dokumentierten Schwellwert prüfen.

Die Binarisierung ist notwendig, weil Kantenglättung an jeder Linie und jedem Buchstaben Grauunterschiede erzeugt, die kein sichtbarer Unterschied sind. Sie erlaubt zugleich, den Vergleich über Bitoperationen statt über eine Schleife durch neun Millionen Pixel zu führen.

#### Scenario: Übereinstimmung innerhalb der Toleranz

- **WHEN** der Pixelvergleich für den Referenzdatensatz ausgeführt wird
- **THEN** liegt der Anteil abweichender Pixel unter dem dokumentierten Schwellwert und der Vergleich gilt als bestanden

#### Scenario: Differenzbild bei Fehlschlag

- **WHEN** der Pixelvergleich den Schwellwert überschreitet
- **THEN** wird ein Differenzbild in ein Diagnoseverzeichnis geschrieben, dessen Pfad in der Fehlermeldung genannt wird

#### Scenario: Schwellwert ist begründet

- **WHEN** der Schwellwert im Test geprüft wird
- **THEN** ist er mit dem gemessenen Istwert und der Ursache der Restabweichung kommentiert und nicht als runder Schätzwert gesetzt

### Requirement: Strukturelle Prüfung der Geometrie gegen die Sollwerte

Zusätzlich zum Pixelvergleich SHALL es Prüfungen geben, die aus dem erzeugten PDF die Positionen der senkrechten und waagerechten Linien, deren Strichstärken und Farben sowie die x-Positionen der Leiterbalken auslesen und gegen die Konstanten des Layoutmoduls prüfen. Diese Prüfungen MÜSSEN exakt erfüllbar sein und DÜRFEN KEINE Rastertoleranz verwenden.

#### Scenario: Linienpositionen exakt

- **WHEN** die strukturelle Prüfung die senkrechten Linien eines erzeugten PDF ausliest
- **THEN** stimmen deren x-Positionen, Strichstärken und Farben mit den Konstanten des Layoutmoduls überein

#### Scenario: Balkenpositionen exakt

- **WHEN** die strukturelle Prüfung die Leiterbalken ausliest
- **THEN** entspricht jede linke Balkenkante dem aus dem Geschwindigkeitswert berechneten Sollwert

### Requirement: Vergleichsmodus auf der Kommandozeile

Der Generator SHALL einen Vergleichsmodus anbieten, der eine erzeugte und eine vorhandene PDF-Datei gegenüberstellt und den Anteil abweichender Pixel sowie den Pfad eines geschriebenen Differenzbilds meldet. Dieser Modus SHALL auch für andere als die Referenzstrecke nutzbar sein.

#### Scenario: Vergleich zweier PDF-Dateien

- **WHEN** der Vergleichsmodus mit zwei PDF-Pfaden aufgerufen wird
- **THEN** meldet er je Seite den Anteil abweichender Pixel und schreibt ein Differenzbild

#### Scenario: Unterschiedliche Seitenzahl

- **WHEN** die beiden Dateien unterschiedlich viele Seiten haben
- **THEN** meldet der Vergleichsmodus dies als Fehler und endet mit einem Rückgabewert ungleich 0

### Requirement: Prüfung der Sonderzeichendarstellung

Es SHALL eine Prüfung geben, die für jedes der Zeichen `¥`, `▽`, `←`, `⊢` und `⟨` sicherstellt, dass es im erzeugten PDF als sichtbare Glyphe erscheint und nicht als Ersatzzeichen oder Leerraum gerendert wird.

#### Scenario: Alle Sonderzeichen sichtbar

- **WHEN** eine Eingabe gerendert wird, die jedes der Sonderzeichen mindestens einmal verwendet
- **THEN** enthält der gerasterte Bereich jeder betroffenen Zelle gesetzte Pixel, und keine Zelle ist leer

#### Scenario: Kein Ersatzzeichen

- **WHEN** die Glyphen der Sonderzeichen geprüft werden
- **THEN** wird für keines von ihnen die Ersatzglyphe der Schrift verwendet
