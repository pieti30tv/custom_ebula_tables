## 1. Projektgerüst

- [x] 1.1 `pyproject.toml` anlegen mit Python 3.12, Abhängigkeiten `PyMuPDF`, `PyYAML`, `pytest`; projektlokales venv via `uv` einrichten und in `.gitignore` aufnehmen
- [x] 1.2 Paketstruktur `bfp/` anlegen: `__init__.py`, `layout.py`, `daten.py`, `render.py`, `vergleich.py`, `cli.py`
- [x] 1.3 `.gitignore` um `*.pdf`-Ausgaben, `.venv/`, `__pycache__/` und das Diagnoseverzeichnis ergänzen — die vier Referenz-PDFs im Wurzelverzeichnis dabei ausdrücklich behalten
- [x] 1.4 Schriften bereitstellen: Liberation Sans regular/bold ins Paket legen oder Bezugspfad festlegen, Lizenzhinweis in `README.md` aufnehmen

## 2. Layoutkonstanten

- [x] 2.1 `bfp/layout.py` mit allen Spaltenkanten aus `design.md` füllen (49.80 / 92.88 / 122.70 / 144.43 / 174.20 / 188.95 / 197.89 / 213.90 / 215.57 / 356.60 / 372.35 / 415.38 / 458.41 / 544.90)
- [x] 2.2 Zeilenraster, Tabellenober- und -unterkante, senkrechte Linienausdehnung sowie Linienstärken (0.43 / 0.85 / 1.28) und Graufarben (0.4 Linien, 0.6 Balken) ergänzen
- [x] 2.3 Kopfblockpositionen (Titel 215.57/55.69, Untertitel 66.35, `Data:` 460.12/56.21, Wert 503.15, Hinweis 66.86, Trennlinie y 74.98) und Spaltenkopfzeile ergänzen
- [x] 2.4 Schriftgrößen 6.82 / 6.25 / 5.68 / 4.54 als benannte Konstanten ergänzen
- [x] 2.5 Leiterformel `x0(v) = 92.88 + (v − 40)/10 × 2.13`, Balkenbreite 2.56 und Stoßüberlappung 0.42 ergänzen
- [x] 2.6 Test schreiben, der die Leiterformel gegen die neun gemessenen Referenzwerte (40/60/70/80/90/100/110/120/130/140/160) prüft

## 3. Datenformat und Validierung

- [x] 3.1 `bfp/daten.py`: YAML lesen, Kopffelder mit Vorgabewerten (`data: "noir"`, `hinweis: "Not for real use"`, `kopf_name: "Betriebsstelle"`, `seiten: a4`) auflösen
- [x] 3.2 Zeileneinträge in eine interne Zeilenstruktur überführen; leerer Eintrag ergibt Leerzeile
- [x] 3.3 Validierung: Pflichtfelder, unbekannte Feldnamen mit YAML-Zeilennummer, `bf` und `punkt` nicht gleichzeitig, `invers` nur mit `v`
- [x] 3.4 Validierung der Wertebereiche: `v` Vielfaches von 10 zwischen 10 und 200 oder Klammerform, `neig` nur 1 oder 2, `sym` nur `▽ ← ⊢`, `km` mit höchstens einer Nachkommastelle
- [x] 3.5 Sicherstellen, dass steigende, fallende und springende Kilometrierung ohne Warnung akzeptiert wird
- [x] 3.6 Tests für jedes Fehlerszenario aus `specs/fahrplan-datenformat/spec.md`

## 4. Rendering

- [x] 4.1 `bfp/render.py`: Seitengerüst zeichnen — Kopfblock, Kopftrennlinie, Spaltenkopfzeile, Tabellenober- und -unterkante, senkrechte Rasterlinien
- [x] 4.2 Zeilenschleife: Zeilentrennlinie 0.43 pt nur über x 213.90 bis 356.60 je Zeile
- [x] 4.3 km-Zelle: ganzer Teil fett 6.82 rechtsbündig, Nachkommastelle normal 5.68 bei x 169.14 auf gemeinsamer Grundlinie
- [x] 4.4 Namenszelle: `bf` fett, `punkt` normal, jeweils 6.25 ab x 215.57; Höhe rechtsbündig bis 356.60 in 5.68 mit angehängtem `m`
- [x] 4.5 Symbolspalte und Neigungsspalte zeichnen
- [x] 4.6 Geschwindigkeitszelle normal: Zahl rechtsbündig fett 6.82, Begrenzungslinien 0.43 pt über x 93.30 bis 144.00
- [x] 4.7 Geschwindigkeitszelle invers: Flächen x 122.70–138.00 und x 144.43–174.20 schwarz füllen (Höhe 11.08), Schrift weiß
- [x] 4.8 Leiterbalken: aus den Wechselzeilen Abschnitte bilden, je Abschnitt einen durchgehenden Balken mit 0.42 pt Stoßüberlappung zeichnen, letzter Abschnitt bis zur Tabellenunterkante
- [x] 4.9 Warnung ausgeben, wenn ein Balken x = 122.70 erreicht oder überschreitet; Ausgabe trotzdem erzeugen
- [x] 4.10 Seitenumbruch im A4-Modus mit wiederholtem Kopf- und Spaltenkopfblock; Balken über Seitengrenzen hinweg auf beiden Seiten zeichnen; letzte Seite unmittelbar unter der letzten Zeile abschließen
- [x] 4.11 Einzelseitenmodus mit aus der Zeilenzahl berechneter Seitenhöhe
- [x] 4.12 Schriften einbetten; Option für eine vom Nutzer angegebene Arial-Datei vorsehen
- [x] 4.13 Ausgabe deterministisch machen: Zeitstempel und veränderliche Metadaten entfernen oder festsetzen; Test auf byteweise Gleichheit bei zweimaligem Rendern

## 5. Sonderzeichen

- [x] 5.1 Kandidaten für `▽ ⊢ ⟨` prüfen (DejaVu Sans, PyMuPDF-Basisschriften) und die optisch nächste Variante gegen die Referenzausschnitte auswählen — offene Frage 1 aus `design.md` damit schließen
- [x] 5.2 Falls keine Schrift trifft: die betroffenen Zeichen als Vektorpfade zeichnen
- [x] 5.3 Test, der für `¥ ▽ ← ⊢ ⟨` gesetzte Pixel in der jeweiligen Zelle nachweist und Ersatzglyphen ausschließt

## 6. Kommandozeile

- [x] 6.1 `bfp/cli.py`: Eingabepfad als Argument, Ausgabeoption, Schriftoption; ohne Ausgabeoption Pfad aus dem Eingabenamen ableiten
- [x] 6.2 Erfolgsmeldung mit Ausgabepfad, Seiten- und Zeilenzahl; Rückgabewert 0
- [x] 6.3 Fehlerbehandlung: Meldung auf die Fehlerausgabe, keine Datei anlegen, Rückgabewert ungleich 0
- [x] 6.4 Vergleichsmodus als Unterbefehl mit zwei PDF-Pfaden; Fehler bei unterschiedlicher Seitenzahl
- [x] 6.5 Tests für alle CLI-Szenarien aus `specs/fahrplan-rendering/spec.md`

## 7. Verifikation gegen die Referenz

- [x] 7.1 Hilfsskript schreiben, das aus dem Textlayer von `FSN S1 Frankfurt-Wiesbaden.pdf` km, Namen, Geschwindigkeiten, Symbole und Balkenpositionen extrahiert — als einmalige Hilfe, nicht Teil des Generators
- [x] 7.2 `tests/fixtures/fsn_s1.yaml` aus dem Extrakt erstellen und gegen das gerenderte Original von Hand gegenprüfen
- [x] 7.3 `bfp/vergleich.py`: beide PDFs bei 300 dpi rastern, pixelweise vergleichen, Anteil abweichender Pixel und größte Kanalabweichung ermitteln
- [x] 7.4 Differenzbild in ein Diagnoseverzeichnis schreiben, wenn der Schwellwert überschritten wird; Pfad in der Fehlermeldung nennen
- [x] 7.5 Strukturtest: Linienpositionen, Strichstärken, Farben und Balken-x aus dem erzeugten PDF auslesen und exakt gegen `layout.py` prüfen (ohne Rastertoleranz)
- [x] 7.6 Pixelvergleichstest grün bekommen; dabei Layoutkonstanten nachjustieren, wo das Differenzbild Abweichungen zeigt
- [x] 7.7 Schwellwert auf den gemessenen Istwert festlegen und im Test mit Ursache der Restabweichung kommentieren
- [x] 7.8 Zusätzlich einen Sichtvergleich für `DRA` (Modus A4, zweiseitig, Spaltenkopf `Streckenpunkte`, Höhenspalte) durchführen, um den Mehrseitenpfad zu bestätigen

## 8. Vorlagen und Dokumentation

- [x] 8.1 `vorlage.yaml` mit allen Kopffeldern und je einem kommentierten Beispiel für Betriebsstelle, Streckenpunkt, Geschwindigkeit normal/geklammert/invers, Höhe, Neigung, Symbol und Leerzeile; Test, dass sie unverändert fehlerfrei rendert
- [x] 8.2 `frankenbahn.yaml` als Gerüst anlegen: Kopfdaten Stuttgart Hbf – Heilbronn Hbf gesetzt, Zeilenliste mit den bekannten Endpunkten und einem Kommentar zum weiteren Ausfüllen
- [x] 8.3 `README.md`: Aufruf, Feldreferenz, Bedeutung der Darstellungsvarianten nach Ril 408 (invers, Klammerform, Neigungszeichen, Symbole) mit dem Hinweis, dass der Generator die Semantik nicht erzwingt
- [x] 8.4 In der `README.md` festhalten, woher die Layoutwerte stammen und wie sie bei Bedarf neu vermessen werden
- [x] 8.5 Offene Frage 2 aus `design.md` schließen: untere und obere Grenze der Leiter festlegen und dokumentieren
- [x] 8.6 Quellen für die Frankenbahn-Streckendaten in der `README.md` notieren (TSW-Streckenkarte, OpenRailwayMap, DB-Infrastrukturregister) — Datenbeschaffung selbst bleibt außerhalb dieser Änderung
