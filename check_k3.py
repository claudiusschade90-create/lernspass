"""Validiert die K3-JSONs und zeigt Statistiken."""
import json
from pathlib import Path

total_t = 0
total_f = 0
pos_counts = [0, 0, 0, 0]

for fach in ["mathe", "deutsch", "hsu", "hsu_wald", "religion", "religion_auszug"]:
    p = Path(__file__).parent / "fragen" / f"{fach}_k3.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    t = len(d["themenfelder"])
    f = len(d["fragen"])
    total_t += t
    total_f += f

    for fid, frage in d["fragen"].items():
        try:
            idx = frage["optionen"].index(frage["antwort"])
            pos_counts[idx] += 1
        except ValueError:
            print(f"  WARNUNG: {fach} {fid}: Antwort '{frage['antwort']}' nicht in Optionen {frage['optionen']}")

    print(f"{fach:10s}: {t:3d} Themenfelder, {f:4d} Fragen  OK")

print(f"{'GESAMT':10s}: {total_t:3d} Themenfelder, {total_f:4d} Fragen")
print()
print("Antwort-Position-Verteilung (sollte etwa 25% pro Position sein):")
for i, c in enumerate(pos_counts):
    pct = c * 100.0 / total_f
    print(f"  Position {i}: {c:4d}  ({pct:5.1f} %)")
