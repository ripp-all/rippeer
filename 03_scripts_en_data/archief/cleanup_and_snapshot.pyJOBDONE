import shutil
from pathlib import Path

root = Path(".")
archief = Path("03_scripts_en_data/archief")
archief.mkdir(parents=True, exist_ok=True)

# 1. Verplaats alle eenmalige hulpscripts uit de hoofdmap naar 03_scripts_en_data/archief/
# (stress_test_strip.py mag optioneel in 03_scripts_en_data/ blijven als herbruikbare stresstest)
stresstest = Path("stress_test_strip.py")
if stresstest.exists():
    shutil.move(str(stresstest), str(Path("03_scripts_en_data") / stresstest.name))
    print("[OK] stress_test_strip.py verplaatst naar 03_scripts_en_data/ als herbruikbare testtool.")

verplaatst = 0
for f in root.glob("*.py"):
    if f.name != "cleanup_and_snapshot.py":
        shutil.move(str(f), str(archief / f.name))
        verplaatst += 1
print(f"[OK] {verplaatst} eenmalige hulpscripts opgeborgen in {archief}.")

# 2. Schrijf een volledig geactualiseerd PROJECT_STATE.md
state_md = """# Project RipPeer — Actuele Projectstatus & Architectuuranker

## 1. Platformarchitectuur & Granulariteit (*The RipPeer Strip*)
- **The RipPeer Strip (`docs/index.html` + `docs/works/catalog.json`):** Centrale etalage met zoekbalk, **Escalation Stage-filter**, **Cards / Compact List**-weergave en de **RipPeer Signature Prints & Merch**-hoek.
- **Thematische Cafés (Documenttypes):**
  - `exact-theory` (*The Zeta & Number Café*)
  - `nonfiction-history` (*The Witan & History Café*)
  - `literature-fiction` (*The Literature & Genre Café*)
- **De Bars (Individuele werken):** Elke Bar toont zijn Escalation Stage, *On the Table*-vraag en de gevraagde **Soliciting Flairs** (*Layperson*, *Autodidact*, *Lecturer*, *Expert*, *Scientist*, *Journalist*).
- **De Werkbank (`docs/reader.html`):** Tweetalige (`EN | NL`) webreader met eerlijke *Reader's Notice* banner, terugknop `← The Strip`, MathJax 3, 4-standen beeld-toggle, *Core Thread*-filter, *My Research Track* (`TRK-...`) en het *Proposals*-messageboard (`REV-...`) met flair-selectie en *Soliciting*-labels.

## 2. Escalatieladder & Governance
1. **Stage 1 · The Café:** Vrijblijvende smaaktest en ruwe ideeën.
2. **Stage 2 · The Workbench:** Gestructureerde part-by-part review op unieke `partID`'s (`V2-VON`: 12 hoofdstukken, **704 unieke `partID`'s**).
3. **Stage 3 · The Touchstone:** Gerichte stresstest door gevraagde flairs; doodlopende discussies sluiten na 3 rondes als `Closed — Divergent View`.
4. **Stage 4 · Consolidation (`v1.1`):** Traceerbare verwerking van winnende proposals.
5. **Stage 5 · Verified Edition:** Gecertificeerde eindversie.

## 3. Verdienmodel & Licentiestructuur (`AUTHOR_TERMS.md`)
- **Gratis voor auteurs en reviewers:** Nul facturatie- of administratielast.
- **100% Auteursrecht bij de schrijver** + niet-exclusieve licentie voor **RipPeer Signature Prints & Merch** (herkenbare oneliners en diagrammen met bronvermelding `RipPeer.com · partID`) ter financiering en promotie van het platform, inclusief 24-uurs *Notice & Takedown*-policy.

## 4. Geautomatiseerde Gatekeeper & Tooling
- `03_scripts_en_data/validate_submission.py`: Controleert `catalog.json`, alle actieve `manifest.json`-bestanden (dict- en list-`parts`, unieke `partID`'s, MathJax-balans, HTML-veiligheid, assets en bestandsgrootte) én ruwe `.md`/`.tex`-inzendingen.
- `.github/workflows/validate_rippeer.yml`: GitHub Action die automatisch draait bij wijzigingen in `docs/works/**` en `submissions/**`.
- `03_scripts_en_data/stress_test_strip.py`: Omkeerbare 100-Bars stresstest voor `docs/works/catalog.json`.
- `03_scripts_en_data/sync_work.py`: Bouwt `docs/works/V2-VON/foundation/manifest.json` vanuit de LaTeX-bronbestanden.

## 5. Actieve & Geparkeerde Werken
- **`V2-VON` (*On the Volume of Number*):** Actief op Stage 2 (*The Workbench*), 12 hoofdstukken, 704 unieke `partID`'s, groen `[PASS]` in de validator.
- **`V1-SOW` (*The Scaffold of Witan*):** Geparkeerd (`status: "parked"`) tot de reviewronde van `V2-VON` volwassen is.

## 6. Mogelijke Vervolgstappen
- Bouwen van `docs/studio.html` (manuele bijwerktool voor alinea-splitsing, figuren/tabellen en audiofragmenten).
- Aanmaken van `submissions/EXAMPLE_SUBMISSION.md` + GitHub Issue/PR-template voor externe auteurs.
"""
Path("PROJECT_STATE.md").write_text(state_md, encoding="utf-8")
print("[OK] PROJECT_STATE.md volledig bijgewerkt.")
