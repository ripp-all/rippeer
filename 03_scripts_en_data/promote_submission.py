import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

SUBMISSIONS_DIR = Path("submissions")
WORKS_DIR = Path("docs/works")
CATALOG_FILE = WORKS_DIR / "catalog.json"
VALIDATOR_SCRIPT = Path("03_scripts_en_data/validate_submission.py")


def short_hash(text: str) -> str:
    return hashlib.sha1(text.strip().encode("utf-8")).hexdigest()[:4]


def parse_frontmatter(md_text: str) -> tuple[dict, str]:
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", md_text, flags=re.DOTALL)
    if not m:
        return {}, md_text
    raw_yaml, body = m.group(1), m.group(2)
    meta = {}
    current_list_key = None
    for line in raw_yaml.splitlines():
        if not line.strip():
            continue
        if line.lstrip().startswith("- ") and current_list_key:
            meta[current_list_key].append(line.lstrip()[2:].strip().strip('"').strip("'"))
            continue
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            k = k.strip()
            v = v.strip()
            if not v:
                meta[k] = []
                current_list_key = k
            else:
                current_list_key = None
                if v.lower() in ("true", "false"):
                    meta[k] = v.lower() == "true"
                else:
                    meta[k] = v.strip('"').strip("'")
    return meta, body


def md_to_manifest(md_path: Path) -> dict:
    raw = md_path.read_text(encoding="utf-8")
    meta, body = parse_frontmatter(raw)
    work_id = meta.get("workID") or md_path.stem.upper()
    prefix = work_id.split("-")[0] if "-" in work_id else work_id

    if meta.get("acceptedAuthorTerms") is not True:
        raise ValueError(f"acceptedAuthorTerms is niet 'true' in {md_path.name}")

    chapters = []
    parts = {}
    current_ch_id = f"{prefix}-C01"
    current_ch_title = "Section 1"
    ch_num = 0

    blocks = re.split(r"\n\s*\n", body.strip())
    for blk in blocks:
        blk = blk.strip()
        if not blk:
            continue
        if blk.startswith("# "):
            ch_num += 1
            current_ch_id = f"{prefix}-C{ch_num:02d}"
            current_ch_title = blk[2:].strip()
            chapters.append({"id": current_ch_id, "title": current_ch_title})
            continue
        if not chapters:
            ch_num = 1
            chapters.append({"id": current_ch_id, "title": current_ch_title})

        if blk.startswith("$$") and blk.endswith("$$"):
            latex = blk[2:-2].strip()
            pid = f"{current_ch_id}-E-{short_hash(latex)}"
            parts[pid] = {
                "partID": pid,
                "chapter": current_ch_id,
                "type": "equation",
                "latex": latex,
            }
        else:
            pid = f"{current_ch_id}-P-{short_hash(blk)}"
            parts[pid] = {
                "partID": pid,
                "chapter": current_ch_id,
                "type": "paragraph",
                "text": blk,
            }

    author = meta.get("author", "Anonymous Steward Contributor")
    return {
        "workID": work_id,
        "cafeID": meta.get("cafeID", "exact-theory"),
        "title": meta.get("title", work_id),
        "subtitle": meta.get("subtitle", ""),
        "authors": [author] if isinstance(author, str) else author,
        "stage": meta.get("stage", "Stage 1 · The Café"),
        "onTheTable": meta.get("onTheTable", ""),
        "solicitingFlairs": meta.get("solicitingFlairs", []),
        "version": "v1.0",
        "chapters": chapters,
        "parts": parts,
    }


def load_or_build_manifest(sub_path: Path) -> tuple[dict, Path]:
    if sub_path.is_file() and sub_path.suffix.lower() == ".md":
        return md_to_manifest(sub_path), sub_path.parent

    for c in [sub_path / "foundation" / "manifest.json", sub_path / "manifest.json"]:
        if c.exists():
            return json.loads(c.read_text(encoding="utf-8")), c.parent

    found_json = list(sub_path.rglob("manifest.json"))
    if found_json:
        return json.loads(found_json[0].read_text(encoding="utf-8")), found_json[0].parent

    found_md = [p for p in sub_path.rglob("*.md") if p.name.upper() != "AUTHOR_TERMS.MD"]
    if found_md:
        print(f"[INFO] Geen manifest.json gevonden; converteer Markdown automatisch: {found_md[0].name}")
        return md_to_manifest(found_md[0]), found_md[0].parent

    raise FileNotFoundError(f"Geen manifest.json of bruikbaar .md-bestand gevonden in {sub_path}")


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
        "cafeID": manifest.get("cafeID", "exact-theory"),
        "stage": manifest.get("stage", "Stage 1 · The Café"),
        "version": manifest.get("version", "v1.0"),
        "partCount": len(manifest.get("parts", {})),
        "promotedAt": datetime.now(timezone.utc).isoformat(),
        "readerUrl": f"reader.html?work={work_id}",
    }

    works = [w for w in catalog.get("works", []) if w.get("workID") != work_id]
    works.append(entry)
    catalog["works"] = works
    CATALOG_FILE.write_text(json.dumps(catalog, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[OK] Werk '{work_id}' geregistreerd in {CATALOG_FILE} ({entry['partCount']} parts).")


def promote(sub_target: str, skip_check: bool = False, keep_source: bool = False, dry_run: bool = False) -> None:
    sub_path = Path(sub_target)
    if not sub_path.exists():
        sub_path = SUBMISSIONS_DIR / sub_target
    if not sub_path.exists():
        raise FileNotFoundError(f"Inzending niet gevonden: {sub_target}")

    if not skip_check:
        run_gatekeeper(sub_path)

    manifest, source_root = load_or_build_manifest(sub_path)
    work_id = manifest.get("workID")
    if not work_id:
        raise ValueError("Manifest mist een geldig 'workID' veld.")

    if dry_run:
        print(f"[DRY RUN] '{work_id}' succesvol opgebouwd met {len(manifest.get('parts', {}))} parts. Geen bestanden geschreven.")
        return

    target_foundation = WORKS_DIR / work_id / "foundation"
    target_foundation.mkdir(parents=True, exist_ok=True)
    (target_foundation / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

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

    if not keep_source and sub_path.name != "EXAMPLE_SUBMISSION.md":
        promoted_archive = SUBMISSIONS_DIR / "_promoted"
        promoted_archive.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        dest_archive = promoted_archive / f"{sub_path.name}_{stamp}"
        shutil.move(str(sub_path), str(dest_archive))
        print(f"[ARCHIEF] Verwerkte inzending verplaatst naar: {dest_archive}")

    print(f"\n[KLAAR] '{work_id}' staat klaar! Test met: docs/reader.html?work={work_id}")


def main():
    parser = argparse.ArgumentParser(description="Promoveer een goedgekeurde RipPeer-inzending (manifest.json of .md) naar docs/works/")
    parser.add_argument("submission", help="Mapnaam of .md-bestand in submissions/ (bijv. V3-NEW-WORK)")
    parser.add_argument("--skip-check", action="store_true", help="Sla validate_submission.py over")
    parser.add_argument("--keep-source", action="store_true", help="Laat het bronbestand in submissions/ staan")
    parser.add_argument("--dry-run", action="store_true", help="Test de conversie en gatekeeper zonder bestanden te schrijven")
    args = parser.parse_args()
    promote(args.submission, skip_check=args.skip_check, keep_source=args.keep_source, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
