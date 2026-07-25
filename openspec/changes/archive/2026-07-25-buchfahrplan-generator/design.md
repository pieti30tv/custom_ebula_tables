## Context

Die vier Referenz-PDFs im Repository-Wurzelverzeichnis wurden vermessen. Ergebnis der Analyse:

| Datei | Producer | Seiten | Seitenmaß (pt) |
|---|---|---|---|
| `DRA Dresden-Coswig-Riesa.pdf` | Microsoft: Print To PDF | 2 | 595.32 × 841.92 (A4) |
| `FSN S1 Frankfurt-Wiesbaden.pdf` | Skia/PDF m138 (Chrome) | 1 | 595.92 × 907.92 |
| `FSN S8 Wiesbaden-Frankfurt.pdf` | Skia/PDF m138 (Chrome) | 1 | 595.92 × 1191.12 |
| `SEM WrNeustadt-Murzzuschlag.pdf` | Microsoft: Print To PDF | 2 | 595.32 × 841.92 (A4) |

Alle vier tragen den PDF-Titel `… – Tabulky Google` (tschechisch für „Google Tabellen"), Autoren `dejvk` bzw. `Noir Ceur`. Es handelt sich also um **gedruckte Google-Sheets-Tabellen**, nicht um ein spezialisiertes Werkzeug. Der Kopf trägt in allen vier Dateien die Zeilen `Data:` / `noir` und `Not for real use`.

Nur die beiden Chrome-Drucke haben extrahierbare Textobjekte; die beiden „Print To PDF"-Dateien enthalten Text als Vektorumrisse. Die maßgebliche Geometriequelle ist deshalb `FSN S1`. Deren Werte gelten für die anderen drei ebenfalls (gleiche Seitenbreite, gleicher Druckmaßstab; Abweichungen liegen unter 0.2 pt und sind Rundungsartefakte der Umrisswandlung).

### Abgeleiteter Druckmaßstab

Die im PDF gemessenen Schriftgrößen stehen im Verhältnis 12 : 11 : 10 : 8 : 5. Daraus folgt ein Druckmaßstab von **0.5683** (≈ 57 %, Google-Sheets-Druckskalierung) und ein Quell-Zeilenraster von 10.651 pt / 0.5683 = 18.75 pt = **25 px** — eine gängige Google-Sheets-Zeilenhöhe. Die Rekonstruktion des Maßstabs ist nur zur Erklärung dokumentiert; **gerendert wird direkt in den gemessenen PDF-Punkten**, nicht über einen Sheets-Umweg.

### Vermessenes Layout (PDF-Punkte, Referenz `FSN S1`)

**Vertikal**

| Element | Wert |
|---|---|
| Titelzeile (Arial Bold 6.25) | `x0 = 215.57`, `y0 = 55.69` |
| Untertitelzeile (Arial Bold 6.25) | `x0 = 215.57`, `y0 = 66.35` |
| `Data:` / Wert / `Not for real use` (Arial 5.68) | `x0 = 460.12` / `503.15`; `y0 = 56.21` / `66.86` |
| Trennlinie unter dem Kopfblock | `y = 74.98`, 0.85 pt, `#666666`, `x 49.80 → 544.90` |
| Spaltenkopfzeile (Arial Bold 4.54) | `y0 ≈ 79.5` |
| Tabellenoberkante | `y = 85.85`, **1.28 pt**, `#666666`, `x 49.80 → 544.90` |
| Zeilenraster | **10.651 pt** je Zeile |
| Zeilentrennlinie (nur unter der Namenszelle) | 0.43 pt, `#666666`, `x 213.90 → 356.60` |
| Tabellenunterkante | `y = 831.41`, 1.28 pt (bei 70 Zeilen: `85.85 + 70 × 10.651`) |

**Horizontal** — Spaltenkanten und deren Linien:

| x0 | x1 | Inhalt | rechte Kante |
|---|---|---|---|
| 49.80 | 92.88 | leer (linker Rand) | 0.85 pt `#666` |
| 92.88 | ~122.7 | **Geschwindigkeits-Leiter**, Rasterschritt 2.13 pt | — |
| 122.70 | 144.43 | **Vmax-Zahl**, rechtsbündig (Arial Bold 6.82) | 0.85 pt `#666` |
| 144.43 | 174.20 | **km**: ganze km Arial Bold 6.82 rechtsbündig, Dezimalstelle Arial 5.68 bei `x0 = 169.14` | — |
| 174.20 | 188.95 | leer (Grafikspalte) | 0.43 pt `#666` |
| 188.95 | 197.89 | leer | **1.28 pt** `#666` |
| 197.89 | 213.90 | **Symbolspalte** `▽ ← ⊢`, Text bei `x ≈ 205` | — |
| 213.90 | 356.60 | **Betriebsstelle / Streckenpunkt**, Text `x0 = 215.57`; **Höhe** rechtsbündig bis 356.60 (Arial 5.68) | — |
| 356.60 | 372.35 | **Neigung** `⟨` / `⟨⟨`, rechtsbündig | 0.85 pt `#666` |
| 372.35 | 415.38 | leer | 0.85 pt `#666` |
| 415.38 | 458.41 | leer | 0.85 pt `#666` |
| 458.41 | 544.90 | leer | — |

Alle senkrechten Linien laufen von `y = 86.48` bis `y = 830.77`; die 1.28-pt-Linie bei `x = 197.89` läuft geringfügig weiter (`85.21 → 832.05`).

**Spaltenköpfe** (Arial Bold 4.54): `Geschwindigkeit` zentriert über `92.88 → 144.43`; `km` zentriert über `144.43 → 188.95`; `Betriebsstelle` linksbündig bei `x = 215.57`; bei DRA zusätzlich `Höhe` rechtsbündig bei ≈ 356.60.

### Geschwindigkeits-Leiter

Der graue Balken (`#999999`, Breite 2.56 pt) markiert die aktuell zulässige Geschwindigkeit; seine x-Position kodiert den Wert **linear in 10-km/h-Schritten**:

```
x0(v) = 92.88 + (v − 40) / 10 × 2.13
```

Bestätigt an gemessenen Balken in `FSN S1`: 40 → 92.88 · 80 → 101.40 · 90 → 103.53 · 100 → 105.66 · 110 → 107.79 · 120 → 109.92 · 140 → 114.18 · 160 → 118.44. `FSN S8` und `SEM` liefern zusätzlich 60 → 97.14/97.32, 70 → 99.48, 130 → 112.05.

Der Balken läuft senkrecht ununterbrochen von der Zeile des Geschwindigkeitswechsels bis zur Zeile des nächsten Wechsels durch (gemessene Balken überlappen sich am Stoß um 0.42 pt = eine Linienstärke).

### Zellvarianten (aus den Referenzen belegt)

| Variante | Darstellung | Bedeutung (Ril 408) |
|---|---|---|
| Vmax normal | schwarz auf weiß, Kastenrahmen 0.43 pt über `x 93.3 → 144.0` | signalisierte / reguläre Höchstgeschwindigkeit |
| Vmax invers | weiß auf schwarz; Füllung `x 122.70 → 138.00`, Höhe 11.08 pt; die zugehörige **km-Zelle** wird ebenfalls schwarz gefüllt (`x 144.43 → 174.20`) | nicht signalisierte Geschwindigkeitsermäßigung; wirksam, sobald die Zugspitze den Punkt erreicht |
| Vmax geklammert `(50)` | schwarz auf weiß, in Klammern; zwei Leiterbalken gleichzeitig sichtbar | eingeschränkte Gültigkeit (z. B. nur bestimmte Zuggattungen) |
| Name fett | Arial Bold 6.25 | Betriebsstelle (Bf, Bft, Hp, Abzw, Üst, Awanst) |
| Name normal | Arial 6.25 | Streckenpunkt (Zsig, Esig, Asig, Bksig, Sbk, Bü, Tunnel, Viadukt) |

### Sonderzeichen

| Zeichen | Codepoint | Font in der Referenz | Größe | Spalte |
|---|---|---|---|---|
| `¥` | U+00A5 | Arial Bold | 6.82 | Name |
| `▽` | U+25BD | Cambria Math | 6.82 | Symbol |
| `←` | U+2190 | Arial Bold | 6.82 | Symbol |
| `⊢` | U+22A2 | Cambria Math | 6.82 | Symbol |
| `⟨` | — (in DRA/SEM als Vektor) | Cambria Math | 6.82 | Neigung |

`⟨` einfach bzw. `⟨⟨` doppelt steht für die Neigung der freien Strecke; in `SEM` verdichtet sich das Zeichen im Semmering-Anstieg von `⟨` auf `⟨⟨`. Über viele aufeinanderfolgende Zeilen entsteht dadurch das Zickzack-Band, das in `FSN S1` neben dem Frankfurter Tiefbahnhof sichtbar ist.

## Goals / Non-Goals

**Goals:**

- Ein PDF erzeugen, das neben die Referenz-PDFs gelegt keinen sichtbaren Unterschied zeigt — nachgewiesen durch einen automatisierten Pixelvergleich, nicht durch Augenmaß.
- Eingabe als eine einzige, von Hand pflegbare YAML-Datei; keine Layoutarbeit durch den Nutzer.
- Geschwindigkeits-Leiter, Zeilenraster und Seitenumbruch vollständig automatisch.
- Alle in den Referenzen vorkommenden Darstellungsvarianten abbildbar (siehe Tabelle oben).
- Ausgabe deterministisch und plattformunabhängig — gleiche Eingabe ergibt byteweise dasselbe PDF.

**Non-Goals:**

- Keine Nachbildung der ebuLa-Bildschirmdarstellung im Fahrzeug (die läuft von unten nach oben); dies ist der gedruckte Buchfahrplan.
- Keine Zeitberechnung (Fahrzeiten, Ankunft, Abfahrt). Die drei rechten Spalten bleiben leer wie in den Referenzen — sie sind zum handschriftlichen Eintragen gedacht.
- Kein Import aus TSW-Streckendateien; die Daten trägt der Nutzer ein.
- Keine GUI, kein Editor. CLI genügt.
- Keine Streckendaten der Frankenbahn als Teil dieser Änderung — die `frankenbahn.yaml` wird als Gerüst mit Kopfdaten und Beispielzeilen angelegt und vom Nutzer gefüllt.

## Decisions

### D1 — Renderer: PyMuPDF statt ReportLab, Chrome-HTML oder Typst

**Gewählt: PyMuPDF (`fitz`).**

Rationale: PyMuPDF liest bereits die Referenz-PDFs für die Vermessung und den Pixelvergleich — derselbe Baustein rendert und verifiziert, ohne zweite Abhängigkeit. Es zeichnet direkt in absoluten PDF-Punkten, was exakt der vermessenen Geometrie entspricht, und bettet Fonts ein.

Alternativen:
- *ReportLab*: gleichwertig beim Zeichnen, bringt aber keinen Vergleichsteil mit; zwei Bibliotheken statt einer.
- *HTML + Chrome-Druck* (der Weg der FSN-Referenzen): Ausgabe hängt von Chrome-Version und installierten Fonts ab, damit nicht deterministisch; braucht zusätzlich einen Headless-Browser im Container.
- *Typst / LaTeX*: sehr gute Typografie, aber die Geschwindigkeits-Leiter erfordert absolute Positionierung, die man am Satzsystem vorbei erzwingen müsste — kein Vorteil gegenüber direktem Zeichnen.

### D2 — Eingabeformat: YAML mit flacher Zeilenliste

**Gewählt: YAML, eine Liste `zeilen`, ein Eintrag pro Tabellenzeile.**

Rationale: Der Buchfahrplan *ist* eine Zeilenliste; die 1:1-Abbildung Eingabezeile → Ausgabezeile macht Korrekturen trivial lokalisierbar. YAML erlaubt Kommentare (CSV nicht) und ist ohne Werkzeug in jedem Editor lesbar. Optionale Felder bleiben weg, wo sie nicht gebraucht werden.

Skizze:

```yaml
titel: "Stuttgart Hbf - Heilbronn Hbf"
untertitel: "ü Ludwigsburg, Bietigheim (KBS 780)"
data: "noir"
hinweis: "Not for real use"
kopf_name: "Betriebsstelle"     # oder "Streckenpunkte"
seiten: a4                       # oder: einzelseite

zeilen:
  - km: 0.0    bf: "Stuttgart Hbf"        v: 60
  - km: 0.4    punkt: "Zsig"              sym: "▽"
  - km: 1.2    punkt: "¥"
  - km: 4.3    bf: "S-Feuerbach"   hoehe: 297   v: 100   invers: true
  - km: 9.1    punkt: "Esig"              neig: 1
  - km: 12.7   bf: "Kornwestheim Pbf"     v: "(80)"
  - {}                                     # Leerzeile
```

Konventionen: `bf:` setzt den Namen fett (Betriebsstelle), `punkt:` normal (Streckenpunkt) — dadurch braucht es kein separates `typ:`-Feld. `v:` als Zahl ergibt eine normale Vmax; als String `"(80)"` die geklammerte Variante; `invers: true` schaltet auf weiß-auf-schwarz. `neig: 1` bzw. `2` erzeugt `⟨` bzw. `⟨⟨`. Fehlt `km`, bleibt die km-Zelle leer.

Alternative *ein `typ:`-Feld mit Enum*: expliziter, aber pro Zeile ein Feld mehr bei 500+ Zeilen. Alternative *CSV*: keine Kommentare, keine Verschachtelung für den Kopfblock.

### D3 — Geometrie als benannte Konstanten in einem Layout-Modul

**Gewählt: ein Modul `bfp/layout.py`, das ausschließlich die vermessenen Zahlen als benannte Konstanten enthält; kein Rendering-Code darin.**

Rationale: Die Zahlen aus der Vermessung sind der eigentliche Wert dieser Änderung. Isoliert in einem Modul sind sie überprüfbar, referenzierbar und beim Nachjustieren nach einem Pixeldiff an genau einer Stelle änderbar. Kein Verstreuen von Magic Numbers über den Zeichencode.

### D4 — Fonts: Liberation Sans + Fallback für Sonderzeichen, eingebettet

**Gewählt: metrisch mit Arial identisches Liberation Sans (regular/bold) als Basisschrift, plus eine Fallback-Schrift für `▽ ⊢ ⟨`.**

Rationale: Arial ist im Debian-Container nicht lizenzfrei vorhanden. Liberation Sans hat identische Glyphenbreiten, wodurch Zeilenlängen und Rechtsbündigkeit auf den Punkt stimmen. Die vier Sonderzeichen stammen in den Referenzen aus Cambria Math (ebenfalls nicht frei); als Ersatz kommen DejaVu Sans oder eine der PyMuPDF-Basisschriften in Frage. Welches Zeichen aus welcher Schrift optisch trifft, wird beim Pixelvergleich entschieden — die Auswahl ist eine offene Frage (siehe unten), keine Vorabfestlegung.

Fonts werden ins PDF eingebettet, damit das Ergebnis überall gleich aussieht.

### D5 — Seitenumbruch: A4 mit wiederholtem Kopf als Standard

**Gewählt: Standard A4 mehrseitig; `seiten: einzelseite` erzeugt stattdessen eine einzige Seite passender Höhe.**

Rationale: DRA und SEM sind mehrseitig A4 mit auf jeder Seite wiederholtem Kopf- und Spaltenkopfblock; FSN S1/S8 sind einseitig mit variabler Seitenhöhe. Beide Muster kommen in den Referenzen vor, beide sind sinnvoll (A4 zum Ausdrucken, Einzelseite zum Scrollen am zweiten Monitor). Die Zeilenzahl je A4-Seite ergibt sich aus `(831.41 − 85.85) / 10.651 = 70` Zeilen.

### D6 — Verifikation: Pixelvergleich gegen ein nachgebautes Referenzblatt

**Gewählt: eine `tests/fixtures/fsn_s1.yaml`, die den Inhalt von `FSN S1 Frankfurt-Wiesbaden.pdf` nachbildet; der Test rendert sie und vergleicht das Rasterbild mit dem Original.**

Rationale: „Kein Unterschied merkbar" ist nur haltbar, wenn es gemessen wird. Beide PDFs werden bei 300 dpi gerastert und pro Pixel verglichen; der Test meldet Anteil abweichender Pixel und maximale Abweichung und schreibt bei Fehlschlag ein Differenzbild. `FSN S1` ist die richtige Referenz, weil es die einzige mit extrahierbarem Text ist — jede Abweichung lässt sich auf ein konkretes Element zurückführen.

Toleranz: Antialiasing an Kanten und die andere Basisschrift verhindern Bit-Gleichheit. Der Schwellwert wird beim ersten grünen Durchlauf festgelegt und im Test dokumentiert, statt vorab geraten; die Diagnose beim Nachjustieren führt über das Differenzbild, nicht über die Zahl.

## Risks / Trade-offs

- **Liberation Sans ist metrisch, nicht optisch identisch mit Arial** → Zeichenbreiten und damit Umbrüche/Rechtsbündigkeit stimmen; die Glyphenform weicht minimal ab. Mitigation: Falls der Pixeldiff das sichtbar macht, kann der Nutzer Arial aus einer Windows-Installation ablegen; der Generator nimmt eine per `--font` angegebene Datei bevorzugt.
- **Cambria Math für `▽ ⊢ ⟨` nicht frei verfügbar** → Ersatzglyphen können in Strichstärke oder Größe abweichen. Mitigation: die vier Zeichen werden ersatzweise als Vektorpfade gezeichnet, falls keine Ersatzschrift trifft; es sind nur vier Formen.
- **Die Bedeutung einzelner Referenz-Konventionen ist erschlossen, nicht dokumentiert** — insbesondere, warum in `FSN S1` auch *Erhöhungen* (80→90, 90→100) invers gesetzt sind, obwohl Ril 408 die Inversdarstellung der nicht signalisierten *Ermäßigung* zuordnet. Mitigation: der Generator schreibt nichts vor — `invers:` ist ein Schalter, den der Nutzer nach eigener Konvention setzt. Die Semantik wird im README dokumentiert, nicht erzwungen.
- **Die Referenz-Fixture muss von Hand abgetippt werden** (~70 Zeilen aus `FSN S1`) → Aufwand und Tippfehlerrisiko. Mitigation: die Zeilen lassen sich aus dem Textlayer von `FSN S1` per Skript extrahieren, da km, Namen und Geschwindigkeiten dort mit Koordinaten vorliegen. Das ist ein einmaliges Hilfsskript, kein Teil des Generators.
- **Pixelgleichheit gegen ein Chrome-erzeugtes PDF ist ein hoher Anspruch** → möglicherweise bleibt eine Restabweichung an Kanten. Mitigation: der Test bewertet den Anteil abweichender Pixel, nicht Bit-Gleichheit; ergänzend prüfen strukturelle Tests die Geometrie (Linienpositionen, Balken-x, Spaltenkanten) direkt gegen die Sollwerte aus `layout.py` — die sind exakt erfüllbar.
- **Google-Sheets-Herkunft könnte zu weiteren, in den vier Referenzen nicht vorkommenden Varianten führen** (andere Ersteller, andere Konventionen) → der Generator deckt ab, was belegt ist. Neue Varianten sind später additiv ergänzbar, weil das Layout in Konstanten liegt.

## Open Questions

1. ~~**Ersatzschrift für `▽ ⊢ ⟨ ¥`**~~ — **geschlossen.** Grundschrift ist **Arimo** (Apache 2.0, die Google-Fonts-Ausgabe von Liberation Sans): metrisch mit Arial identisch, gemessen 0.12 pt Abweichung auf einer 105 pt langen Zeile. Es liefert auch `¥` und `←`, die in der Referenz aus Arial Bold stammen. `▽`, `⊢` und `⟨` kommen aus **DejaVu Sans** — dieselbe Aufteilung wie in der Referenz, wo sie aus Cambria Math stammen. Vektorpfade waren nicht nötig. Das **Zackenband** wird dagegen als Vektorzug gezeichnet, nicht als Schrift: die Referenz setzt es aus gedrehten Lucida-Sans-Unicode-Zeichen, die nicht frei verfügbar sind, und der Vektorzug lässt sich exakt auf die gemessene Geometrie einstellen.
2. ~~**Grenzen der Geschwindigkeits-Leiter**~~ — **geschlossen.** Zugelassen sind 10 bis 200 km/h. Nach unten bleibt der Balken sichtbar, weil die Spalte links von `TEMPO_LINKS` leer ist. Nach oben berührt die rechte Balkenkante ab **170 km/h** die Zahlenzelle bei `x = 122.70`; ab dort gibt der Generator eine Warnung aus und zeichnet weiter. 160 km/h ist der letzte Wert ohne Warnung — für die Frankenbahn (Vmax 160) also unkritisch.
3. **Streckendaten Frankenbahn** — offen. km-Angaben, Signalstandorte, Geschwindigkeiten, Höhen und Neigungen für Stuttgart – Heilbronn liegen nicht vor. Diese Änderung liefert das Werkzeug und ein Gerüst (`frankenbahn.yaml` mit Kopfdaten und den Betriebsstellen der KBS 780, km-Werte als Platzhalter); die Datenbeschaffung ist eine eigene, spätere Aufgabe. Quellen sind in der `README.md` notiert.

## Was die Umsetzung gegenüber diesem Entwurf geändert hat

Beim Vermessen gegen die Referenz kamen fünf Punkte heraus, die der Entwurf falsch oder gar nicht hatte. Die Spezifikationen sind entsprechend nachgezogen.

1. **`¥` ist ein Symbol, kein Namensbestandteil.** Der Entwurf führte es in der Tabelle der Sonderzeichen unter „Spalte: Name". Die Textextraktion zeigt es bei x 204.73–208.52, also auf derselben Mitte wie `▽ ← ⊢` — in der Symbolspalte. Es gehört damit in das Feld `sym`.
2. **Die Neigung hat zwei Darstellungsformen.** Der Entwurf kannte nur `⟨` / `⟨⟨`. Diese Form verwenden nur DRA und SEM; FSN S1/S8 setzen stattdessen ein Zackenband. Da die gewählte Gestaltungsvariante den FSN-Plänen folgt, ist das Zackenband die Vorgabe; das neue Kopffeld `neigung_stil` schaltet um.
3. **Linienfarbe hängt nicht an der Strichstärke.** Der Entwurf ging von einem einheitlichen Grau 0.4 aus. Gemessen: Spaltenkanten 0.4, **Zeilentrennlinie 0.8**, **Tempo-Kastenlinie schwarz**. Zeilentrennlinie und Tempo-Kastenlinie sind beide 0.426 pt stark, aber verschieden gefärbt. Dieser eine Fehler machte zwei Drittel der anfänglichen Pixelabweichung aus.
4. **Der Höhenkopf ist bedingt.** Er erscheint nur, wenn der Plan Höhen führt — sonst stünde in einem FSN-Plan eine Beschriftung, die die Referenz nicht hat.
5. **Zeilenhöhe braucht mehr Stellen.** 10.651 summiert sich über 70 Zeilen auf 0.01 pt Fehler und verfehlt damit die Seitenhöhe. Richtig ist 10.650857 = (831.41 − 85.85) / 70.

Ausserdem: Der Vergleich binarisiert die Raster vor dem Zählen, statt Kanalabweichungen zu summieren — sonst zählt jede Kantenglättung als Unterschied, und die Schleife über neun Millionen Pixel wäre zu langsam für einen Test.

## Erreichte Genauigkeit

Der Pixelvergleich gegen `FSN S1` ergibt **0.24 % abweichende Pixel** (22440 von 9393189 bei 300 dpi).

Exakt gleich sind, direkt gegen die Vektorobjekte der Referenz geprüft: alle sieben senkrechten Linien nach Position, Strichstärke und Farbe; alle waagerechten Linien; alle 17 Leiterbalken; alle sechs Inversfüllungen; die Seitenmasse; und die Textpositionen auf 0.03 pt.

Die Restabweichung ist die Glyphenform von Arimo gegenüber Arial — sichtbar als Haarlinie an Buchstabenrändern, am deutlichsten bei der Ziffer 1 — sowie die Enden der Zackenbänder, die der Generator am Zeilenraster ausrichtet.

Ein Gegentest mit der in der Referenz eingebetteten Arial-Untermenge war nicht aussagekräftig: die extrahierte Untermenge enthält nur 29 Glyphen ohne brauchbare Unicode-Zuordnung, sodass PyMuPDF auf eine Ersatzschrift zurückfällt.
