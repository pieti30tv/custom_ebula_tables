"""Pixelvergleich zweier PDF-Dateien.

Dient dem Nachweis, dass die erzeugte Ausgabe von der Referenz optisch nicht
unterscheidbar ist. Bitgleichheit ist mit einer anderen Grundschrift nicht
erreichbar; gemessen wird deshalb der Anteil abweichender Pixel.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import fitz

DPI = 300

#: Grenze zwischen Papier und Farbe. Beide Raster werden daran binarisiert,
#: bevor sie verglichen werden: Kantenglättung erzeugt an jeder Linie und
#: jedem Buchstaben Grauunterschiede, die kein sichtbarer Unterschied sind.
#: Als abweichend zählt ein Pixel, das in einem Bild Farbe trägt und im
#: anderen nicht.
SCHWELLE_KANAL = 128

#: Übersetzungstabelle Graustufe -> 0 (Papier) / 1 (Farbe).
_BINAER = bytes(1 if w < SCHWELLE_KANAL else 0 for w in range(256))


class VergleichFehler(Exception):
    pass


@dataclass(frozen=True)
class SeitenErgebnis:
    seite: int
    anteil: int
    gesamt: int
    max_abweichung: int

    @property
    def quote(self) -> float:
        return self.anteil / self.gesamt if self.gesamt else 0.0


def _raster(pfad: Path, seite: int) -> fitz.Pixmap:
    doc = fitz.open(str(pfad))
    pix = doc[seite].get_pixmap(dpi=DPI, colorspace=fitz.csGRAY)
    return pix


def vergleiche_seite(a: Path, b: Path, seite: int) -> SeitenErgebnis:
    pa, pb = _raster(a, seite), _raster(b, seite)
    if (pa.width, pa.height) != (pb.width, pb.height):
        raise VergleichFehler(
            f"Seite {seite + 1}: Rastergrösse {pa.width}×{pa.height} gegen "
            f"{pb.width}×{pb.height} — die Seitenmasse stimmen nicht überein."
        )
    sa, sb = pa.samples, pb.samples

    # Binarisieren und die Unterschiede als Bitmuster zählen. Beides läuft
    # in C; eine Schleife über 9 Millionen Pixel in Python wäre zu langsam.
    ba = sa.translate(_BINAER)
    bb = sb.translate(_BINAER)
    unterschied = (int.from_bytes(ba, "big") ^ int.from_bytes(bb, "big")).to_bytes(
        len(ba), "big"
    )
    abweichend = unterschied.count(1)

    # Grösste Graustufenabweichung unter den abweichenden Pixeln. Da diese
    # wenige sind, ist die Schleife über ihre Fundstellen billig.
    groesste = 0
    pos = unterschied.find(1)
    while pos != -1:
        d = abs(sa[pos] - sb[pos])
        if d > groesste:
            groesste = d
        pos = unterschied.find(1, pos + 1)

    return SeitenErgebnis(seite, abweichend, len(sa), groesste)


#: Graustufen des Differenzbilds: abweichend schwarz, gemeinsame Farbe hellgrau,
#: Papier weiss.
_DIFF_ABWEICHEND = 0
_DIFF_GEMEINSAM = 205
_DIFF_PAPIER = 255


def diffbild(a: Path, b: Path, seite: int, ziel: Path) -> Path:
    """Schreibt ein Bild, in dem jedes abweichende Pixel schwarz markiert ist.

    Gemeinsame Farbe erscheint hellgrau, damit die Abweichungen im Kontext des
    Blattes lesbar sind.
    """
    pa, pb = _raster(a, seite), _raster(b, seite)
    ba = pa.samples.translate(_BINAER)
    bb = pb.samples.translate(_BINAER)
    unterschied = (int.from_bytes(ba, "big") ^ int.from_bytes(bb, "big")).to_bytes(
        len(ba), "big"
    )

    # Grundbild aus der Farbmaske der Referenz, dann Abweichungen einschwärzen.
    puffer = bytearray(
        bb.translate(bytes([_DIFF_PAPIER, _DIFF_GEMEINSAM] + [0] * 254))
    )
    pos = unterschied.find(1)
    while pos != -1:
        puffer[pos] = _DIFF_ABWEICHEND
        pos = unterschied.find(1, pos + 1)

    aus = fitz.Pixmap(
        fitz.csGRAY, pa.width, pa.height, bytes(puffer), False
    )
    ziel.parent.mkdir(parents=True, exist_ok=True)
    aus.save(str(ziel))
    return ziel


def vergleiche(a: Path | str, b: Path | str) -> list[SeitenErgebnis]:
    a, b = Path(a), Path(b)
    na, nb = fitz.open(str(a)).page_count, fitz.open(str(b)).page_count
    if na != nb:
        raise VergleichFehler(
            f"Unterschiedliche Seitenzahl: {a.name} hat {na}, {b.name} hat {nb}."
        )
    return [vergleiche_seite(a, b, i) for i in range(na)]
