"""Einmalige Hilfe: liest FSN S1 aus und schreibt daraus eine YAML-Eingabe.

Kein Bestandteil des Generators. Das Skript wertet die Textebene und die
Vektorobjekte des Referenz-PDF aus und erzeugt die Fixture, gegen die der
Pixelvergleich läuft.

    python tools/extrahiere_referenz.py \
        "vergleich/FSN S1 Frankfurt-Wiesbaden.pdf" \
        tests/fixtures/fsn_s1.yaml
"""

from __future__ import annotations

import sys
from pathlib import Path

import fitz

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from bfp import layout  # noqa: E402

SYMBOLE = {"¥", "▽", "←", "⊢"}


def zeilen_index(y: float) -> int:
    return round((y - layout.TABELLE_OBEN - layout.GRUNDLINIE_VERSATZ) / layout.ZEILE_H)


def lies(pdf: Path) -> tuple[dict, list[dict]]:
    doc = fitz.open(str(pdf))
    seite = doc[0]

    kopf = {}
    zeilen: dict[int, dict] = {}

    for block in seite.get_text("dict")["blocks"]:
        if block["type"]:
            continue
        for linie in block["lines"]:
            for span in linie["spans"]:
                text = span["text"].strip()
                if not text:
                    continue
                x0, x1 = span["bbox"][0], span["bbox"][2]
                basis = span["origin"][1]
                groesse = round(span["size"], 2)
                fett = "Bold" in span["font"]
                weiss = span["color"] == 0xFFFFFF

                if basis < layout.TABELLE_OBEN:
                    if abs(basis - layout.TITEL_BASIS) < 1 and x0 < 300:
                        kopf["titel"] = text
                    elif abs(basis - layout.UNTERTITEL_BASIS) < 1 and x0 < 300:
                        kopf["untertitel"] = text
                    elif abs(basis - layout.TITEL_BASIS) < 1 and x0 > 500:
                        kopf["data"] = text
                    elif abs(basis - layout.UNTERTITEL_BASIS) < 1 and x0 > 400:
                        kopf["hinweis"] = text
                    elif abs(basis - layout.SPALTENKOPF_BASIS) < 1 and x0 > 210:
                        kopf["kopf_name"] = text
                    continue

                if "Lucida" in span["font"]:
                    continue  # Zackenband, wird aus der Geometrie abgeleitet

                i = zeilen_index(basis)
                z = zeilen.setdefault(i, {})
                if weiss:
                    z["invers"] = True

                if text in SYMBOLE:
                    z["sym"] = text
                elif x1 <= layout.TEMPO_RECHTS:
                    z["v_text"] = text
                elif x1 <= layout.KM_GANZ_RECHTS + 0.5 and groesse == layout.GR_ZAHL:
                    z["km_ganz"] = text
                elif x0 >= layout.KM_DEZ_LINKS - 0.5 and x1 <= layout.KM_RECHTS:
                    z["km_dez"] = text
                elif x0 >= layout.NAME_TEXT_X - 0.5 and groesse == layout.GR_NAME:
                    z["name"] = text
                    z["fett"] = fett
                elif groesse == layout.GR_KLEIN and x1 <= layout.NAME_RECHTS:
                    z["hoehe"] = text

    # Zackenbänder aus den gedrehten Lucida-Spans in Zeilenläufe übersetzen.
    for block in seite.get_text("dict")["blocks"]:
        if block["type"]:
            continue
        for linie in block["lines"]:
            for span in linie["spans"]:
                if "Lucida" not in span["font"]:
                    continue
                y0, y1 = span["bbox"][1], span["bbox"][3]
                von = round((y0 - layout.TABELLE_OBEN) / layout.ZEILE_H)
                bis = round((y1 - layout.TABELLE_OBEN) / layout.ZEILE_H)
                spur2 = span["bbox"][0] < layout.NEIGUNG_SPUR1_LINKS - 1
                for i in range(von, bis):
                    z = zeilen.setdefault(i, {})
                    z["neig"] = max(z.get("neig", 0), 2 if spur2 else 1)

    hoechste = max(zeilen) if zeilen else -1
    return kopf, [zeilen.get(i, {}) for i in range(hoechste + 1)]


def als_yaml(kopf: dict, zeilen: list[dict]) -> str:
    aus = [
        "# Aus 'FSN S1 Frankfurt-Wiesbaden.pdf' extrahiert.",
        "# Erzeugt von tools/extrahiere_referenz.py — nicht von Hand pflegen.",
        f'titel: "{kopf.get("titel", "")}"',
        f'untertitel: "{kopf.get("untertitel", "")}"',
        f'data: "{kopf.get("data", "noir")}"',
        f'hinweis: "{kopf.get("hinweis", "Not for real use")}"',
        f'kopf_name: "{kopf.get("kopf_name", "Betriebsstelle")}"',
        "seiten: einzelseite",
        "neigung_stil: zacken",
        "zeilen:",
    ]
    for z in zeilen:
        teile = []
        if "km_ganz" in z:
            teile.append(f'km: {z["km_ganz"]}.{z.get("km_dez", "0")}')
        if "name" in z:
            schluessel = "bf" if z.get("fett") else "punkt"
            teile.append(f'{schluessel}: "{z["name"]}"')
        if "v_text" in z:
            roh = z["v_text"]
            teile.append(f'v: "{roh}"' if roh.startswith("(") else f"v: {roh}")
        if z.get("invers"):
            teile.append("invers: true")
        if "sym" in z:
            teile.append(f'sym: "{z["sym"]}"')
        if "hoehe" in z:
            teile.append(f'hoehe: {z["hoehe"].rstrip("m")}')
        if z.get("neig"):
            teile.append(f'neig: {z["neig"]}')
        aus.append(f"  - {{{', '.join(teile)}}}" if teile else "  - {}")
    return "\n".join(aus) + "\n"


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    kopf, zeilen = lies(Path(sys.argv[1]))
    ziel = Path(sys.argv[2])
    ziel.parent.mkdir(parents=True, exist_ok=True)
    ziel.write_text(als_yaml(kopf, zeilen), encoding="utf-8")
    print(f"{ziel} geschrieben — {len(zeilen)} Zeilen.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
