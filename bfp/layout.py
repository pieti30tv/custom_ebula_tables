"""Vermessene Layoutkonstanten des Buchfahrplans.

Alle Werte sind PDF-Punkte und stammen aus der Vermessung von
``FSN S1 Frankfurt-Wiesbaden.pdf`` — dem einzigen Referenz-PDF mit
auswertbarer Textebene. Die beiden ``Print To PDF``-Referenzen enthalten
Text nur als Vektorumrisse; ihre Werte stimmen bis auf Rundungsartefakte
unter 0.2 pt überein.

Dieses Modul enthält ausschliesslich Konstanten und die eine daraus
abgeleitete Geometrieformel (:func:`leiter_x`). Kein Zeichencode, keine
Ablauflogik — damit die Zahlen an genau einer Stelle nachjustierbar bleiben.
"""

# --------------------------------------------------------------------------
# Seite
# --------------------------------------------------------------------------

A4_BREITE = 595.32
A4_HOEHE = 841.92

#: Die FSN-Referenzen sind einseitig mit abweichender Breite gedruckt.
EINZELSEITE_BREITE = 595.92

#: Abstand von der unteren Tabellenbegrenzung zum Seitenende im
#: Einzelseitenmodus. Die beiden Referenzen weichen hier voneinander ab
#: (S1: 76.51, S8: 82.79) — die Seitenhöhe wurde in der Quelltabelle von Hand
#: gewählt, es gibt keine ableitbare Regel. Übernommen ist der Wert aus S1,
#: weil dieses Blatt für den Pixelvergleich nachgebaut wird.
EINZELSEITE_UNTERRAND = 76.51

#: Waagerechte Linien laufen über diese Spanne.
INHALT_LINKS = 49.846
INHALT_RECHTS = 544.898

# --------------------------------------------------------------------------
# Spaltenkanten (x)
# --------------------------------------------------------------------------

#: Linke Kante der Geschwindigkeitsspalte, zugleich Nullpunkt der Leiter.
TEMPO_LINKS = 92.8755

#: Kastenlinie ober-/unterhalb einer Geschwindigkeitswechsel-Zelle.
TEMPO_KASTEN_LINKS = 93.302
TEMPO_KASTEN_RECHTS = 144.000

#: Schwarze Füllung der Inversdarstellung.
TEMPO_FUELL_LINKS = 122.70
TEMPO_FUELL_RECHTS = 138.04

#: Rechte Kante, an der die Geschwindigkeitszahl ausgerichtet wird.
TEMPO_ZAHL_RECHTS = 136.33

#: Rechte Kante der Geschwindigkeitsspalte (Linie 0.85).
TEMPO_RECHTS = 144.4257

#: km-Zelle: Füllbereich der Inversdarstellung.
KM_FUELL_LINKS = 144.43
KM_FUELL_RECHTS = 174.25

#: Rechte Kante des ganzzahligen km-Teils.
KM_GANZ_RECHTS = 166.15

#: Linke Kante der Nachkommastelle.
KM_DEZ_LINKS = 169.14

#: Rechte Kante der km-Spalte.
KM_RECHTS = 174.20

#: Leere Grafikspalte, rechte Kante (Linie 0.43).
GRAFIK_RECHTS = 188.9463

#: Starke Trennlinie links der Namensspalte (Linie 1.28).
STARK_X = 197.8930

#: Mitte der Symbolspalte (▽ ← ⊢).
SYMBOL_MITTE = 206.62

#: Linke Kante der Namenszelle — Beginn der Zeilentrennlinie.
NAME_LINKS = 213.8693

#: Textbeginn in der Namenszelle.
NAME_TEXT_X = 215.57

#: Rechte Kante der Namenszelle — Ende der Zeilentrennlinie.
NAME_RECHTS = 356.5908

#: Rechte Kante der Höhenangabe.
#:
#: Einziger Wert dieses Moduls, der nicht aus einer Textebene stammt: die
#: Höhenspalte kommt nur in ``DRA`` vor, und dessen Text liegt als Vektor vor.
#: Aus dem 600-dpi-Raster auf rund 355.5 geschätzt, Unsicherheit etwa 0.5 pt.
#: Der Pixelvergleich gegen ``FSN S1`` berührt diesen Wert nicht, weil die
#: FSN-Pläne keine Höhenspalte haben.
HOEHE_RECHTS = 355.50

#: Neigungsspalte, Stil ``zacken`` (FSN S1/S8): linker Umkehrpunkt der
#: Mittellinie beider Zackenbänder. Ein Band entspricht ``neig: 1``, beide
#: zusammen ``neig: 2``. Gemessen am freistehenden Band bei y 726…755, das
#: als einziges keine zweite Spur daneben hat.
NEIGUNG_SPUR1_LINKS = 368.075
NEIGUNG_SPUR2_LINKS = 364.665

#: Waagerechte Auslenkung der Mittellinie und Ganghöhe eines Zackens.
#: Nicht mit der Zeichen-Bounding-Box (4.36 pt) zu verwechseln — die enthält
#: die Seitenränder der Glyphe. Sichtbare Tinte misst 2.94 pt, davon 0.27 pt
#: Strichbreite, also 2.67 pt Auslenkung. Umkehrpunkte liegen 2.8275 pt
#: auseinander.
ZACKEN_BREITE = 2.67
ZACKEN_PERIODE = 5.655
ZACKEN_STRICH = 0.27

#: Neigungsspalte, Stil ``winkel`` (DRA/SEM): rechte Kante der ⟨-Zeichen.
NEIGUNG_WINKEL_RECHTS = 371.50

#: Rechte Kante der Neigungsspalte (Linie 0.85).
NEIGUNG_RECHTS = 372.3541

#: Die drei leeren Spalten rechts (Linien 0.85).
LEER1_RECHTS = 415.3836
LEER2_RECHTS = 458.4131

# --------------------------------------------------------------------------
# Senkrechte Linien
# --------------------------------------------------------------------------

#: Die senkrechten Linien beginnen bzw. enden um diesen Betrag innerhalb der
#: Tabellenbegrenzung; die starke Linie bei ``STARK_X`` ragt stattdessen
#: oben und unten um ``STARK_UEBERSTAND`` darüber hinaus.
SENKRECHT_EINZUG_OBEN = 0.6391
SENKRECHT_EINZUG_UNTEN = 0.6390
STARK_UEBERSTAND = 0.6390

# --------------------------------------------------------------------------
# Zeilenraster (y)
# --------------------------------------------------------------------------

#: Trennlinie unter dem Kopfblock (0.85).
KOPF_LINIE_Y = 74.9821

#: Obere Tabellenbegrenzung (1.28).
TABELLE_OBEN = 85.8459

#: Zeilenhöhe. Aus der Tabellenhöhe von FSN S1 zurückgerechnet:
#: (831.41 − 85.85) / 70. Der gerundete Wert 10.651 summiert sich über 70
#: Zeilen auf 0.01 pt Abweichung und verfehlt damit die Seitenhöhe.
ZEILE_H = 10.650857

#: Abstand von der Zeilenoberkante zur Schriftgrundlinie (93.30 − 85.8459).
GRUNDLINIE_VERSATZ = 7.4541

#: Zeilen je A4-Seite: (831.41 − 85.85) / 10.651.
ZEILEN_PRO_A4 = 70

# --------------------------------------------------------------------------
# Kopfblock (y-Grundlinien)
# --------------------------------------------------------------------------

TITEL_BASIS = 61.35
UNTERTITEL_BASIS = 72.00
SPALTENKOPF_BASIS = 81.80

TITEL_X = NAME_TEXT_X
DATA_X = 460.12
DATA_WERT_X = 503.15

#: Gemessene Mitten der Spaltenkopf-Beschriftungen.
KOPF_TEMPO_CX = 118.87
KOPF_KM_CX = 166.79

# --------------------------------------------------------------------------
# Schriftgrössen
# --------------------------------------------------------------------------

GR_ZAHL = 6.82       # Geschwindigkeit, ganze km, Symbole
GR_NAME = 6.25       # Titel, Untertitel, Betriebsstellen, Streckenpunkte
GR_KLEIN = 5.68      # km-Nachkommastelle, Höhe, rechter Kopfblock
GR_SPALTENKOPF = 4.54
GR_ZACKEN = 2.84     # Zackenband der Neigungsspalte

# --------------------------------------------------------------------------
# Linien und Farben
# --------------------------------------------------------------------------

STRICH_FEIN = 0.4260   # Zeilentrennlinie, Grafikspalte, Tempo-Kastenlinie
STRICH_NORMAL = 0.8521 # Spaltenkanten, Kopftrennlinie
STRICH_STARK = 1.2781  # Tabellenober-/-unterkante, Linie bei STARK_X

#: Spaltenkanten, Kopftrennlinie und Tabellenbegrenzung.
GRAU_LINIE = (0.4, 0.4, 0.4)

#: Zeilentrennlinie unter der Namenszelle — deutlich heller als das Raster.
GRAU_ZEILE = (0.8, 0.8, 0.8)

#: Balken der Geschwindigkeits-Leiter.
GRAU_BALKEN = (0.6, 0.6, 0.6)

SCHWARZ = (0.0, 0.0, 0.0)
WEISS = (1.0, 1.0, 1.0)

# --------------------------------------------------------------------------
# Geschwindigkeits-Leiter
# --------------------------------------------------------------------------

#: Geschwindigkeit am Nullpunkt der Leiter.
LEITER_BASIS_V = 40

#: Waagerechter Versatz je 10 km/h.
LEITER_SCHRITT = 2.13

#: Breite des grauen Balkens.
BALKEN_BREITE = 2.56

#: Der Balken ragt oben und unten um diesen Betrag über die Zeile hinaus;
#: dadurch überlappen aufeinanderfolgende Balken am Stoss um 0.426.
BALKEN_UEBERSTAND = 0.213

#: Zulässiger Wertebereich der Leiter.
#:
#: Belegt sind aus den Referenzen 40 bis 160 km/h. Die Grenzen darüber hinaus
#: sind gesetzt, nicht gemessen:
#:
#: * Nach unten endet die Leiter bei 10 km/h. Bei 40 km/h steht der Balken auf
#:   TEMPO_LINKS, der linken Spaltenkante; 10 km/h läge 6.39 pt links davon,
#:   also ausserhalb der Spalte. Der Generator zeichnet dort trotzdem, weil
#:   die Spalte links davon leer ist und der Balken sichtbar bleibt.
#: * Nach oben endet er bei 200 km/h. Ab 170 km/h berührt die rechte
#:   Balkenkante die Zahlenzelle bei TEMPO_FUELL_LINKS; der Generator gibt
#:   dann eine Warnung aus und zeichnet weiter. 160 km/h ist der letzte Wert
#:   ohne Warnung.
#:
#: Für die Frankenbahn (Vmax 160) spielt beides keine Rolle.
V_MIN = 10
V_MAX = 200
V_SCHRITT = 10

#: Höhe der schwarzen Füllung bei Inversdarstellung: ZEILE_H + 2 × Überstand.
FUELL_H = 11.08


def leiter_x(v: int) -> float:
    """Linke Kante des Leiterbalkens für die Geschwindigkeit ``v``."""
    return TEMPO_LINKS + (v - LEITER_BASIS_V) / 10.0 * LEITER_SCHRITT


# --------------------------------------------------------------------------
# Senkrechte Rasterlinien als (x, Strichstärke) — nach den Strichstärken
# definiert, damit hier keine Zahl doppelt steht.
# --------------------------------------------------------------------------

SENKRECHTE = (
    (TEMPO_LINKS, STRICH_NORMAL),
    (TEMPO_RECHTS, STRICH_NORMAL),
    (GRAFIK_RECHTS, STRICH_FEIN),
    (STARK_X, STRICH_STARK),
    (NEIGUNG_RECHTS, STRICH_NORMAL),
    (LEER1_RECHTS, STRICH_NORMAL),
    (LEER2_RECHTS, STRICH_NORMAL),
)
