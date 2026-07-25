"""Zeichnet den Buchfahrplan als PDF."""

from __future__ import annotations

import warnings
from dataclasses import dataclass
from pathlib import Path

import fitz

from . import layout
from .daten import Fahrplan, Zeile

SCHRIFT_DIR = Path(__file__).parent / "fonts"

#: ¥ und ← stammen in den Referenzen aus Arial Bold, ▽ und ⊢ aus Cambria Math.
#: Die Aufteilung wird mit Arimo bzw. DejaVu Sans nachgebildet.
SYMBOL_AUS_DEJAVU = ("▽", "⊢")

WINKEL = "⟨"


class RenderFehler(Exception):
    pass


@dataclass(frozen=True)
class Schriften:
    normal: fitz.Font
    fett: fitz.Font
    sonder: fitz.Font

    @classmethod
    def laden(cls, arial: Path | None = None, arial_fett: Path | None = None) -> "Schriften":
        def hol(pfad: Path | None, vorgabe: str) -> fitz.Font:
            datei = Path(pfad) if pfad else SCHRIFT_DIR / vorgabe
            if not datei.is_file():
                raise RenderFehler(f"Schriftdatei nicht gefunden: {datei}")
            return fitz.Font(fontfile=str(datei))

        return cls(
            normal=hol(arial, "Arimo-Regular.ttf"),
            fett=hol(arial_fett, "Arimo-Bold.ttf"),
            sonder=hol(None, "DejaVuSans.ttf"),
        )

    def fuer_symbol(self, zeichen: str) -> fitz.Font:
        return self.sonder if zeichen in SYMBOL_AUS_DEJAVU else self.fett


@dataclass(frozen=True)
class Abschnitt:
    """Ein Geschwindigkeitsabschnitt über die globalen Zeilen [von, bis)."""

    v: int
    von: int
    bis: int


def abschnitte(zeilen: list[Zeile]) -> list[Abschnitt]:
    """Bildet aus den Wechselzeilen die durchlaufenden Leiterabschnitte."""
    wechsel = [(i, z.v) for i, z in enumerate(zeilen) if z.hat_tempo]
    ergebnis = []
    for pos, (i, v) in enumerate(wechsel):
        bis = wechsel[pos + 1][0] if pos + 1 < len(wechsel) else len(zeilen)
        ergebnis.append(Abschnitt(v=v, von=i, bis=bis))
    return ergebnis


def _seitenumbruch(anzahl: int, modus: str) -> list[tuple[int, int]]:
    """Liefert je Seite den globalen Zeilenbereich [von, bis)."""
    if anzahl == 0:
        return [(0, 0)]
    if modus == "einzelseite":
        return [(0, anzahl)]
    schritt = layout.ZEILEN_PRO_A4
    return [(a, min(a + schritt, anzahl)) for a in range(0, anzahl, schritt)]


class Zeichner:
    def __init__(self, plan: Fahrplan, schriften: Schriften):
        self.plan = plan
        self.s = schriften
        self.warnungen: list[str] = []

    # -- Hilfen ----------------------------------------------------------

    @staticmethod
    def _zeile_oben(lokal: int) -> float:
        return layout.TABELLE_OBEN + lokal * layout.ZEILE_H

    @classmethod
    def _grundlinie(cls, lokal: int) -> float:
        return cls._zeile_oben(lokal) + layout.GRUNDLINIE_VERSATZ

    def _linie(self, seite, x0, y0, x1, y1, breite, farbe=layout.GRAU_LINIE):
        seite.draw_line(fitz.Point(x0, y0), fitz.Point(x1, y1), color=farbe, width=breite)

    # -- Seitengerüst ----------------------------------------------------

    def _kopf(self, seite, schwarz):
        p = self.plan
        schwarz.append(
            fitz.Point(layout.TITEL_X, layout.TITEL_BASIS),
            p.titel,
            font=self.s.fett,
            fontsize=layout.GR_NAME,
        )
        if p.untertitel:
            schwarz.append(
                fitz.Point(layout.TITEL_X, layout.UNTERTITEL_BASIS),
                p.untertitel,
                font=self.s.fett,
                fontsize=layout.GR_NAME,
            )
        schwarz.append(
            fitz.Point(layout.DATA_X, layout.TITEL_BASIS),
            "Data:",
            font=self.s.normal,
            fontsize=layout.GR_KLEIN,
        )
        if p.data:
            schwarz.append(
                fitz.Point(layout.DATA_WERT_X, layout.TITEL_BASIS),
                p.data,
                font=self.s.normal,
                fontsize=layout.GR_KLEIN,
            )
        if p.hinweis:
            schwarz.append(
                fitz.Point(layout.DATA_X, layout.UNTERTITEL_BASIS),
                p.hinweis,
                font=self.s.normal,
                fontsize=layout.GR_KLEIN,
            )
        self._linie(
            seite,
            layout.INHALT_LINKS,
            layout.KOPF_LINIE_Y,
            layout.INHALT_RECHTS,
            layout.KOPF_LINIE_Y,
            layout.STRICH_NORMAL,
        )

    def _spaltenkopf(self, schwarz):
        f, gr = self.s.fett, layout.GR_SPALTENKOPF
        y = layout.SPALTENKOPF_BASIS

        def zentriert(text, cx):
            x = cx - f.text_length(text, gr) / 2
            schwarz.append(fitz.Point(x, y), text, font=f, fontsize=gr)

        zentriert("Geschwindigkeit", layout.KOPF_TEMPO_CX)
        zentriert("km", layout.KOPF_KM_CX)
        schwarz.append(
            fitz.Point(layout.NAME_TEXT_X, y), self.plan.kopf_name, font=f, fontsize=gr
        )
        # Der Höhenkopf erscheint nur, wenn der Plan Höhen führt. Die
        # FSN-Referenzen haben keine, DRA hat sie.
        if any(z.hoehe is not None for z in self.plan.zeilen):
            schwarz.append(
                fitz.Point(layout.HOEHE_RECHTS - f.text_length("Höhe", gr), y),
                "Höhe",
                font=f,
                fontsize=gr,
            )

    def _rahmen(self, seite, n_zeilen):
        oben = layout.TABELLE_OBEN
        unten = oben + n_zeilen * layout.ZEILE_H
        for y in (oben, unten):
            self._linie(
                seite,
                layout.INHALT_LINKS,
                y,
                layout.INHALT_RECHTS,
                y,
                layout.STRICH_STARK,
            )
        for x, breite in layout.SENKRECHTE:
            if breite == layout.STRICH_STARK:
                y0 = oben - layout.STARK_UEBERSTAND
                y1 = unten + layout.STARK_UEBERSTAND
            else:
                y0 = oben + layout.SENKRECHT_EINZUG_OBEN
                y1 = unten - layout.SENKRECHT_EINZUG_UNTEN
            self._linie(seite, x, y0, x, y1, breite)
        return unten

    # -- Zellen ----------------------------------------------------------

    def _km(self, lokal, z: Zeile, schreiber):
        if z.km is None:
            return
        text = f"{z.km:.1f}"
        ganz, dez = text.split(".")
        y = self._grundlinie(lokal)
        schreiber.append(
            fitz.Point(
                layout.KM_GANZ_RECHTS - self.s.fett.text_length(ganz, layout.GR_ZAHL), y
            ),
            ganz,
            font=self.s.fett,
            fontsize=layout.GR_ZAHL,
        )
        schreiber.append(
            fitz.Point(layout.KM_DEZ_LINKS, y),
            dez,
            font=self.s.normal,
            fontsize=layout.GR_KLEIN,
        )

    def _tempo(self, lokal, z: Zeile, schreiber):
        if not z.hat_tempo:
            return
        y = self._grundlinie(lokal)
        breite = self.s.fett.text_length(z.v_text, layout.GR_ZAHL)
        schreiber.append(
            fitz.Point(layout.TEMPO_ZAHL_RECHTS - breite, y),
            z.v_text,
            font=self.s.fett,
            fontsize=layout.GR_ZAHL,
        )

    def _name(self, lokal, z: Zeile, schwarz):
        y = self._grundlinie(lokal)
        if z.name:
            schwarz.append(
                fitz.Point(layout.NAME_TEXT_X, y),
                z.name,
                font=self.s.fett if z.fett else self.s.normal,
                fontsize=layout.GR_NAME,
            )
        if z.hoehe is not None:
            text = f"{z.hoehe}m"
            breite = self.s.normal.text_length(text, layout.GR_KLEIN)
            schwarz.append(
                fitz.Point(layout.HOEHE_RECHTS - breite, y),
                text,
                font=self.s.normal,
                fontsize=layout.GR_KLEIN,
            )
        if z.sym:
            font = self.s.fuer_symbol(z.sym)
            breite = font.text_length(z.sym, layout.GR_ZAHL)
            schwarz.append(
                fitz.Point(layout.SYMBOL_MITTE - breite / 2, y),
                z.sym,
                font=font,
                fontsize=layout.GR_ZAHL,
            )

    def _winkel(self, lokal, z: Zeile, schwarz):
        if not z.neig:
            return
        text = WINKEL * z.neig
        breite = self.s.sonder.text_length(text, layout.GR_ZAHL)
        schwarz.append(
            fitz.Point(layout.NEIGUNG_WINKEL_RECHTS - breite, self._grundlinie(lokal)),
            text,
            font=self.s.sonder,
            fontsize=layout.GR_ZAHL,
        )

    # -- Zackenbänder ----------------------------------------------------

    @staticmethod
    def _laeufe(zeilen: list[Zeile], von: int, bis: int, mindest: int) -> list[tuple[int, int]]:
        """Zusammenhängende lokale Zeilenläufe mit ``neig >= mindest``."""
        laeufe, start = [], None
        for lokal, global_i in enumerate(range(von, bis)):
            aktiv = zeilen[global_i].neig >= mindest
            if aktiv and start is None:
                start = lokal
            elif not aktiv and start is not None:
                laeufe.append((start, lokal))
                start = None
        if start is not None:
            laeufe.append((start, bis - von))
        return laeufe

    def _zacken(self, seite, x_links, lokal_von, lokal_bis):
        y0 = self._zeile_oben(lokal_von)
        y1 = self._zeile_oben(lokal_bis)
        halb = layout.ZACKEN_PERIODE / 2
        rechts = x_links + layout.ZACKEN_BREITE
        punkte, y, oben = [], y0, True
        while y < y1:
            punkte.append(fitz.Point(rechts if oben else x_links, y))
            y += halb
            oben = not oben
        # Letzten Zacken auf die Bandunterkante kürzen. Ohne die Prüfung auf
        # eine verbleibende Reststrecke entsteht ein waagerechtes Stück.
        rest = y1 - punkte[-1].y
        if rest > 1e-6:
            anteil = rest / halb
            x_ende = punkte[-1].x + ((rechts if oben else x_links) - punkte[-1].x) * anteil
            punkte.append(fitz.Point(x_ende, y1))
        form = seite.new_shape()
        form.draw_polyline(punkte)
        # closePath=False: sonst verbindet PyMuPDF das Bandende mit dem Anfang.
        form.finish(
            color=layout.SCHWARZ,
            width=layout.ZACKEN_STRICH,
            closePath=False,
            lineJoin=0,
        )
        form.commit()

    def _neigung(self, seite, zeilen, von, bis, schwarz):
        if self.plan.neigung_stil == "winkel":
            for lokal, global_i in enumerate(range(von, bis)):
                self._winkel(lokal, zeilen[global_i], schwarz)
            return
        for mindest, x in (
            (1, layout.NEIGUNG_SPUR1_LINKS),
            (2, layout.NEIGUNG_SPUR2_LINKS),
        ):
            for a, b in self._laeufe(zeilen, von, bis, mindest):
                self._zacken(seite, x, a, b)

    # -- Leiter ----------------------------------------------------------

    def _leiter(self, seite, absch: list[Abschnitt], von, bis, n_zeilen):
        for a in absch:
            if a.von >= bis or a.bis <= von:
                continue
            x = layout.leiter_x(a.v)
            if x + layout.BALKEN_BREITE >= layout.TEMPO_FUELL_LINKS:
                self.warnungen.append(
                    f"Geschwindigkeit {a.v} km/h (Zeile {a.von}): der Leiterbalken "
                    f"erreicht die Zahlenzelle bei x={layout.TEMPO_FUELL_LINKS}."
                )
            oben_lokal = max(a.von, von) - von
            unten_lokal = min(a.bis, bis) - von
            y0 = self._zeile_oben(oben_lokal)
            y1 = self._zeile_oben(unten_lokal)
            if a.von >= von:
                y0 -= layout.BALKEN_UEBERSTAND
            if a.bis <= bis:
                y1 += layout.BALKEN_UEBERSTAND
            seite.draw_rect(
                fitz.Rect(x, y0, x + layout.BALKEN_BREITE, y1),
                color=None,
                fill=layout.GRAU_BALKEN,
                width=0,
            )

    # -- Seite -----------------------------------------------------------

    def _seite(self, doc, zeilen, absch, von, bis, breite, hoehe):
        seite = doc.new_page(width=breite, height=hoehe)
        n = bis - von
        schwarz = fitz.TextWriter(seite.rect)
        weiss = fitz.TextWriter(seite.rect)

        # Flächen zuerst, damit Linien und Text darüber liegen.
        self._leiter(seite, absch, von, bis, n)
        for lokal, global_i in enumerate(range(von, bis)):
            z = zeilen[global_i]
            if z.invers:
                y0 = self._zeile_oben(lokal) - layout.BALKEN_UEBERSTAND
                for x0, x1 in (
                    (layout.TEMPO_FUELL_LINKS, layout.TEMPO_FUELL_RECHTS),
                    (layout.KM_FUELL_LINKS, layout.KM_FUELL_RECHTS),
                ):
                    seite.draw_rect(
                        fitz.Rect(x0, y0, x1, y0 + layout.FUELL_H),
                        color=None,
                        fill=layout.SCHWARZ,
                        width=0,
                    )

        unten = self._rahmen(seite, n)
        self._kopf(seite, schwarz)
        self._spaltenkopf(schwarz)

        for lokal, global_i in enumerate(range(von, bis)):
            z = zeilen[global_i]
            if lokal < n - 1:
                y = self._zeile_oben(lokal + 1)
                self._linie(
                    seite,
                    layout.NAME_LINKS,
                    y,
                    layout.NAME_RECHTS,
                    y,
                    layout.STRICH_FEIN,
                    layout.GRAU_ZEILE,
                )
            if z.hat_tempo and lokal > 0:
                y = self._zeile_oben(lokal)
                self._linie(
                    seite,
                    layout.TEMPO_KASTEN_LINKS,
                    y,
                    layout.TEMPO_KASTEN_RECHTS,
                    y,
                    layout.STRICH_FEIN,
                    layout.SCHWARZ,
                )
            ziel = weiss if z.invers else schwarz
            self._km(lokal, z, ziel)
            self._tempo(lokal, z, ziel)
            self._name(lokal, z, schwarz)

        self._neigung(seite, zeilen, von, bis, schwarz)

        schwarz.write_text(seite, color=layout.SCHWARZ)
        weiss.write_text(seite, color=layout.WEISS)
        return unten

    # -- Einstieg --------------------------------------------------------

    def rendere(self) -> fitz.Document:
        zeilen = self.plan.zeilen
        absch = abschnitte(zeilen)
        doc = fitz.open()
        seiten = _seitenumbruch(len(zeilen), self.plan.seiten)

        if self.plan.seiten == "einzelseite":
            von, bis = seiten[0]
            hoehe = (
                layout.TABELLE_OBEN
                + (bis - von) * layout.ZEILE_H
                + layout.EINZELSEITE_UNTERRAND
            )
            self._seite(doc, zeilen, absch, von, bis, layout.EINZELSEITE_BREITE, hoehe)
        else:
            for von, bis in seiten:
                self._seite(doc, zeilen, absch, von, bis, layout.A4_BREITE, layout.A4_HOEHE)

        doc.set_metadata({})
        try:
            doc.del_xml_metadata()
        except Exception:
            pass
        return doc


def rendere(
    plan: Fahrplan,
    arial: Path | None = None,
    arial_fett: Path | None = None,
) -> tuple[fitz.Document, list[str]]:
    """Rendert den Plan und liefert Dokument und Warnungen."""
    zeichner = Zeichner(plan, Schriften.laden(arial, arial_fett))
    doc = zeichner.rendere()
    return doc, zeichner.warnungen


def schreibe(doc: fitz.Document, ziel: Path | str) -> None:
    """Speichert deterministisch: ohne Zeitstempel, ohne veränderliche Kennung."""
    ziel = Path(ziel)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        doc.save(str(ziel), garbage=4, deflate=True, clean=True, no_new_id=True)
