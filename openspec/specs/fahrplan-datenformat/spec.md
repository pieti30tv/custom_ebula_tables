# fahrplan-datenformat Specification

## Purpose
Struktur, Felder, Validierung und Fehlermeldungen der YAML-Eingabedatei des Buchfahrplan-Generators; Regeln, wie Zeilen, Geschwindigkeitswechsel, Höhen und Neigungen beschrieben werden.

## Requirements

### Requirement: YAML-Eingabedatei mit Kopfblock und Zeilenliste

Der Generator SHALL eine UTF-8-kodierte YAML-Datei als einzige Eingabequelle lesen. Die Datei MUSS eine Zuordnung auf oberster Ebene sein mit den Kopffeldern `titel`, `untertitel`, `data`, `hinweis`, `kopf_name`, `seiten`, `neigung_stil` sowie der Liste `zeilen`. Ausschließlich `titel` und `zeilen` sind Pflichtfelder; alle übrigen Kopffelder MÜSSEN Vorgabewerte haben, die den Referenz-PDFs entsprechen (`data: "noir"`, `hinweis: "Not for real use"`, `kopf_name: "Betriebsstelle"`, `seiten: a4`, `neigung_stil: zacken`, `untertitel: ""`).

#### Scenario: Minimale gültige Datei

- **WHEN** eine YAML-Datei nur `titel` und eine `zeilen`-Liste mit einem Eintrag enthält
- **THEN** wird sie ohne Fehler gelesen und die fehlenden Kopffelder erhalten die dokumentierten Vorgabewerte

#### Scenario: Fehlendes Pflichtfeld

- **WHEN** `titel` oder `zeilen` fehlt
- **THEN** bricht der Generator mit einer Fehlermeldung ab, die den Namen des fehlenden Feldes nennt, und erzeugt keine Ausgabedatei

#### Scenario: Unbekanntes Feld

- **WHEN** die Datei ein Feld enthält, das weder Kopffeld noch bekanntes Zeilenfeld ist
- **THEN** bricht der Generator mit einer Fehlermeldung ab, die den unbekannten Feldnamen, die Zeilennummer in der YAML-Datei und die Liste der zulässigen Feldnamen nennt

### Requirement: Zeileneinträge bilden Tabellenzeilen eins zu eins ab

Jeder Eintrag der Liste `zeilen` SHALL genau eine Zeile im erzeugten PDF ergeben, in der angegebenen Reihenfolge. Ein leerer Eintrag SHALL eine vollständig leere Tabellenzeile erzeugen. Zeileneinträge dürfen die Felder `km`, `bf`, `punkt`, `v`, `invers`, `sym`, `hoehe` und `neig` enthalten; alle sind einzeln optional.

#### Scenario: Reihenfolge bleibt erhalten

- **WHEN** die Datei N Zeileneinträge enthält
- **THEN** hat das PDF N Tabellenzeilen in derselben Reihenfolge wie in der Datei

#### Scenario: Leerzeile

- **WHEN** ein Zeileneintrag leer ist (`- {}`)
- **THEN** wird eine Tabellenzeile mit Zeilenraster und Trennlinie, aber ohne jeden Text erzeugt

#### Scenario: Zeile ohne km-Angabe

- **WHEN** ein Zeileneintrag kein Feld `km` hat
- **THEN** bleibt die km-Zelle dieser Zeile leer, während die übrigen Felder normal dargestellt werden

### Requirement: Betriebsstellen und Streckenpunkte werden über getrennte Felder unterschieden

Das Feld `bf` SHALL einen Namen als Betriebsstelle kennzeichnen, das Feld `punkt` als Streckenpunkt. Ein Zeileneintrag DARF NICHT beide Felder gleichzeitig enthalten.

#### Scenario: Betriebsstelle

- **WHEN** ein Zeileneintrag `bf: "S-Feuerbach"` enthält
- **THEN** erscheint der Name in der Namensspalte in der fetten Schriftvariante

#### Scenario: Streckenpunkt

- **WHEN** ein Zeileneintrag `punkt: "Esig"` enthält
- **THEN** erscheint der Name in der Namensspalte in der normalen Schriftvariante

#### Scenario: Beide Felder gesetzt

- **WHEN** ein Zeileneintrag sowohl `bf` als auch `punkt` enthält
- **THEN** bricht der Generator mit einer Fehlermeldung ab, die den betroffenen Zeileneintrag benennt

### Requirement: Geschwindigkeitsangaben mit Zahl, Klammerform und Inversschalter

Das Feld `v` SHALL eine Geschwindigkeitsänderung an dieser Zeile beschreiben. Als Zahl angegeben ergibt es eine normale Darstellung; als Zeichenkette in runden Klammern (etwa `"(80)"`) die Klammerform. Das boolesche Feld `invers` SHALL die Inversdarstellung (weiße Schrift auf schwarzem Grund) schalten und ist nur zulässig, wenn `v` gesetzt ist. Ein `v`-Wert MUSS ein Vielfaches von 10 im Bereich 10 bis 200 km/h sein.

#### Scenario: Normale Geschwindigkeit

- **WHEN** ein Zeileneintrag `v: 100` enthält
- **THEN** erscheint `100` rechtsbündig in der Geschwindigkeitsspalte in schwarzer Schrift auf weißem Grund

#### Scenario: Geklammerte Geschwindigkeit

- **WHEN** ein Zeileneintrag `v: "(50)"` enthält
- **THEN** erscheint `(50)` rechtsbündig in schwarzer Schrift, und der Leiterbalken wird für den Wert 50 gesetzt

#### Scenario: Inverse Geschwindigkeit

- **WHEN** ein Zeileneintrag `v: 90` und `invers: true` enthält
- **THEN** erscheinen sowohl die Geschwindigkeitszelle als auch die km-Zelle dieser Zeile mit schwarzer Füllung und weißer Schrift

#### Scenario: Invers ohne Geschwindigkeit

- **WHEN** ein Zeileneintrag `invers: true` ohne `v` enthält
- **THEN** bricht der Generator mit einer Fehlermeldung ab, die den betroffenen Zeileneintrag benennt

#### Scenario: Unzulässiger Geschwindigkeitswert

- **WHEN** ein Zeileneintrag `v: 95` oder `v: 250` enthält
- **THEN** bricht der Generator mit einer Fehlermeldung ab, die den zulässigen Bereich und die Schrittweite nennt

### Requirement: Höhe, Neigung und Symbolspalte

Das Feld `hoehe` SHALL eine ganzzahlige Höhe in Metern aufnehmen und rechtsbündig am rechten Rand der Namensspalte mit angehängtem `m` ausgegeben werden. Das Feld `neig` SHALL die Werte `1` oder `2` annehmen und ein bzw. zwei Neigungszeichen in der Neigungsspalte erzeugen. Das Feld `sym` SHALL eines der Zeichen `¥`, `▽`, `←` oder `⊢` aufnehmen und in der Symbolspalte ausgeben.

Die Vermessung hat ergeben, dass `¥` in den Referenzen auf derselben x-Mitte (206.62) steht wie `▽ ← ⊢`, also in der Symbolspalte und nicht im Namensfeld. Es ist deshalb ein Symbol und kein Namensbestandteil.

#### Scenario: Höhenangabe

- **WHEN** ein Zeileneintrag `hoehe: 297` enthält
- **THEN** erscheint `297m` rechtsbündig am rechten Rand der Namensspalte in der kleinen normalen Schriftvariante

#### Scenario: Einfache und doppelte Neigung

- **WHEN** ein Zeileneintrag `neig: 1` bzw. `neig: 2` enthält
- **THEN** erscheint in der Neigungsspalte ein bzw. zwei Neigungszeichen, rechtsbündig

#### Scenario: Unzulässiger Neigungswert

- **WHEN** ein Zeileneintrag `neig: 3` enthält
- **THEN** bricht der Generator mit einer Fehlermeldung ab, die die zulässigen Werte `1` und `2` nennt

#### Scenario: Unzulässiges Symbol

- **WHEN** ein Zeileneintrag `sym` mit einem anderen Zeichen als `¥`, `▽`, `←` oder `⊢` enthält
- **THEN** bricht der Generator mit einer Fehlermeldung ab, die die zulässigen Zeichen aufzählt

### Requirement: Wahl des Neigungsstils

Das Kopffeld `neigung_stil` SHALL bestimmen, wie das Feld `neig` dargestellt wird: `zacken` erzeugt das Zackenband der FSN-Referenzen, `winkel` die Zeichen `⟨` bzw. `⟨⟨` der Referenzen DRA und SEM. Andere Werte MÜSSEN zurückgewiesen werden.

Beide Formen bezeichnen dieselbe Sache — die Neigung der freien Strecke —, sind aber in den Referenzen unterschiedlich gesetzt. `zacken` ist die Vorgabe, weil die gewählte Gestaltungsvariante den FSN-Plänen folgt.

#### Scenario: Zackenband als Vorgabe

- **WHEN** `neigung_stil` nicht angegeben ist und eine Zeile `neig: 1` führt
- **THEN** wird ein Zackenband gezeichnet und kein `⟨` gesetzt

#### Scenario: Winkelform

- **WHEN** `neigung_stil: winkel` gesetzt ist und eine Zeile `neig: 2` führt
- **THEN** erscheinen zwei `⟨` rechtsbündig in der Neigungsspalte

#### Scenario: Unzulässiger Stil

- **WHEN** `neigung_stil` einen anderen Wert als `zacken` oder `winkel` hat
- **THEN** bricht der Generator mit einer Fehlermeldung ab, die die zulässigen Werte nennt

### Requirement: Kilometrierung darf steigen oder fallen

Das Feld `km` SHALL eine Dezimalzahl mit einer Nachkommastelle aufnehmen. Der Generator DARF NICHT verlangen, dass die km-Werte monoton steigen, da Gegenrichtungspläne fallende und Streckenwechsel springende Kilometrierung haben. Weitere Nachkommastellen MÜSSEN als Fehler zurückgewiesen werden, da die Darstellung genau eine Nachkommastelle vorsieht.

#### Scenario: Fallende Kilometrierung

- **WHEN** aufeinanderfolgende Zeileneinträge `km: 116.1`, `km: 115.7`, `km: 114.9` enthalten
- **THEN** werden alle drei ohne Warnung übernommen und in dieser Reihenfolge ausgegeben

#### Scenario: Sprung in der Kilometrierung

- **WHEN** auf `km: 65.8` unmittelbar `km: 116.4` folgt
- **THEN** werden beide Werte ohne Warnung übernommen

#### Scenario: Zu viele Nachkommastellen

- **WHEN** ein Zeileneintrag `km: 12.345` enthält
- **THEN** bricht der Generator mit einer Fehlermeldung ab, die auf die eine zulässige Nachkommastelle hinweist

### Requirement: Kommentierte Leervorlage

Das Projekt SHALL eine Datei `vorlage.yaml` bereitstellen, die alle Kopffelder und je einen kommentierten Beispieleintrag für jeden Zeilentyp enthält (Betriebsstelle, Streckenpunkt, Geschwindigkeitswechsel normal, geklammert und invers, Höhe, Neigung, Symbol, Leerzeile). Die Datei MUSS ohne Änderung als gültige Eingabe verarbeitet werden können.

#### Scenario: Vorlage ist lauffähig

- **WHEN** `vorlage.yaml` unverändert an den Generator übergeben wird
- **THEN** entsteht ein PDF ohne Fehler oder Warnungen
