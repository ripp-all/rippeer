import shutil
from pathlib import Path

reader_pad = Path("docs/reader.html")
r_html = reader_pad.read_text(encoding="utf-8")

oud_regel = """div.innerHTML = `<span class="part-tag">${pid}${hasAnn ? '<span class="ann-pill">Explain available</span>' : ''}</span>${body}`;"""
nieuw_regel = """div.innerHTML = `<span class="part-tag">${pid} <button type="button" onclick="event.stopPropagation(); copyPartDeeplink('${pid}')" title="Copy direct link for Discord / GitHub" style="cursor:pointer; background:transparent; border:1px solid #cbd5e1; border-radius:4px; font-size:0.7rem; padding:0px 5px; color:#475569; margin-left:4px;">🔗</button>${hasAnn ? '<span class="ann-pill">Explain available</span>' : ''}</span>${body}`;"""

assert oud_regel in r_html, "Kon de part-tag regel niet vinden in docs/reader.html."
reader_pad.write_text(r_html.replace(oud_regel, nieuw_regel, 1), encoding="utf-8")
print("[OK] 🔗-deeplinkknop toegevoegd aan elke part-tag in docs/reader.html!")

# Berg eerdere eenmalige scripts uit de hoofdmap op in 03_scripts_en_data/archief/
archief = Path("03_scripts_en_data/archief")
archief.mkdir(parents=True, exist_ok=True)
for old_py in [
    "apply_citation_media_policy.py",
    "fix_reader_deeplink_btn.py",
    "patch_reader_link_exact.py",
    "fix_reader_link_smart.py",
]:
    p = Path(old_py)
    if p.exists():
        shutil.move(str(p), str(archief / p.name))
        print(f"[ARCHIEF] {p.name} verplaatst.")
