from pathlib import Path

# 1. Voeg de Pre-Flight Checklist toe aan CONTRIBUTING.md
contrib = Path("CONTRIBUTING.md")
checklist_md = """
---

## 5. LaTeX Pre-Flight Checklist ("Fix This First")
If you submit a LaTeX `.zip` bundle directly, please run through these six checks before uploading so your work can be parsed cleanly into the Interactive Reader:

1. **No cross-references inside math mode:** Never place `\\ref{...}`, `\\eqref{...}`, or `\\pageref{...}` inside `$ ... $` or `\\begin{equation}`. Place references in the surrounding prose instead.
2. **Balanced `$` signs and safe inequalities:** Ensure every inline `$` is properly closed, and write `$<$`, `$>$`, `\\le`, or `\\ge` rather than raw `<` or `>` characters in prose so HTML parsers do not mistake them for tags.
3. **Standard `\\caption` + `\\label` pairing:** Always place `\\label{...}` immediately *below* `\\caption{...}` inside `figure` and `table` environments, and avoid spaces in label names.
4. **Avoid page-dependent references (`\\pageref`):** Because web readers flow continuously without fixed page breaks, use section, figure, or equation labels instead of page numbers.
5. **Self-contained relative asset paths:** Keep all external images inside a local `figures/` folder within your archive—avoid parent-directory traversals like `../../../../`.
6. **Clean local compilation:** Verify that your manuscript compiles locally without `??` warnings or leftover `[eq:...]` placeholders.
"""

if contrib.exists():
    ctext = contrib.read_text(encoding="utf-8")
    if "LaTeX Pre-Flight Checklist" not in ctext:
        contrib.write_text(ctext.rstrip() + "\n" + checklist_md, encoding="utf-8")
        print("CONTRIBUTING.md is bijgewerkt met de Pre-Flight Checklist.")
else:
    print("Let op: CONTRIBUTING.md niet gevonden in de hoofdmap.")

# 2. Maak het automatische controlescript 03_scripts_en_data/rippeer_preflight.py
scripts_dir = Path("03_scripts_en_data")
scripts_dir.mkdir(parents=True, exist_ok=True)

preflight_code = '''import re
import sys
from pathlib import Path

def controleer_map(doelmap: Path):
    tex_bestanden = sorted(doelmap.rglob("*.tex"))
    if not tex_bestanden:
        print(f"Geen .tex-bestanden gevonden in: {doelmap}")
        return

    print(f"=== RipPeer LaTeX Pre-Flight Check ({len(tex_bestanden)} bestanden) ===\\n")
    totaal_waarschuwingen = 0

    for pad in tex_bestanden:
        ruw = pad.read_text(encoding="utf-8", errors="ignore")
        regels = ruw.splitlines()
        issues = []

        # Check 1: \ref / \eqref / \pageref binnen inline math ($...$) of equation
        for m in re.finditer(r"\\$([^$]+)\\$", ruw):
            if re.search(r"\\\\(?:eq|page)?ref\\{", m.group(1)):
                issues.append(f"Cross-reference binnen inline math: ${m.group(1)[:45]}...$")

        for m in re.finditer(r"\\\\begin\\{equation\\}(.*?)\\\\end\\{equation\\}", ruw, re.DOTALL):
            if re.search(r"\\\\(?:eq|page)?ref\\{", m.group(1)):
                issues.append("Cross-reference (\\\\ref / \\\\pageref) binnen \\\\begin{equation}")

        # Check 2: \pageref ergens in het bestand
        if r"\\pageref{" in ruw:
            issues.append("Gebruik van \\\\pageref{...} gevonden (werkt niet in doorlopende webreader)")

        # Check 3: Parent directory paden (../) in \includegraphics
        for m in re.finditer(r"\\\\includegraphics(?:\\[[^\\]]*\\])?\\{([^}]+)\\}", ruw):
            if "../" in m.group(1):
                issues.append(f"Relatief bovenliggend pad in afbeelding: {m.group(1)}")

        # Check 4: Spaties in \label{...} of \label boven \caption
        for m in re.finditer(r"\\\\label\\{([^}]+)\\}", ruw):
            if " " in m.group(1):
                issues.append(f"Spatie in labelnaam: \\\\label{{{m.group(1)}}}")

        for env in ("figure", "table"):
            for m in re.finditer(rf"\\\\begin\\{{{env}\\}}(.*?)\\\\end\\{{{env}\\}}", ruw, re.DOTALL):
                blok = m.group(1)
                cap_pos = blok.find(r"\\caption{")
                lbl_pos = blok.find(r"\\label{")
                if lbl_pos != -1 and (cap_pos == -1 or lbl_pos < cap_pos):
                    issues.append(f"In {env}: \\\\label staat boven of zonder actieve \\\\caption")

        # Check 5: Onopgeloste placeholders of oneven $-tekens per regel
        for idx, regel in enumerate(regels, start=1):
            schoon = re.sub(r"%.*", "", regel)
            if schoon.count("$") % 2 != 0:
                issues.append(f"Regel {idx}: oneven aantal $-tekens")
            if re.search(r"\\[(?:eq|fig|tab):[^\\]]+\\]", schoon):
                issues.append(f"Regel {idx}: onopgeloste placeholder gevonden")

        if issues:
            print(f"[!] {pad.relative_to(doelmap)} ({len(issues)} aandachtspunten):")
            for iss in issues:
                print(f"    - {iss}")
            totaal_waarschuwingen += len(issues)
        else:
            print(f"[OK] {pad.relative_to(doelmap)}")

    print(f"\\n=== Klaar: {totaal_waarschuwingen} aandachtspunten gevonden ===")

if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    controleer_map(target)
'''

out_script = scripts_dir / "rippeer_preflight.py"
out_script.write_text(preflight_code, encoding="utf-8")
print(f"Controlescript aangemaakt op: {out_script}")
