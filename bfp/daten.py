"""Lesen und Prüfen der YAML-Eingabedatei."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from pathlib import Path

import yaml

from . import layout

#: Zeichen der Symbolspalte. In den Referenzen stehen alle vier auf derselben
#: x-Mitte (206.62) links der Namensspalte — auch ``¥``, das damit ein Symbol
#: ist und kein Namensbestandteil.
#:
#: Bedeutung nach DB Ril 408.0341A01/A02:
#:
#: * ``¥``  Ende des Weichenbereichs hinter Bahnhof oder Abzweigstelle
#: * ``▽``  Signal im verkürzten Bremswegabstand
#: * ``⊢``  Einfahrt auf ein Stumpfgleis
#: * ``←``  Richtungshinweis; in Ril 408.0341 nicht beschrieben und in den
#:          Referenzen nur einmal belegt
SYMBOLE = ("¥", "▽", "←", "⊢")

NEIGUNG_STILE = ("zacken", "winkel")
SEITEN_MODI = ("a4", "einzelseite")

KOPF_FELDER = {
    "titel",
    "untertitel",
    "data",
    "hinweis",
    "kopf_name",
    "seiten",
    "neigung_stil",
    "zeilen",
}

ZEILEN_FELDER = {"km", "bf", "punkt", "v", "invers", "sym", "hoehe", "neig"}

_KLAMMER = re.compile(r"^\((\d+)\)$")


class DatenFehler(Exception):
    """Die Eingabedatei ist unbrauchbar. Die Meldung nennt Feld und Fundstelle."""


class _ZeilenDict(dict):
    """Zuordnung, die sich ihre Zeilennummer in der Quelldatei merkt."""

    __slots__ = ("quellzeile",)


class _ZeilenLader(yaml.SafeLoader):
    """SafeLoader, der jeder Zuordnung ihre Zeilennummer anheftet."""


def _mapping_mit_zeile(loader, node):
    daten = _ZeilenDict(loader.construct_mapping(node, deep=True))
    daten.quellzeile = node.start_mark.line + 1
    return daten


_ZeilenLader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _mapping_mit_zeile
)


def _zeilennr(roh) -> int | None:
    return getattr(roh, "quellzeile", None)


@dataclass(frozen=True)
class Zeile:
    """Eine Tabellenzeile. Alle Angaben sind optional."""

    km: Decimal | None = None
    name: str = ""
    fett: bool = False
    v: int | None = None
    v_text: str = ""
    invers: bool = False
    sym: str = ""
    hoehe: int | None = None
    neig: int = 0

    @property
    def hat_tempo(self) -> bool:
        return self.v is not None


@dataclass(frozen=True)
class Fahrplan:
    titel: str
    untertitel: str = ""
    data: str = "noir"
    hinweis: str = "Not for real use"
    kopf_name: str = "Betriebsstelle"
    seiten: str = "a4"
    neigung_stil: str = "zacken"
    zeilen: list[Zeile] = field(default_factory=list)


def _fundstelle(index: int, roh=None, quelle: str = "") -> str:
    nr = _zeilennr(roh)
    ort = f"{quelle}:{nr}" if quelle and nr else (f"Zeile {nr}" if nr else "")
    return f"{ort} (zeilen[{index}])" if ort else f"zeilen[{index}]"


def _pruefe_unbekannt(gegeben, erlaubt, wo: str) -> None:
    unbekannt = sorted(set(gegeben) - erlaubt)
    if unbekannt:
        raise DatenFehler(
            f"{wo}: unbekanntes Feld {unbekannt[0]!r}. "
            f"Zulässig sind: {', '.join(sorted(erlaubt))}."
        )


def _lies_km(wert, wo: str) -> Decimal | None:
    if wert is None:
        return None
    try:
        km = Decimal(str(wert))
    except InvalidOperation:
        raise DatenFehler(f"{wo}: km-Wert {wert!r} ist keine Zahl.") from None
    if km.as_tuple().exponent < -1:
        raise DatenFehler(
            f"{wo}: km-Wert {wert!r} hat mehr als eine Nachkommastelle. "
            "Die Darstellung sieht genau eine vor."
        )
    if km < 0:
        raise DatenFehler(f"{wo}: km-Wert {wert!r} ist negativ.")
    return km


def _lies_tempo(wert, wo: str) -> tuple[int | None, str]:
    """Liefert (Zahlwert für die Leiter, Text für die Zelle)."""
    if wert is None:
        return None, ""
    if isinstance(wert, bool):
        raise DatenFehler(f"{wo}: v darf kein Wahrheitswert sein.")
    if isinstance(wert, int):
        v, text = wert, str(wert)
    elif isinstance(wert, str):
        treffer = _KLAMMER.match(wert.strip())
        if not treffer:
            raise DatenFehler(
                f"{wo}: v={wert!r} ist weder eine Zahl noch die Klammerform, "
                'etwa "(80)".'
            )
        v, text = int(treffer.group(1)), wert.strip()
    else:
        raise DatenFehler(f"{wo}: v={wert!r} ist weder Zahl noch Zeichenkette.")

    if not layout.V_MIN <= v <= layout.V_MAX:
        raise DatenFehler(
            f"{wo}: Geschwindigkeit {v} liegt ausserhalb von "
            f"{layout.V_MIN} bis {layout.V_MAX} km/h."
        )
    if v % layout.V_SCHRITT:
        raise DatenFehler(
            f"{wo}: Geschwindigkeit {v} ist kein Vielfaches von "
            f"{layout.V_SCHRITT} km/h."
        )
    return v, text


def _lies_zeile(roh, index: int, quelle: str = "") -> Zeile:
    wo = _fundstelle(index, roh, quelle)
    if roh is None:
        return Zeile()
    if not isinstance(roh, dict):
        raise DatenFehler(f"{wo}: Eintrag muss eine Zuordnung sein, nicht {type(roh).__name__}.")
    _pruefe_unbekannt(roh, ZEILEN_FELDER, wo)

    if "bf" in roh and "punkt" in roh:
        raise DatenFehler(
            f"{wo}: 'bf' und 'punkt' schliessen einander aus — "
            "'bf' setzt den Namen fett, 'punkt' normal."
        )
    name = str(roh.get("bf") or roh.get("punkt") or "")
    fett = "bf" in roh

    v, v_text = _lies_tempo(roh.get("v"), wo)
    invers = bool(roh.get("invers", False))
    if invers and v is None:
        raise DatenFehler(f"{wo}: 'invers' ist nur zusammen mit 'v' zulässig.")

    sym = str(roh.get("sym") or "")
    if sym and sym not in SYMBOLE:
        raise DatenFehler(
            f"{wo}: sym={sym!r} ist nicht zulässig. Erlaubt: {', '.join(SYMBOLE)}."
        )

    hoehe = roh.get("hoehe")
    if hoehe is not None and not isinstance(hoehe, int):
        raise DatenFehler(f"{wo}: hoehe={hoehe!r} muss eine ganze Zahl sein.")

    neig = roh.get("neig", 0)
    if neig not in (0, 1, 2):
        raise DatenFehler(f"{wo}: neig={neig!r} ist nicht zulässig. Erlaubt: 1 oder 2.")

    return Zeile(
        km=_lies_km(roh.get("km"), wo),
        name=name,
        fett=fett,
        v=v,
        v_text=v_text,
        invers=invers,
        sym=sym,
        hoehe=hoehe,
        neig=int(neig),
    )


def lies(pfad: Path | str) -> Fahrplan:
    """Liest eine YAML-Datei und liefert den geprüften Fahrplan."""
    pfad = Path(pfad)
    try:
        text = pfad.read_text(encoding="utf-8")
    except OSError as fehler:
        raise DatenFehler(f"{pfad}: nicht lesbar — {fehler.strerror}.") from None
    except UnicodeDecodeError:
        raise DatenFehler(f"{pfad}: ist nicht UTF-8-kodiert.") from None
    try:
        roh = yaml.load(text, Loader=_ZeilenLader)
    except yaml.YAMLError as fehler:
        raise DatenFehler(f"{pfad}: YAML nicht lesbar — {fehler}") from None
    return aus_dict(roh, herkunft=str(pfad))


def aus_dict(roh, herkunft: str = "<eingabe>") -> Fahrplan:
    if not isinstance(roh, dict):
        raise DatenFehler(f"{herkunft}: Die Datei muss eine Zuordnung auf oberster Ebene sein.")
    _pruefe_unbekannt(roh, KOPF_FELDER, herkunft)

    for pflicht in ("titel", "zeilen"):
        if pflicht not in roh or roh[pflicht] is None:
            raise DatenFehler(f"{herkunft}: Pflichtfeld {pflicht!r} fehlt.")

    if not isinstance(roh["zeilen"], list):
        raise DatenFehler(f"{herkunft}: 'zeilen' muss eine Liste sein.")

    seiten = str(roh.get("seiten", "a4"))
    if seiten not in SEITEN_MODI:
        raise DatenFehler(
            f"{herkunft}: seiten={seiten!r} ist nicht zulässig. "
            f"Erlaubt: {', '.join(SEITEN_MODI)}."
        )

    stil = str(roh.get("neigung_stil", "zacken"))
    if stil not in NEIGUNG_STILE:
        raise DatenFehler(
            f"{herkunft}: neigung_stil={stil!r} ist nicht zulässig. "
            f"Erlaubt: {', '.join(NEIGUNG_STILE)}."
        )

    return Fahrplan(
        titel=str(roh["titel"]),
        untertitel=str(roh.get("untertitel") or ""),
        data=str(roh.get("data", "noir")),
        hinweis=str(roh.get("hinweis", "Not for real use")),
        kopf_name=str(roh.get("kopf_name", "Betriebsstelle")),
        seiten=seiten,
        neigung_stil=stil,
        zeilen=[_lies_zeile(z, i, herkunft) for i, z in enumerate(roh["zeilen"])],
    )
