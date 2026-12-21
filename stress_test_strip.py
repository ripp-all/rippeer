import json
import random
import sys
from pathlib import Path

catalog_pad = Path("docs/works/catalog.json")
backup_pad = Path("docs/works/catalog.backup.json")

if not catalog_pad.exists():
    raise FileNotFoundError("docs/works/catalog.json niet gevonden. Draai eerst build_rippeer_strip.py.")

# Als er al een backup bestaat (en geen --on is meegegeven), herstel dan de schone catalogus
if backup_pad.exists() and "--on" not in sys.argv:
    catalog_pad.write_text(backup_pad.read_text(encoding="utf-8"), encoding="utf-8")
    backup_pad.unlink()
    print("[OK] Stresstest opgeruimd! De schone productie-catalogus (V2-VON & V1-SOW) is hersteld.")
    sys.exit(0)

# Maak eerst een veilige backup van je schone catalogus
if not backup_pad.exists():
    backup_pad.write_text(catalog_pad.read_text(encoding="utf-8"), encoding="utf-8")

data = json.loads(backup_pad.read_text(encoding="utf-8"))

# Voeg een 4e Cafe toe voor de stresstest
if not any(c["id"] == "tinkerers-code" for c in data["cafes"]):
    data["cafes"].append({
        "id": "tinkerers-code",
        "name": "The Tinkerers & Code Café",
        "icon": "🛠️",
        "description": "Computational simulations, verification scripts, and algorithmic stress-tests."
    })

cafe_ids = [c["id"] for c in data["cafes"]]
stages = [
    "Stage 1 · The Café",
    "Stage 2 · The Workbench",
    "Stage 3 · The Touchstone",
    "Stage 4 · Consolidation v1.1",
    "Stage 5 · Verified Edition"
]
flairs_pool = ["Layperson", "Autodidact", "Lecturer", "Expert", "Scientist", "Journalist"]
titel_start = ["Resonance of", "Shadows over", "On the Topology of", "The Clockwork", "Beyond", "Echoes from", "A Field Guide to", "Notes on"]
titel_kern = ["Prime Spirals", "Zero-Point Membranes", "Silent Harbors", "Recursive Grammars", "Forgotten Axioms", "Neon Observatories", "Spectral Gears", "Collective Reason"]

random.seed(42)
for i in range(1, 101):
    cid = cafe_ids[i % len(cafe_ids)]
    stage = stages[i % len(stages)]
    flairs = random.sample(flairs_pool, k=random.randint(2, 4))
    work_id = f"SIM-{i:03d}"
    title = f"{random.choice(titel_start)} {random.choice(titel_kern)} #{i}"
    data["bars"].append({
        "workID": work_id,
        "cafeID": cid,
        "title": title,
        "subtitle": f"Simulated Submission v1.0 · Batch #0{1 + (i // 35)}",
        "author": f"Contributor_{i:03d} ({flairs[0]})",
        "stage": stage,
        "status": "active" if i % 9 != 0 else "parked",
        "solicitingFlairs": flairs,
        "hookQuote": f"Testing hypothesis #{i}: does this intuition survive rigorous part-by-part peer scrutiny?",
        "hotPuzzle": f"Question #{i}: Verify boundary condition at step {i * 3} and check consistency.",
        "readerUrl": "reader.html?work=V2-VON",
        "discussUrl": "https://github.com"
    })

catalog_pad.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
print(f"[OK] Stresstest ACTIEF: {len(data['bars'])} Bars geladen in docs/works/catalog.json!")
print("     -> Ververs http://127.0.0 om de 100 Bars, Café-filters en zoekbalk te testen.")
print("     -> Draai stress_test_strip.py nogmaals om alles weer schoon te herstellen.")
