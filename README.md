# Buchfahrplan-Generator

Erzeugt ebuLa-ähnliche Buchfahrpläne für Train Sim World aus einer YAML-Datei.
Die Ausgabe ist den Community-Plänen nachgebaut (DRA Dresden–Riesa,
FSN S1/S8 Frankfurt–Wiesbaden, SEM Wr. Neustadt–Mürzzuschlag).

## Ordner

```
plaene/       eigene Fahrpläne — hier wird gearbeitet
                frankenbahn.yaml   Gerüst Stuttgart – Heilbronn
                vorlage.yaml       kommentierte Feldreferenz
                *.pdf              erzeugt

referenzen/   Community-Pläne als Stilvorlage, nur zum Anschauen
                DRA Dresden-Coswig-Riesa.pdf
                FSN S8 Wiesbaden-Frankfurt.pdf
                SEM WrNeustadt-Murzzuschlag.pdf

vergleich/    Mess- und Nachweisgrundlage
                FSN S1 Frankfurt-Wiesbaden.pdf   Original
                nachbau_fsn_s1.pdf               erzeugt
                diff/                            Differenzbilder

bfp/          Generator (layout · daten · render · vergleich · cli)
tests/        Tests, inkl. tests/fixtures/fsn_s1.yaml
tools/        einmalige Hilfsskripte
```

`FSN S1` liegt bewusst nicht bei den Stilvorlagen: es ist das einzige
Referenz-PDF mit auswertbarer Textebene und dient deshalb als Messgrundlage.
Alle Layoutwerte stammen daraus, und der Pixelvergleich läuft dagegen.

## Aufruf

```bash
uv venv && uv pip install -e . --group dev

.venv/bin/python -m bfp.cli plaene/frankenbahn.yaml   # -> plaene/frankenbahn.pdf
.venv/bin/python -m bfp.cli plaene/vorlage.yaml
```

Ohne Dateiargument fragt der Generator nach der Datei. Er sucht dazu rekursiv
in `plaene/` und zeigt die Funde als Menü, das sich mit den Pfeiltasten
bedienen lässt. Unter jedem Eintrag steht gedimmt der Titel aus der Datei:

```
$ .venv/bin/python -m bfp.cli

Welche Fahrplandatei soll gebaut werden?

  1. plaene/Beispiele/test.yaml
     New York Penn - New Exmouth
❯ 2. plaene/frankenbahn.yaml
     Stuttgart Hbf - Heilbronn Hbf
  3. plaene/vorlage.yaml
     Beispiel Hbf - Muster Hbf
  4. Eigenen Pfad eingeben…

Enter wählt · ↑/↓ navigiert · Esc bricht ab
```

| Taste | Wirkung |
|---|---|
| `↑` `↓` | Markierung bewegen, läuft an den Enden um |
| `Pos1` `Ende` | zum ersten bzw. letzten Eintrag |
| `1`…`9` | Eintrag unmittelbar auswählen |
| `Enter` | markierten Eintrag auswählen |
| `Esc`, `Strg-C` | abbrechen |

**Eigener Pfad:** Auf den letzten Eintrag navigieren und einfach losschreiben —
der Platzhalter wird durch das Getippte ersetzt, `Enter` bestätigt. Ein
gesonderter Schritt ist nicht nötig.

```
❯ 4. plaene/Nebenstrecken/murgtal.yaml▏
```

Die Rücktaste löscht, `Strg-C` bricht ab. Auf diesem Eintrag werden Ziffern
getippt statt zu springen, damit Pfade mit Zahlen eingebbar sind. Zeigt der
Pfad ins Leere, wird das gemeldet und das Menü erneut angeboten — das
Getippte bleibt dabei stehen.

Bei mehr Einträgen, als ins Terminal passen, scrollt die Liste mit und zeigt
an, wie viele oben und unten verborgen sind.

Der Ausgabepfad wird nicht abgefragt, sondern wie sonst aus dem Eingabepfad
abgeleitet; `-o` funktioniert unverändert.

Gefragt wird nur, wenn die Eingabe an einem Terminal hängt. Aus einem Skript
oder einer Pipeline heraus bricht der Aufruf stattdessen mit einer
Fehlermeldung ab — so hängt sich nichts auf, wo niemand antworten kann.

**Rückfall:** Lässt sich das Terminal nicht in den Rohmodus schalten — etwa
unter `TERM=dumb` oder in einer eingeschränkten Konsole —, greift statt des
Menüs eine schlichte Zahleneingabe, bei der man die Nummer oder einen Pfad
tippt. Der Generator bleibt damit überall bedienbar.

**Farbe** wird unterdrückt, wenn `NO_COLOR` gesetzt ist, `TERM` den Wert `dumb`
hat oder die Ausgabe nicht an einem Terminal hängt. Der markierte Eintrag ist
dann am Caret `❯` erkennbar.

Der Windows-Pfad der Tastenabfrage ist vorhanden, aber nicht selbst geprüft;
schlägt er fehl, greift der Rückfall.

Nachbau gegen das Original prüfen:

```bash
.venv/bin/python -m bfp.cli tests/fixtures/fsn_s1.yaml -o vergleich/nachbau_fsn_s1.pdf
.venv/bin/python -m bfp.cli vergleichen \
    vergleich/nachbau_fsn_s1.pdf \
    "vergleich/FSN S1 Frankfurt-Wiesbaden.pdf" \
    --diagnose vergleich/diff
```

Mit eigener Arial-Datei statt der mitgelieferten Ersatzschrift:

```bash
.venv/bin/python -m bfp.cli plaene/plan.yaml --font arial.ttf --font-fett arialbd.ttf
```

## Datei aufbauen

`plaene/vorlage.yaml` enthält jedes Feld einmal kommentiert und ist unverändert
lauffähig. Kurzfassung:

| Kopffeld | Vorgabe | Bedeutung |
|---|---|---|
| `titel` | — | Pflicht. Erste Kopfzeile |
| `untertitel` | leer | Zweite Kopfzeile, meist Laufweg |
| `data` | `noir` | Wert rechts oben neben `Data:` |
| `hinweis` | `Not for real use` | Zeile darunter |
| `kopf_name` | `Betriebsstelle` | Überschrift der Namensspalte (`Streckenpunkte` bei DRA) |
| `seiten` | `a4` | `a4` mehrseitig, 70 Zeilen je Seite · `einzelseite` eine Seite passender Höhe |
| `neigung_stil` | `zacken` | `zacken` wie FSN S1/S8 · `winkel` (⟨ / ⟨⟨) wie DRA/SEM |

Ein Eintrag unter `zeilen` ergibt genau eine Tabellenzeile:

| Feld | Bedeutung |
|---|---|
| `km` | Kilometrierung, genau eine Nachkommastelle. Darf steigen, fallen, springen |
| `bf` | Name **fett** — Betriebsstelle (Bf, Bft, Hp, Abzw, Üst, Awanst) |
| `punkt` | Name normal — Streckenpunkt (Zsig, Esig, Asig, Bksig, Sbk, Bü, Tunnel) |
| `v` | Geschwindigkeitswechsel; Vielfaches von 10 zwischen 10 und 200 |
| `invers` | weisse Schrift auf schwarzem Grund, auch in der km-Zelle |
| `sym` | Symbolspalte: `¥` Weichenbereichsende · `▽` verkürzter Bremsweg · `⊢` Stumpfgleiseinfahrt · `←` Richtung |
| `hoehe` | Höhe in Metern; der Spaltenkopf erscheint nur, wenn eine Zeile eine führt |
| `neig` | Neigung: `1` einfach, `2` doppelt. Aufeinanderfolgende Zeilen ergeben ein durchgehendes Band |

`bf` und `punkt` schliessen einander aus. `invers` setzt `v` voraus.
Eine Leerzeile schreibt man als `- {}`.

Der graue Balken der Geschwindigkeitsspalte wird aus `v` berechnet und läuft
automatisch bis zum nächsten Wechsel durch — er wird nicht eingetragen.

## Bedeutung der Darstellungsvarianten

Nach Richtlinie 408 (Schreibweisen: Ril 408.0341A01/A02):

- **Invers gesetzte Geschwindigkeit** — eine Geschwindigkeitsermäßigung, die
  auf der Strecke nicht signalisiert ist. Sie wirkt, sobald die Zugspitze den
  Punkt erreicht.
- **Geklammerte Geschwindigkeit** `(50)` — eingeschränkte Gültigkeit, etwa nur
  für bestimmte Zuggattungen.
- **`▽`** — Signal im verkürzten Bremswegabstand: Ein-, Aus-, Zwischen- und
  Blockvorsignale, BÜ-Überwachungssignale, Lf6, alleinstehende Ne2-Tafeln.
  Steht das verkürzte Vorsignal am Standort eines Hauptsignals, wird es zuerst
  genannt: `Avsig, Esig E60`.
- **`¥`** — Ende des Weichenbereichs hinter einem Bahnhof oder einer
  Abzweigstelle; steht allein in der Zeile.
- **`⊢`** — Einfahrt auf ein Stumpfgleis, etwa in einen Kopfbahnhof.
- **`←`** — Richtungshinweis. In Ril 408.0341 nicht beschrieben und in den
  Referenzen nur einmal belegt; die Bedeutung legt der Verfasser fest.
- **Kennbuchstabe hinter dem Signal** — `Esig E60`, `Asig A50`, `Bksig Bk60`,
  `Zsig Z50`: zulässige Geschwindigkeit bei Hp2, wenn sie nicht über ein Zs3
  angezeigt wird.
- **Spitze Klammern** `<Awanst Shell>` — Eintrag gilt für das Gegengleis.
- **Neigungszeichen** — Neigung der freien Strecke; massgeblich für den
  Bremsweg. Die doppelte Form steht für den steileren Abschnitt.

Die ausführliche Feldreferenz mit Beispielen steht kommentiert in
`plaene/vorlage.yaml`.

Der Generator **erzwingt diese Bedeutungen nicht.** `invers` ist ein Schalter,
den man nach eigener Konvention setzt. Das ist Absicht: in der Referenz
`FSN S1` sind auch Geschwindigkeits*erhöhungen* (80 → 90, 90 → 100) invers
gesetzt, obwohl Ril 408 die Inversdarstellung der Ermäßigung zuordnet. Welcher
Konvention man folgt, entscheidet der Verfasser des Plans.

Gedruckte Buchfahrpläne liest man von oben nach unten; die ebuLa-Anzeige im
Fahrzeug läuft umgekehrt. Dieses Werkzeug erzeugt die gedruckte Form.

## Woher die Layoutwerte stammen

Alle Masse stehen als benannte Konstanten in `bfp/layout.py`; im
Zeichencode steht keine Positionszahl.

Die Werte sind aus `vergleich/FSN S1 Frankfurt-Wiesbaden.pdf` vermessen — dem einzigen
Referenz-PDF mit auswertbarer Textebene. Die vier Referenzen sind
Google-Sheets-Tabellen (PDF-Titel „… – Tabulky Google"), gedruckt mit rund
57 % Skalierung aus einem 25-px-Zeilenraster. `DRA` und `SEM` entstanden über
„Microsoft: Print To PDF" und enthalten Text nur als Vektorumrisse; ihr
Leiter-Nullpunkt liegt druckbedingt um 0.1 bis 0.3 pt anders (FSN 92.88,
SEM 93.00, DRA 93.15), weshalb sich absolute Positionen zwischen den
Dokumenten nicht vergleichen lassen — die Schrittweite von 2.13 pt ist in
allen gleich.

Die Geschwindigkeits-Leiter kodiert den Wert linear über die x-Position:

```
x(v) = 92.8755 + (v − 40) / 10 × 2.13
```

Neu vermessen wird mit `tools/extrahiere_referenz.py` und den Tests in
`tests/test_referenz.py`, die Linien, Balken und Textpositionen direkt gegen
`bfp/layout.py` prüfen.

## Wie genau die Ausgabe ist

`tests/fixtures/fsn_s1.yaml` bildet das Referenzblatt vollständig nach.
Der Vergleich bei 300 dpi ergibt **0.24 % abweichende Pixel**.

Exakt gleich sind: alle senkrechten und waagerechten Linien nach Position,
Strichstärke und Farbe, alle 17 Leiterbalken, alle Inversfüllungen, die
Seitenmasse und die Textpositionen (auf 0.03 pt).

Die Restabweichung hat zwei Ursachen:

1. **Glyphenform.** Die Referenz ist in Arial gesetzt. Mitgeliefert ist Arimo,
   das metrisch identisch ist — auf einer 105 pt langen Zeile weicht die
   Breite um 0.12 pt ab —, aber leicht andere Umrisse hat. Sichtbar als
   Haarlinie an Buchstabenrändern; am deutlichsten bei der Ziffer 1. Wer Arial
   besitzt, kann es über `--font` übergeben.
2. **Enden der Zackenbänder.** Der Generator richtet sie am Zeilenraster aus.
   Die Quelltabelle zählt stattdessen Zeichen ab, sodass die Bänder dort
   mitten in einer Zeile beginnen und enden. Das Zeilenraster ist für eine
   Vorlage die brauchbarere Regel.

Bekannte Einschränkung der Textebene: Arimo bildet `-` (U+002D) und das weiche
Trennzeichen (U+00AD) auf dieselbe Glyphe ab. Beim Kopieren aus dem erzeugten
PDF kommt deshalb U+00AD heraus. Das Druckbild ist davon nicht betroffen.

Nicht gegen eine Textebene prüfbar ist die Position der Höhenangabe
(`HOEHE_RECHTS`): die Höhenspalte kommt nur in `DRA` vor, dessen Text als
Vektor vorliegt. Der Wert ist aus dem 600-dpi-Raster auf etwa ±0.5 pt
geschätzt.

## Streckendaten beschaffen

`plaene/frankenbahn.yaml` ist ein Gerüst: Kopfdaten und Betriebsstellen der KBS 780
stehen drin, Kilometrierung, Signalstandorte, Geschwindigkeiten, Höhen und
Neigungen fehlen. Die km-Werte darin sind Platzhalter. Mögliche Quellen:

- die Streckenkarte im Spiel und Mitfahrten mit Blick auf Hektometertafeln
- [OpenRailwayMap](https://www.openrailwaymap.org/) — Betriebsstellen,
  Kilometrierung, Höchstgeschwindigkeiten, Signale
- das Infrastrukturregister der DB InfraGO — Streckenklassen, Neigungen, Höhen
- vorhandene Community-Buchfahrpläne benachbarter Strecken als Vorbild für die
  Schreibweise der Betriebsstellen

## Tests

```bash
.venv/bin/python -m pytest -q
```

## Schriften

`bfp/fonts/` enthält:

- **Arimo** (Regular, Bold) — Apache License 2.0, metrisch mit Arial identisch
- **DejaVu Sans** — Bitstream-Vera- und Public-Domain-Lizenz; liefert `▽ ⊢ ⟨`,
  die in der Referenz aus Cambria Math stammen

Beide werden in das erzeugte PDF eingebettet, damit die Ausgabe unabhängig vom
System gleich aussieht.
