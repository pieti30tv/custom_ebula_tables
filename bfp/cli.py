"""Kommandozeile des Buchfahrplan-Generators."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import daten, render, vergleich


def _bauen(args) -> int:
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
    b.add_argument("eingabe", help="Pfad zur YAML-Datei")
    b.add_argument("-o", "--ausgabe", help="Pfad der PDF-Datei")
    b.add_argument("--font", help="Arial-Schriftdatei (normal) statt Arimo")
    b.add_argument("--font-fett", help="Arial-Schriftdatei (fett) statt Arimo")
    b.set_defaults(fn=_bauen)

    v = unter.add_parser("vergleichen", help="Zwei PDF-Dateien pixelweise vergleichen")
    v.add_argument("a")
    v.add_argument("b")
    v.add_argument("--diagnose", default="diagnose", help="Verzeichnis für Differenzbilder")
    v.set_defaults(fn=_vergleichen)

    # Ohne Unterbefehl wird gebaut: "bfp plan.yaml".
    if argv is None:
        argv = sys.argv[1:]
    if argv and argv[0] not in {"bauen", "vergleichen", "-h", "--help"}:
        argv = ["bauen", *argv]

    args = p.parse_args(argv)
    if not getattr(args, "fn", None):
        p.print_help()
        return 2
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())
