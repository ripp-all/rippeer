import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

MAX_WORK_MB = 50.0
MAX_CLIP_SECONDS = 45
FORBIDDEN_MEDIA_EXTS = {".mp4", ".mov", ".avi", ".mkv", ".webm", ".mp3", ".wav", ".flac", ".ogg", ".m4a"}
ALLOWED_VIDEO_HOSTS = ("youtube.com", "youtube.com", "youtube.com", "youtu.be", "youtube-nocookie.com")

def parse_timestamp_sec(ts: str) -> int | None:
    if not isinstance(ts, str):
        return None
    parts = ts.strip().split(":")
    if len(parts) == 2 and all(p.isdigit() for p in parts):
        return int(parts[0]) * 60 + int(parts[1])
    if len(parts) == 3 and all(p.isdigit() for p in parts):
        return int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2])
    return None

FORBIDDEN_HTML = re.compile(r"<\s*(script|iframe|object|embed|form)\b", re.IGNORECASE)
ALLOWED_STAGES = {
    "Stage 1 · The Café",
    "Stage 2 · The Workbench",
    "Stage 3 · The Touchstone",
    "Stage 4 · Consolidation",
    "Stage 5 · Verified Edition",
}


def check_balanced_math(text: str) -> list[str]:
    issues = []
    cleaned = text.replace("\\$", "")
    if cleaned.count("$$") % 2 != 0:
        issues.append("Ongebalanceerde display-math ($$) aangetroffen.")
    no_display = re.sub(r"\$\$.*?\$\$", "", cleaned, flags=re.DOTALL)
    if no_display.count("$") % 2 != 0:
        issues.append("Ongebalanceerde inline-math ($) aangetroffen.")
    return issues



HISTORICAL_TERMS = (
    "Euler", "Riemann", "Bernoulli", "Euclid", "Archimedes", "Gauss",
    "Leibniz", "Newton", "Pythagoras", "Fermat", "Ramanujan", "Dirichlet", "Basel"
)

def _clean_words(text: str) -> list[str]:
    t = re.sub(r"\$\$?[^$]+\$\$?", " MATH ", text)
    t = re.sub(r"\\[a-zA-Z]+\{([^}]*)\}", r" \1 ", t)
    t = re.sub(r"\\[a-zA-Z]+", " ", t)
    t = re.sub(r"[^a-zA-Z0-9\s-]", " ", t).lower()
    return [w for w in t.split() if len(w) > 1]

def _five_grams(words: list[str]) -> set[tuple[str, ...]]:
    if len(words) < 5:
        return set()
    return {tuple(words[i:i+5]) for i in range(len(words) - 4)}

def build_existing_corpus_index() -> list[tuple[str, str, set[tuple[str, ...]]]]:
    corpus = []
    for m_file in Path("docs/works").rglob("manifest.json"):
        try:
            m_data = json.loads(m_file.read_text(encoding="utf-8"))
            w_id = m_data.get("workID", m_file.parent.parent.name)
            for pid, p_obj in (m_data.get("parts") or {}).items():
                if p_obj.get("type") == "paragraph":
                    grams = _five_grams(_clean_words(p_obj.get("text", "")))
                    if len(grams) >= 8:
                        corpus.append((w_id, pid, grams))
        except Exception:
            continue
    return corpus

def check_originality_and_refs(sub_path: Path, body: str, work_id: str, corpus: list) -> tuple[list[str], list[str]]:
    errs, warns = [], []
    paras = [p.strip() for p in re.split(r"\n\s*\n", body) if len(p.strip()) > 60 and not p.strip().startswith("#")]

    # A. Interne 5-gram plagiaatcheck tegen andere werken op RipPeer
    for idx, para in enumerate(paras, 1):
        g_new = _five_grams(_clean_words(para))
        if len(g_new) < 8:
            continue
        for other_work, other_pid, g_old in corpus:
            if other_work == work_id:
                continue
            inter = len(g_new & g_old)
            if inter > 0:
                sim = inter / len(g_new | g_old)
                if sim >= 0.35:
                    errs.append(
                        f"[{sub_path.name}] Alinea {idx} heeft {sim*100:.0f}% tekstuele overlap met bestaand werk '{other_work}' ({other_pid}). Citeer expliciet of herschrijf."
                    )

    # B. Referentie-check bij historische stellingen
    mentioned = [t for t in HISTORICAL_TERMS if re.search(rf"\b{t}\b", body)]
    has_refs = bool(re.search(r"(?im)^#+\s*(references|bibliography|sources)|\\cite\{|\[\d+\]", body))
    if mentioned and not has_refs:
        warns.append(
            f"[{sub_path.name}] Noemt historische ankers ({', '.join(mentioned[:5])}) zonder '## References'-sectie of bronverwijzing."
        )

    # C. Print 3 karakteristieke Steward-verificatiezinnen voor nieuwe inzendingen
    if sub_path.name != "EXAMPLE_SUBMISSION.md":
        zinnen = [
            z.strip() for z in re.split(r"(?<=[.!?])\s+", re.sub(r"\$\$?[^$]+\$\$?", "", body))
            if 70 <= len(z.strip()) <= 200 and not z.strip().startswith("#")
        ]
        zinnen.sort(key=len, reverse=True)
        if zinnen:
            print(f"[STEWARD-FINGERPRINTS] {sub_path.name} — top verificatiezinnen:")
            for z in zinnen[:3]:
                print(f'   -> "{z}"')

    return errs, warns

def validate_manifest_file(manifest_path: Path, seen_global_pids: set[str], parked_works: set[str]) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    if not manifest_path.exists():
        return [f"Manifest ontbreekt: {manifest_path}"], warnings

    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"Ongeldige JSON in {manifest_path}: {exc}"], warnings

    work_dir = manifest_path.parent.parent
    work_id = data.get("workID") or data.get("id") or work_dir.name

    if work_id in parked_works or data.get("status") == "parked":
        print(f"[SKIP] {work_id}: Geparkeerd werk (Coming Soon) overgeslagen.")
        return errors, warnings

    all_files = [f for f in work_dir.rglob("*") if f.is_file()]
    for f in all_files:
        if f.suffix.lower() in FORBIDDEN_MEDIA_EXTS:
            errors.append(f"[{work_id}] Verboden audio/videobestand '{f.name}' gevonden — gebruik uitsluitend timestamped 'media_ref' citaten.")
    total_bytes = sum(f.stat().st_size for f in all_files)
    total_mb = total_bytes / (1024 * 1024)
    if total_mb > MAX_WORK_MB:
        errors.append(f"[{work_id}] Totale grootte ({total_mb:.2f} MB) overschrijdt limiet van {MAX_WORK_MB} MB.")

    chapters = data.get("chapters")
    if not isinstance(chapters, list) or not chapters:
        errors.append(f"[{work_id}] Geen geldige 'chapters'-lijst gevonden in manifest.")
        return errors, warnings

    valid_ch_codes = {ch.get("code") or ch.get("id") for ch in chapters if isinstance(ch, dict)}

    # Verzamel alle onderdelen: dict of list op top-level 'parts', plus eventueel geneste 'ch["parts"]'
    all_parts: list[dict] = []
    top_parts = data.get("parts")
    if isinstance(top_parts, dict):
        for k, v in top_parts.items():
            item = dict(v) if isinstance(v, dict) else {"text": str(v)}
            item.setdefault("partID", k)
            all_parts.append(item)
    elif isinstance(top_parts, list):
        all_parts.extend(top_parts)
    for ch in chapters:
        if isinstance(ch, dict) and isinstance(ch.get("parts"), list):
            all_parts.extend(ch["parts"])

    if not all_parts:
        errors.append(f"[{work_id}] Manifest bevat 0 onderdelen ('parts').")
        return errors, warnings

    seen_local_pids: set[str] = set()
    long_paras = 0

    for p in all_parts:
        pid = p.get("partID") or p.get("id")
        if not pid:
            errors.append(f"[{work_id}] Onderdeel zonder partID aangetroffen.")
            continue

        if pid in seen_local_pids:
            errors.append(f"[{work_id}] Dubbele partID binnen werk: '{pid}'.")
        if pid in seen_global_pids:
            errors.append(f"[{work_id}] Globale botsing op partID: '{pid}' bestaat al in een ander werk.")
        seen_local_pids.add(pid)
        seen_global_pids.add(pid)

        ch_ref = p.get("chapter") or p.get("chapterCode")
        if ch_ref and valid_ch_codes and ch_ref not in valid_ch_codes:
            errors.append(f"[{work_id}] {pid} verwijst naar onbekend hoofdstuk '{ch_ref}'.")

        text = str(p.get("text") or p.get("content") or p.get("latex") or "")
        if FORBIDDEN_HTML.search(text):
            errors.append(f"[{work_id}] Verboden HTML-tag gevonden in {pid}.")

        for m_err in check_balanced_math(text):
            warnings.append(f"[{work_id}] {pid}: {m_err}")

        word_count = len(text.split())
        ptype = p.get("type") or p.get("kind") or "P"
        if word_count > 180 and ptype in ("P", "paragraph", "text"):
            long_paras += 1

        if ptype == "media_ref":
            src_url = str(p.get("source_url") or "")
            if not any(h in src_url.lower() for h in ALLOWED_VIDEO_HOSTS):
                errors.append(f"[{work_id}] {pid} (media_ref) moet verwijzen naar een geldige YouTube-URL.")
            s_sec = parse_timestamp_sec(str(p.get("start_time") or ""))
            e_sec = parse_timestamp_sec(str(p.get("end_time") or ""))
            if s_sec is None or e_sec is None or e_sec <= s_sec:
                errors.append(f"[{work_id}] {pid} (media_ref) heeft ongeldige start_time/end_time (gebruik MM:SS).")
            elif (e_sec - s_sec) > MAX_CLIP_SECONDS:
                errors.append(f"[{work_id}] {pid} (media_ref) duurt {e_sec - s_sec}s — maximum is {MAX_CLIP_SECONDS}s (fair-use citaatlimiet).")
            if len(str(p.get("caption") or "").strip()) < 12:
                errors.append(f"[{work_id}] {pid} (media_ref) mist een inhoudelijke citaat-toelichting ('caption').")

        media_rel = p.get("rendered_img") or p.get("image") or p.get("asset") or p.get("src")
        if media_rel and not str(media_rel).startswith(("http://", "https://", "data:")):
            candidates = [
                manifest_path.parent / media_rel,
                work_dir / media_rel,
                Path("docs") / media_rel,
            ]
            if not any(c.exists() for c in candidates):
                errors.append(f"[{work_id}] {pid} verwijst naar ontbrekend asset: '{media_rel}'.")

    if long_paras:
        warnings.append(f"[{work_id}] {long_paras} lange alinea('s) (>180 woorden) gevonden — tip voor Studio split-advies.")

    print(f"[INFO] {work_id}: {len(chapters)} hoofdstukken, {len(all_parts)} unieke partID's gecontroleerd ({total_mb:.2f} MB).")
    return errors, warnings


def validate_catalog(catalog_path: Path) -> tuple[list[str], list[str], set[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    parked_works: set[str] = set()

    if not catalog_path.exists():
        return [f"Catalogus niet gevonden: {catalog_path}"], warnings, parked_works

    try:
        cat = json.loads(catalog_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"Ongeldige JSON in {catalog_path}: {exc}"], warnings, parked_works

    cafe_ids = {c["id"] for c in cat.get("cafes", []) if "id" in c}
    seen_works: set[str] = set()

    for bar in cat.get("bars", []):
        wid = bar.get("workID", "<onbekend>")
        if wid in seen_works:
            errors.append(f"[catalog] Dubbele workID '{wid}' in bars.")
        seen_works.add(wid)

        if bar.get("status") == "parked":
            parked_works.add(wid)

        if bar.get("cafeID") not in cafe_ids:
            errors.append(f"[catalog] Bar '{wid}' verwijst naar onbekend cafeID '{bar.get('cafeID')}'.")

        stage = bar.get("stage", "")
        if not any(stage.startswith(s.split(" · ")[0]) for s in ALLOWED_STAGES):
            warnings.append(f"[catalog] Bar '{wid}' heeft een afwijkende stage-aanduiding: '{stage}'.")

    return errors, warnings, parked_works


def validate_raw_submission(file_path: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    if not file_path.exists():
        return [f"Inzendingsbestand niet gevonden: {file_path}"], warnings

    raw = file_path.read_text(encoding="utf-8")
    if FORBIDDEN_HTML.search(raw):
        errors.append(f"[{file_path.name}] Verboden HTML-tag aangetroffen.")

    if file_path.suffix.lower() == ".md":
        if not raw.startswith("---"):
            errors.append(f"[{file_path.name}] Markdown-inzending mist YAML-frontmatter (--- ... ---) bovenaan.")
        else:
            parts = raw.split("---", 2)
            if len(parts) < 3:
                errors.append(f"[{file_path.name}] Onvolledige YAML-frontmatter sluiting (---).")
            else:
                meta = parts[1]
                for req_key in ("workID:", "cafeID:", "title:", "acceptedAuthorTerms: true"):
                    if req_key not in meta:
                        errors.append(f"[{file_path.name}] Verplicht frontmatter-veld ontbreekt: '{req_key}'.")
                body = parts[2].strip()
                paras = [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip()]
                if not paras:
                    errors.append(f"[{file_path.name}] Geen inhoudelijke alinea's gevonden na frontmatter.")
                for idx, para in enumerate(paras, 1):
                    for m_err in check_balanced_math(para):
                        errors.append(f"[{file_path.name}] Blok #{idx}: {m_err}")
                    wc = len(para.split())
                    if wc > 180:
                        warnings.append(f"[{file_path.name}] Blok #{idx} telt {wc} woorden — advies: splits op voor scherpere part-review.")

    elif file_path.suffix.lower() == ".tex":
        for m_err in check_balanced_math(raw):
            errors.append(f"[{file_path.name}] {m_err}")
        if "\\begin{document}" in raw and "\\end{document}" not in raw:
            errors.append(f"[{file_path.name}] \\begin{document} zonder sluitende \\end{document}.")
    else:
        warnings.append(f"[{file_path.name}] Onbekend extensietype '{file_path.suffix}'; alleen basis-veiligheidscheck uitgevoerd.")

    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description="RipPeer Submission & Manifest Validator")
    parser.add_argument("--file", type=Path, help="Valideer een losse .md, .tex of manifest.json inzending")
    args = parser.parse_args()

    all_errors: list[str] = []
    all_warnings: list[str] = []
    seen_global_pids: set[str] = set()
    parked_works: set[str] = set()

    cat_pad = Path("docs/works/catalog.json")
    if cat_pad.exists():
        e, w, parked_works = validate_catalog(cat_pad)
        all_errors.extend(e)
        all_warnings.extend(w)

    if args.file:
        if args.file.name == "manifest.json":
            e, w = validate_manifest_file(args.file, seen_global_pids, parked_works)
        else:
            e, w = validate_raw_submission(args.file)
        all_errors.extend(e)
        all_warnings.extend(w)
    else:
        manifests = sorted(Path("docs/works").glob("*/foundation/manifest.json"))
        if not manifests:
            all_warnings.append("Geen foundation/manifest.json bestanden gevonden onder docs/works/.")
        for m_pad in manifests:
            e, w = validate_manifest_file(m_pad, seen_global_pids, parked_works)
            all_errors.extend(e)
            all_warnings.extend(w)

        sub_dir = Path("submissions")
        if sub_dir.exists():
            for sub_file in sorted(sub_dir.rglob("*")):
                if sub_file.is_file() and sub_file.suffix.lower() in (".md", ".tex"):
                    e, w = validate_raw_submission(sub_file)
                    all_errors.extend(e)
                    all_warnings.extend(w)

    for w in all_warnings:
        print(f"[WARN] {w}")


    corpus_index = build_existing_corpus_index()
    sub_dir = Path("submissions")
    if sub_dir.exists():
        for sf in sorted(sub_dir.glob("*.md")):
            raw_txt = sf.read_text(encoding="utf-8")
            m_wid = re.search(r"(?m)^workID:\s*([A-Za-z0-9_-]+)", raw_txt)
            w_id = m_wid.group(1) if m_wid else sf.stem
            body_part = raw_txt.split("---", 2)[-1] if raw_txt.startswith("---") and raw_txt.count("---") >= 2 else raw_txt
            o_errs, o_warns = check_originality_and_refs(sf, body_part, w_id, corpus_index)
            all_errors.extend(o_errs)
            for w in o_warns:
                print(f"[WARN] {w}")

    if all_errors:
        for err in all_errors:
            print(f"[FAIL] {err}", file=sys.stderr)
        print(f"\nValidatie MISLUKT met {len(all_errors)} fout(en).", file=sys.stderr)
        return 1

    print("\n[PASS] Alle RipPeer-validaties zijn geslaagd!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

MAX_SUBMISSION_PARTS = 60

def check_bulk_limit(target_path: Path) -> None:
    if target_path.name == "EXAMPLE_SUBMISSION.md":
        return
    for mf in target_path.rglob("manifest.json") if target_path.is_dir() else []:
        data = json.loads(mf.read_text(encoding="utf-8"))
        part_count = len(data.get("parts", {}))
        if part_count > MAX_SUBMISSION_PARTS:
            raise ValueError(
                f"Inzending bevat {part_count} parts (limiet voor externe PR's is {MAX_SUBMISSION_PARTS}). "
                "Splits grote werken op in compacte, falsifieerbare deelhoofdstukken."
            )
    md_files = [target_path] if target_path.is_file() and target_path.suffix == ".md" else list(target_path.rglob("*.md"))
    for md in md_files:
        if md.name.upper() == "AUTHOR_TERMS.MD":
            continue
        blocks = [b for b in md.read_text(encoding="utf-8").split("\n\n") if b.strip() and not b.strip().startswith("#")]
        if len(blocks) > MAX_SUBMISSION_PARTS:
            raise ValueError(
                f"{md.name} telt {len(blocks)} tekstblokken (limiet is {MAX_SUBMISSION_PARTS}). "
                "RipPeer accepteert geen bulkuploads van volledige bronteksten."
            )
