"""Kommandozeile des Buchfahrplan-Generators."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import daten, menue, render, vergleich

#: Beschriftung des letzten Menüeintrags, der in die Pfadeingabe führt.
EIGENER_PFAD = "Eigenen Pfad eingeben…"

FRAGE = "Welche Fahrplandatei soll gebaut werden?"

#: Verzeichnis, das bei fehlendem Eingabepfad nach Fahrplänen durchsucht wird.
#: Bewusst auf plaene/ begrenzt: sonst landen Testfixtures und Planungsdateien
#: in der Auswahl.
PLAN_VERZEICHNIS = Path("plaene")

#: Obergrenze an Versuchen in der Abfrage. Verhindert eine Endlosschleife,
#: wenn isatty() fälschlich wahr meldet — das kommt in manchen CI-Runnern und
#: Editor-Terminals vor.
MAX_VERSUCHE = 5


def fahrplandateien(wurzel: Path = PLAN_VERZEICHNIS) -> list[Path]:
    """Alle YAML-Dateien unter ``wurzel``, aufsteigend sortiert.

    Die Sortierung hält die Nummerierung der Auswahlliste zwischen zwei
    Aufrufen stabil.
    """
    if not wurzel.is_dir():
        return []
    return sorted(p for p in wurzel.rglob("*.yaml") if p.is_file())


def _ist_terminal() -> bool:
    """Ob die Standardeingabe an einem Terminal hängt."""
    try:
        return sys.stdin.isatty()
    except (AttributeError, ValueError):
        return False


def frage_nach_datei(kandidaten: list[Path] | None = None) -> Path | None:
    """Fragt nach der Fahrplandatei.

    Bevorzugt das Pfeiltasten-Menü; ist dafür kein Rohmodus einzurichten,
    fällt die Abfrage auf die Zeileneingabe zurück. Gibt ``None`` zurück, wenn
    abgebrochen wurde.
    """
    if kandidaten is None:
        kandidaten = fahrplandateien()

    if kandidaten:
        try:
            return _frage_per_menue(kandidaten)
        except menue.MenueNichtVerfuegbar:
            pass  # Rückfall auf die Zeileneingabe
    return frage_per_zeile(kandidaten)


def _frage_per_menue(kandidaten: list[Path]) -> Path | None:
    """Zeigt das Auswahlmenü und liefert den gewählten Pfad."""
    eintraege = [
        menue.Eintrag(str(p), wert=p, zusatz=menue.titel_von(p)) for p in kandidaten
    ]
    eintraege.append(menue.Eintrag(EIGENER_PFAD, editierbar=True))

    getippt = ""
    for _ in range(MAX_VERSUCHE):
        gewaehlt = menue.waehle(FRAGE, eintraege, vorbelegung=getippt)
        if gewaehlt is None:
            print("Abgebrochen.", file=sys.stderr)
            return None
        if not gewaehlt.editierbar:
            return gewaehlt.wert

        # Selbst getippter Pfad: prüfen und bei Bedarf erneut anbieten,
        # das Getippte bleibt dabei stehen.
        getippt = str(gewaehlt.wert)
        pfad = Path(getippt).expanduser()
        if pfad.is_file():
            return pfad
        print(f"Datei nicht gefunden: {pfad}", file=sys.stderr)

    print(f"Nach {MAX_VERSUCHE} Versuchen abgebrochen.", file=sys.stderr)
    return None


def frage_per_zeile(kandidaten: list[Path] | None = None) -> Path | None:
    """Zeileneingabe als Rückfall: Nummer, Pfad oder leer für die Vorgabe."""
    if kandidaten is None:
        kandidaten = fahrplandateien()
    vorgabe = kandidaten[0] if kandidaten else None

    if kandidaten:
        print("\nWelche Fahrplandatei soll gebaut werden?\n")
        stellen = len(str(len(kandidaten)))
        for nr, pfad in enumerate(kandidaten, 1):
            print(f"  {nr:>{stellen}}  {pfad}")
        frage = f"\nNummer oder Pfad [{vorgabe}]: "
    else:
        print(f"\nKeine YAML-Datei unter {PLAN_VERZEICHNIS}/ gefunden.")
        frage = "Pfad zur Fahrplandatei (leer = Abbruch): "

    for _ in range(MAX_VERSUCHE):
        try:
            eingabe = input(frage).strip()
        except (KeyboardInterrupt, EOFError):
            print("\nAbgebrochen.", file=sys.stderr)
            return None

        if not eingabe:
            if vorgabe is not None:
                return vorgabe
            print("Abgebrochen.", file=sys.stderr)
            return None

        # Reine Ziffernfolge meint die Liste. Ohne Liste kann sie nur ein
        # Dateiname sein.
        if kandidaten and eingabe.isdigit():
            nr = int(eingabe)
            if 1 <= nr <= len(kandidaten):
                return kandidaten[nr - 1]
            print(
                f"Bitte eine Nummer zwischen 1 und {len(kandidaten)} angeben.",
                file=sys.stderr,
            )
            continue

        pfad = Path(eingabe)
        if pfad.is_file():
            return pfad
        print(f"Datei nicht gefunden: {pfad}", file=sys.stderr)

    print(f"Nach {MAX_VERSUCHE} Versuchen abgebrochen.", file=sys.stderr)
    return None


def _bauen(args) -> int:
    if args.eingabe is None:
        if not _ist_terminal():
            # Ohne Terminal wartet niemand auf die Antwort — hier würde ein
            # input() den Aufruf aufhängen statt ihn zu beenden.
            print(args.verwendung.strip(), file=sys.stderr)
            print(
                "Fehler: Kein Eingabepfad angegeben.",
                file=sys.stderr,
            )
            return 2
        gewaehlt = frage_nach_datei()
        if gewaehlt is None:
            return 2
        args.eingabe = str(gewaehlt)

    quelle = Path(args.eingabe)
    ziel = Path(args.ausgabe) if args.ausgabe else quelle.with_suffix(".pdf")
    try:
        plan = daten.lies(quelle)
        doc, warnungen = render.rendere(
            plan, arial=args.font, arial_fett=args.font_fett
        )
    except (daten.DatenFehler, render.RenderFehler) as fehler:
        print(f"Fehler: {fehler}", file=sys.stderr)
        return 1
    for w in warnungen:
        print(f"Warnung: {w}", file=sys.stderr)
    render.schreibe(doc, ziel)
    print(
        f"{ziel} geschrieben — {doc.page_count} Seite(n), {len(plan.zeilen)} Zeile(n)."
    )
    return 0


def _vergleichen(args) -> int:
    try:
        ergebnisse = vergleich.vergleiche(args.a, args.b)
    except vergleich.VergleichFehler as fehler:
        print(f"Fehler: {fehler}", file=sys.stderr)
        return 1
    diagnose = Path(args.diagnose)
    for e in ergebnisse:
        bild = vergleich.diffbild(Path(args.a), Path(args.b), e.seite, diagnose / f"seite{e.seite + 1}.png")
        print(
            f"Seite {e.seite + 1}: {e.quote * 100:.4f} % abweichende Pixel "
            f"({e.anteil}/{e.gesamt}), grösste Abweichung {e.max_abweichung} — {bild}"
        )
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        prog="bfp", description="Erzeugt ebuLa-ähnliche Buchfahrpläne aus einer YAML-Datei."
    )
    unter = p.add_subparsers(dest="befehl")

    b = unter.add_parser("bauen", help="YAML in PDF umsetzen (Vorgabe)")
    # nargs="?": fehlt der Pfad, wird danach gefragt statt abzubrechen.
    b.add_argument(
        "eingabe",
        nargs="?",
        help="Pfad zur YAML-Datei; ohne Angabe wird danach gefragt",
    )
    b.add_argument("-o", "--ausgabe", help="Pfad der PDF-Datei")
    b.add_argument("--font", help="Arial-Schriftdatei (normal) statt Arimo")
    b.add_argument("--font-fett", help="Arial-Schriftdatei (fett) statt Arimo")
    b.set_defaults(fn=_bauen, verwendung=b.format_usage())

    v = unter.add_parser("vergleichen", help="Zwei PDF-Dateien pixelweise vergleichen")
    v.add_argument("a")
    v.add_argument("b")
    v.add_argument("--diagnose", default="diagnose", help="Verzeichnis für Differenzbilder")
    v.set_defaults(fn=_vergleichen)

    # Ohne Unterbefehl wird gebaut: "bfp plan.yaml" und auch das nackte "bfp",
    # das dann in die Abfrage läuft.
    if argv is None:
        argv = sys.argv[1:]
    if not argv:
        argv = ["bauen"]
    elif argv[0] not in {"bauen", "vergleichen", "-h", "--help"}:
        argv = ["bauen", *argv]

    args = p.parse_args(argv)
    if not getattr(args, "fn", None):
        p.print_help()
        return 2
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())
