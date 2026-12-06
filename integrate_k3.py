"""Integriert die 4 K3-JSONs in index.html.

Fügt pro Fach 2 JS-Blöcke ein:
  - window.LERNSPASS_THEMENFELDER_NEU.push(...);
  - Object.assign(window.LERNSPASS_FRAGEN_NEU, {...});

Einfügepunkt: direkt vor dem Kommentar
  "// === Phase-B-Inhalte (Daten liegen in separatem <script>-Tag oben) ==="
"""
import json
from pathlib import Path

ROOT = Path(__file__).parent
INDEX = ROOT / "index.html"
FACH_META = {
    "mathe":    ("Mathe",    "Mathe-K3"),
    "deutsch":  ("Deutsch",  "Deutsch-K3"),
    "hsu":      ("HSU",      "HSU-K3"),
    "religion": ("Religion", "Religion-K3"),
}


def js_dump(obj: object, indent: int = 6) -> str:
    """JSON-kompatibles JS. Umlaute bleiben erhalten."""
    return json.dumps(obj, ensure_ascii=False, indent=indent)


def build_block(fach: str, titel: str) -> str:
    data = json.loads((ROOT / "fragen" / f"{fach}_k3.json").read_text(encoding="utf-8"))
    themenfelder = data["themenfelder"]
    fragen = data["fragen"]

    t_json = js_dump(themenfelder, indent=6).rstrip("]").rstrip() + "\n    ]"
    f_json = js_dump(fragen, indent=6).rstrip("}").rstrip() + "\n    }"

    return (
        f"    // === {titel} — {len(themenfelder)} Themenfelder ===\n"
        f"    window.LERNSPASS_THEMENFELDER_NEU.push(...{t_json});\n"
        f"\n"
        f"    // === {titel} — {len(fragen)} Fragen ===\n"
        f"    Object.assign(window.LERNSPASS_FRAGEN_NEU, {f_json});\n"
        f"\n"
    )


def main() -> None:
    # Marker = Ende des K2-Daten-Scripts (application/javascript),
    # direkt vor dem Babel-Block. Eindeutige Struktur.
    marker = '  </script>\n\n  <script type="text/babel" data-presets="react">'
    html = INDEX.read_text(encoding="utf-8")

    if marker not in html:
        raise SystemExit(f"FEHLER: Marker nicht gefunden:\n{marker!r}")

    if "Mathe-K3" in html:
        print("WARNUNG: K3-Blöcke sind bereits integriert. Nichts zu tun.")
        return

    blocks = "".join(build_block(f, meta[1]) for f, meta in FACH_META.items())
    comment = "    // === Klasse-3-Inhalte (Phase B.K3) ===\n"
    insertion = comment + blocks

    # VOR dem Marker (also am Ende des application/javascript-Blocks) einsetzen
    neu = html.replace(marker, insertion + marker, 1)
    INDEX.write_text(neu, encoding="utf-8")

    # Statistik
    n_total_t = 0
    n_total_f = 0
    for fach in FACH_META:
        d = json.loads((ROOT / "fragen" / f"{fach}_k3.json").read_text(encoding="utf-8"))
        n_total_t += len(d["themenfelder"])
        n_total_f += len(d["fragen"])

    neu_size = len(neu) / 1024
    print(f"OK: {n_total_t} Themenfelder, {n_total_f} Fragen in index.html integriert.")
    print(f"index.html groesse: {neu_size:.1f} KB")


if __name__ == "__main__":
    main()
