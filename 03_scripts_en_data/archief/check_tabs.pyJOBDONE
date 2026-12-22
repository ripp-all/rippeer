from pathlib import Path

html = Path("docs/reader.html").read_text(encoding="utf-8")
lines = html.splitlines()

for idx, line in enumerate(lines, 1):
    if any(k in line for k in ("tab-proposals", "Open Board", "sideMode", "function hookTabEvents", "tTrk")):
        start = max(0, idx - 3)
        end = min(len(lines), idx + 6)
        print(f"--- Regel {idx} ---")
        for j in range(start, end):
            print(f"{j+1:04d}: {lines[j]}")
