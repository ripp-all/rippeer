import shutil
from pathlib import Path

root = Path(".")

# 1. Fix laatste click-bubbling op 'Open Board ->' en markeer Volume I als Coming Soon
reader_pad = Path("docs/reader.html")
html = reader_pad.read_text(encoding="utf-8")

html = html.replace(
    "onclick=\"window.openProposalsBoard('${r.revisionID}')\"",
    "onclick=\"event.stopPropagation(); window.openProposalsBoard('${r.revisionID}');\""
)

oud_v1_link = '<a class="top-link" href="reader.html?work=V1-SOW">Volume I</a>'
nieuw_v1_link = '<span class="top-link" style="opacity:0.45; cursor:default;" title="The Scaffold of Witan — parked until Volume II review round matures">Volume I (Coming Soon)</span>'
if oud_v1_link in html:
    html = html.replace(oud_v1_link, nieuw_v1_link)

reader_pad.write_text(html, encoding="utf-8")
print("[OK] 'Open Board ->' click-bubbling opgelost & Volume I op Coming Soon gezet.")

# 2. Schrijf PROJECT_STATE.md als geheugenanker voor de volgende sessie
state_md = """# Project RipPeer — Actuele Projectstatus & Architectuuranker

## 1. Strategische Koers
- **Actief vlaggeschip (`V2-VON`):** *The Volume of Number* (wetenschappelijke opvolging) gaat eerst live en moet zichzelf verkopen voordat externe wiskundigen of *The Scaffold of Witan* (`V1-SOW`, historische invalshoek) worden ingeschoven.
- **Geparkeerd (`V1-SOW`):** *The Scaffold of Witan* blijft geparkeerd tot nader order; in `docs/reader.html` staat `Volume I (Coming Soon)`.

## 2. Mappenstructuur & Kernbestanden
- `02_volume_of_number/werkversie_v2/TeX_files/`: LaTeX-bronbestanden (`preface.tex`, `chapter01.tex` t/m `chapter09.tex`, `companion_guide.tex`).
- `03_scripts_en_data/sync_work.py`: Bouwt `docs/works/V2-VON/foundation/manifest.json` met **verschuivingsvrije `partID`-hashes** (bijv. `V2-APP-P-f037`), behoudt handmatig bijgesneden figuren/tabellen in `assets/`, en splitst `Open Mathematical Questions` af als eigen hoofdstukcode `OMQ`.
- `docs/reader.html`: Standalone interactieve webreader (MathJax 3, 4-standen beeld-toggle, Rode Draad-filter, *My Research Track* met `trackID` + export/import, én *Proposals*-messageboard).
- `docs/works/V2-VON/reviews/annotations.json`: *Rode Draad*- en *Explain in Plain Language*-kaarten.
- `docs/works/V2-VON/reviews/revisions.json`: Wachtrij en messageboard-data (`REV-V2-...`) voor voorgestelde revisies vanuit de *Rip-pall*-gemeenschap.

## 3. Governance- & Revisiemodel (*Review In Parts PEER*)
1. **Foundation v1.0 blijft bevroren** tijdens een reviewronde.
2. Een *Rip-pall* onderzoekt passages in **My Research Track** (`TRK-V2-...`) en hevelt zijn bevindingen over via **⚖ Submit to Proposals**.
3. In de tab **Proposals** blijft het oorspronkelijke proposal bevroren; verdere verfijning loopt via **Author Addenda (`+ Addendum`)**, **Peer Replies (`💬 Reply`)**, **Upvotes (`▲`)** en eventueel **Withdraw**, filterbaar op *Scope (`all`/`part`/`chapter`/`mine`)*, *Author* en *Rank* (*Seed Steward*, *Mathematician*, *Rip-pall*).
4. Pas bij sluiting van een ronde worden winnende proposals geconsolideerd naar **Foundation v1.1**.

## 4. Lokale Ontwikkelomgeving & Volgende Stappen
- Python 3.12 virtual environment in `.venv/` (`requirements.txt`).
- Lokale webserver starten vanuit `docs/`: `python -m http.server 8000 --bind 127.0.0.1` -> `http://127.0.0`.
- **Volgende sessie:** Committen & pushen van `V2-VON` en `docs/reader.html` naar GitHub + eventueel uitbreiden van `annotations.json`.
"""
Path("PROJECT_STATE.md").write_text(state_md, encoding="utf-8")
print("[OK] PROJECT_STATE.md bijgewerkt.")

# 3. Verplaats alle eenmalige hulpscripts naar 03_scripts_en_data/archief/
archief = Path("03_scripts_en_data/archief")
archief.mkdir(parents=True, exist_ok=True)
verplaatst = 0
for f in root.glob("*.py"):
    if f.name != "wrap_up_session.py":
        shutil.move(str(f), str(archief / f.name))
        verplaatst += 1
print(f"[OK] {verplaatst} eenmalige hulpscripts opgeborgen in {archief}.")
