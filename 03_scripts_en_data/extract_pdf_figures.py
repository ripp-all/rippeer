"""
Universele RipPeer PDF-Figure Extractor
Gebruik:
  python 03_scripts_en_data/extract_pdf_figures.py --tex-dir 01_scaffold_of_witan --manifest pad/naar/manifest.json
"""
import argparse
import json
import re
from pathlib import Path

import fitz  # PyMuPDF


def parse_aux_figures(tex_dir: Path) -> dict[str, tuple[str, int]]:
    """Retourneert {label: (fig_nummer, pagina_nummer_1_based)} uit .aux bestanden."""
    mapping = {}
    for aux in tex_dir.rglob("*.aux"):
        txt = aux.read_text(encoding="utf-8", errors="ignore")
        for m in re.finditer(r"\\newlabel\{([^}]+)\}\{\{([^}]*)\}\{([^}]*)\}", txt):
            lbl, num, page = m.group(1), m.group(2).strip(), m.group(3).strip()
            if page.isdigit():
                mapping[lbl] = (num, int(page))
    return mapping


def crop_figure_from_page(page: fitz.Page, fig_num: str, out_png: Path) -> bool:
    """Zoekt 'Figure <fig_num>' op de PDF-pagina en snijdt het diagram erboven uit."""
    rect_page = page.rect
    caption_y = None
    for pat in [f"Figure {fig_num}:", f"Figure {fig_num}.", f"Fig. {fig_num}", f"Figuur {fig_num}"]:
        hits = page.search_for(pat)
        if hits:
            caption_y = hits[0].y0
            break

    # verzamel alle teken- en afbeeldingsblokken op deze pagina
    blocks = page.get_text("dict").get("blocks", [])
    drawings = page.get_drawings()
    boxes = [fitz.Rect(b["bbox"]) for b in blocks if b.get("type") == 1]
    boxes += [fitz.Rect(d["rect"]) for d in drawings if d["rect"].width > 8 and d["rect"].height > 8]

    if caption_y is not None:
        above = [r for r in boxes if r.y1 <= caption_y + 4 and r.y0 >= 36]
        if above:
            union = above[0]
            for r in above[1:]:
                union |= r
            clip = fitz.Rect(
                max(24, union.x0 - 12),
                max(24, union.y0 - 12),
                min(rect_page.width - 24, union.x1 + 12),
                min(caption_y - 2, union.y1 + 8),
            )
            if clip.width > 40 and clip.height > 40:
                pix = page.get_pixmap(dpi=250, clip=clip)
                pix.save(str(out_png))
                return True

    # Fallback: render het middenstuk van de pagina als er geen losse vector-bbox was
    fallback_clip = fitz.Rect(40, 60, rect_page.width - 40, (caption_y - 4) if caption_y else rect_page.height * 0.65)
    pix = page.get_pixmap(dpi=250, clip=fallback_clip)
    pix.save(str(out_png))
    return True


def main():
    parser = argparse.ArgumentParser(description="Knip figuren uit main.pdf op basis van .aux labels en koppel aan manifest.json")
    parser.add_argument("--tex-dir", required=True, help="Map met main.pdf en .aux bestanden")
    parser.add_argument("--manifest", required=True, help="Pad naar manifest.json")
    parser.add_argument("--pdf", default="", help="Optioneel expliciet pad naar .pdf (standaard eerste .pdf in --tex-dir)")
    args = parser.parse_args()

    tex_dir = Path(args.tex_dir)
    manifest_path = Path(args.manifest)
    pdf_path = Path(args.pdf) if args.pdf else next(tex_dir.glob("*.pdf"), None)

    assert pdf_path and pdf_path.exists(), f"Geen PDF gevonden in {tex_dir}"
    assert manifest_path.exists(), f"Manifest niet gevonden: {manifest_path}"

    aux_figs = parse_aux_figures(tex_dir)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assets_dir = manifest_path.parent / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)

    doc = fitz.open(str(pdf_path))
    updated = 0

    for pid, part in manifest.get("parts", {}).items():
        if part.get("type") != "figure":
            continue
        lbl = part.get("label", "")
        if lbl in aux_figs:
            fig_num, page_1 = aux_figs[lbl]
            if 1 <= page_1 <= len(doc):
                out_png = assets_dir / f"{pid}.png"
                if crop_figure_from_page(doc[page_1 - 1], fig_num, out_png):
                    part["src"] = f"works/{manifest.get('workID', 'WORK')}/foundation/assets/{pid}.png"
                    part["figNumber"] = fig_num
                    updated += 1
                    print(f"[OK] {pid} (Figure {fig_num}, p.{page_1}) -> {out_png.name}")

    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[KLAAR] {updated} figuren automatisch uit {pdf_path.name} geknipt en gekoppeld aan {manifest_path}!")


if __name__ == "__main__":
    main()
