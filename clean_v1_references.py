import json
from pathlib import Path

# 1. Verwijder V1-SOW uit docs/works/catalog.json en maak V2-VON subtitel zelfstandig
cat_path = Path("docs/works/catalog.json")
if cat_path.exists():
    cat = json.loads(cat_path.read_text(encoding="utf-8"))
    cat["works"] = [w for w in cat.get("works", []) if w.get("workID") != "V1-SOW"]
    for w in cat["works"]:
        if w.get("workID") == "V2-VON":
            w["subtitle"] = "Independent Geometric & Number-Theoretic Inquiry"
    cat_path.write_text(json.dumps(cat, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("[OK] V1-SOW verwijderd uit docs/works/catalog.json")

# 2. Verwijder V1-SOW uit docs/works_index.json en maak V2-VON subtitel zelfstandig
wi_path = Path("docs/works_index.json")
if wi_path.exists():
    wi = json.loads(wi_path.read_text(encoding="utf-8"))
    if isinstance(wi, list):
        wi = [w for w in wi if w.get("workID") != "V1-SOW"]
        for w in wi:
            if w.get("workID") == "V2-VON":
                w["subtitle"] = "Independent Geometric & Number-Theoretic Inquiry"
    elif isinstance(wi, dict) and "works" in wi:
        wi["works"] = [w for w in wi["works"] if w.get("workID") != "V1-SOW"]
        for w in wi["works"]:
            if w.get("workID") == "V2-VON":
                w["subtitle"] = "Independent Geometric & Number-Theoretic Inquiry"
    wi_path.write_text(json.dumps(wi, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("[OK] V1-SOW verwijderd uit docs/works_index.json")

# 3. Vervang de companion-zin in 02_volume_of_number/werkversie_v2/TeX_files/preface.tex
pref_tex = Path("02_volume_of_number/werkversie_v2/TeX_files/preface.tex")
if pref_tex.exists():
    ptxt = pref_tex.read_text(encoding="utf-8")
    old_p = (
        "This book is the product of an independent, self-directed geometric inquiry. "
        "Although it forms the second volume of a broader project alongside \\emph{The Scaffold of Witan} (Volume~I), "
        "\\textbf{this volume stands entirely on its own}. Readers do not need to engage with the historical, "
        "archaeological, or cultural hypotheses explored in Volume~I to evaluate the constructions presented here. "
        "Every diagram, table, and numerical relation in these chapters can---and should---be examined strictly "
        "on its own geometric and mathematical merits."
    )
    new_p = (
        "This book is the product of an independent, self-directed geometric inquiry and "
        "\\textbf{stands entirely on its own}. Every diagram, table, and numerical relation "
        "in these chapters can---and should---be examined strictly on its own geometric and "
        "mathematical merits."
    )
    if old_p in ptxt:
        pref_tex.write_text(ptxt.replace(old_p, new_p, 1), encoding="utf-8")
        print("[OK] Companion-vermelding verwijderd uit preface.tex")
    else:
        print("[INFO] Controleer regel 4 van preface.tex even handmatig op exacte LaTeX-opmaak.")
