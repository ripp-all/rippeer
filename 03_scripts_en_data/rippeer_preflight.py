import re
import sys
from pathlib import Path

def controleer_map(doelmap: Path):
    tex_bestanden = sorted(doelmap.rglob("*.tex"))
    if not tex_bestanden:
        print(f"Geen .tex-bestanden gevonden in: {doelmap}")
        return

    print(f"=== RipPeer LaTeX Pre-Flight Check ({len(tex_bestanden)} bestanden) ===\n")
    totaal_waarschuwingen = 0

    for pad in tex_bestanden:
        ruw = pad.read_text(encoding="utf-8", errors="ignore")
        regels = ruw.splitlines()
        issues = []

        # Check 1: ef / \eqref / \pageref binnen inline math ($...$) of equation
        for m in re.finditer(r"\$([^$]+)\$", ruw):
            if re.search(r"\\(?:eq|page)?ref\{", m.group(1)):
                issues.append(f"Cross-reference binnen inline math: ${m.group(1)[:45]}...$")

        for m in re.finditer(r"\\begin\{equation\}(.*?)\\end\{equation\}", ruw, re.DOTALL):
            if re.search(r"\\(?:eq|page)?ref\{", m.group(1)):
                issues.append("Cross-reference (\\ref / \\pageref) binnen \\begin{equation}")

        # Check 2: \pageref ergens in het bestand
        if r"\pageref{" in ruw:
            issues.append("Gebruik van \\pageref{...} gevonden (werkt niet in doorlopende webreader)")

        # Check 3: Parent directory paden (../) in \includegraphics
        for m in re.finditer(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", ruw):
            if "../" in m.group(1):
                issues.append(f"Relatief bovenliggend pad in afbeelding: {m.group(1)}")

        # Check 4: Spaties in \label{...} of \label boven \caption
        for m in re.finditer(r"\\label\{([^}]+)\}", ruw):
            if " " in m.group(1):
                issues.append(f"Spatie in labelnaam: \\label{{{m.group(1)}}}")

        for env in ("figure", "table"):
            for m in re.finditer(rf"\\begin\{{{env}\}}(.*?)\\end\{{{env}\}}", ruw, re.DOTALL):
                blok = m.group(1)
                cap_pos = blok.find(r"\caption{")
                lbl_pos = blok.find(r"\label{")
                if lbl_pos != -1 and (cap_pos == -1 or lbl_pos < cap_pos):
                    issues.append(f"In {env}: \\label staat boven of zonder actieve \\caption")

        # Check 5: Onopgeloste placeholders of oneven $-tekens per regel
        for idx, regel in enumerate(regels, start=1):
            schoon = re.sub(r"%.*", "", regel)
            if schoon.count("$") % 2 != 0:
                issues.append(f"Regel {idx}: oneven aantal $-tekens")
            if re.search(r"\[(?:eq|fig|tab):[^\]]+\]", schoon):
                issues.append(f"Regel {idx}: onopgeloste placeholder gevonden")

        if issues:
            print(f"[!] {pad.relative_to(doelmap)} ({len(issues)} aandachtspunten):")
            for iss in issues:
                print(f"    - {iss}")
            totaal_waarschuwingen += len(issues)
        else:
            print(f"[OK] {pad.relative_to(doelmap)}")

    print(f"\n=== Klaar: {totaal_waarschuwingen} aandachtspunten gevonden ===")

if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    controleer_map(target)
