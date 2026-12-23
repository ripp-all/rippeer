import argparse
import json
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

SUBMISSIONS_DIR = Path("submissions")
WORKS_DIR = Path("docs/works")
CATALOG_FILE = WORKS_DIR / "catalog.json"
VALIDATOR_SCRIPT = Path("03_scripts_en_data/validate_submission.py")


def find_manifest(sub_path: Path) -> Path:
    for c in [sub_path / "foundation" / "manifest.json", sub_path / "manifest.json"]:
        if c.exists():
            return c
    found = list(sub_path.rglob("manifest.json"))
    if not found:
        raise FileNotFoundError(f"Geen manifest.json gevonden in {sub_path}")
    return found[0]


def run_gatekeeper(sub_path: Path) -> None:
    if not VALIDATOR_SCRIPT.exists():
        print("[WARN] validate_submission.py niet gevonden; gatekeeper-check overgeslagen.")
        return
    print(f"[CHECK] Gatekeeper draaien op {sub_path}...")
    res = subprocess.run([sys.executable, str(VALIDATOR_SCRIPT), str(sub_path)], text=True)
    if res.returncode != 0:
        raise RuntimeError("Gatekeeper-validatie gefaald! Promotie afgebroken.")
    print("[OK] Gatekeeper-validatie geslaagd.")


def update_catalog(manifest: dict, work_id: str) -> None:
    WORKS_DIR.mkdir(parents=True, exist_ok=True)
    catalog = json.loads(CATALOG_FILE.read_text(encoding="utf-8")) if CATALOG_FILE.exists() else {"works": []}

    entry = {
        "workID": work_id,
        "title": manifest.get("title", work_id),
        "subtitle": manifest.get("subtitle", ""),
        "authors": manifest.get("authors", []),
        "cafe": manifest.get("cafe", "The Zeta & Number Café"),
        "stage": manifest.get("stage", "Stage 2 · The Workbench"),
        "version": manifest.get("version", "v1.0"),
        "partCount": len(manifest.get("parts", {})),
        "promotedAt": datetime.now(timezone.utc).isoformat(),
        "readerUrl": f"reader.html?work={work_id}",
    }

    works = [w for w in catalog.get("works", []) if w.get("workID") != work_id]
    works.append(entry)
    catalog["works"] = works
    CATALOG_FILE.write_text(json.dumps(catalog, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[OK] Werk '{work_id}' geregistreerd in {CATALOG_FILE}.")


def promote(sub_folder_name: str, skip_check: bool = False, keep_source: bool = False) -> None:
    sub_path = Path(sub_folder_name)
    if not sub_path.exists():
        sub_path = SUBMISSIONS_DIR / sub_folder_name
    if not sub_path.exists() or not sub_path.is_dir():
        raise FileNotFoundError(f"Inzendingsmap niet gevonden: {sub_folder_name}")

    if not skip_check:
        run_gatekeeper(sub_path)

    manifest_path = find_manifest(sub_path)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    work_id = manifest.get("workID")
    if not work_id:
        raise ValueError("manifest.json mist een geldig 'workID' veld.")

    target_foundation = WORKS_DIR / work_id / "foundation"
    target_foundation.mkdir(parents=True, exist_ok=True)

    source_root = manifest_path.parent
    shutil.copy2(manifest_path, target_foundation / "manifest.json")
    for asset_dir_name in ["assets", "figures", "images", "media"]:
        src_assets = source_root / asset_dir_name
        if src_assets.exists() and src_assets.is_dir():
            dst_assets = target_foundation / asset_dir_name
            if dst_assets.exists():
                shutil.rmtree(dst_assets)
            shutil.copytree(src_assets, dst_assets)
            print(f"[OK] Assets gekopieerd naar {dst_assets}")

    print(f"[OK] Live manifest geplaatst op: {target_foundation / 'manifest.json'}")
    update_catalog(manifest, work_id)

    if not keep_source:
        promoted_archive = SUBMISSIONS_DIR / "_promoted"
        promoted_archive.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        dest_archive = promoted_archive / f"{sub_path.name}_{stamp}"
        shutil.move(str(sub_path), str(dest_archive))
        print(f"[ARCHIEF] Verwerkte inzending verplaatst naar: {dest_archive}")

    print(f"\n[KLAAR] '{work_id}' staat klaar voor publicatie!")
    print(f" -> Test lokaal: docs/reader.html?work={work_id}")
    print(" -> Push via VS Code (Commit & Sync Changes) om hem live te zetten op rippeer.com.")


def main():
    parser = argparse.ArgumentParser(description="Promoveer een goedgekeurde RipPeer-inzending uit submissions/ naar docs/works/")
    parser.add_argument("submission", help="Naam of pad van de map in submissions/ (bijv. V3-NEW-WORK)")
    parser.add_argument("--skip-check", action="store_true", help="Sla validate_submission.py over")
    parser.add_argument("--keep-source", action="store_true", help="Laat de bronmap in submissions/ staan")
    args = parser.parse_args()
    promote(args.submission, skip_check=args.skip_check, keep_source=args.keep_source)


if __name__ == "__main__":
    main()
