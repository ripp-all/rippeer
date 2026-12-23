import shutil
from pathlib import Path

DISCORD_INVITE = "https://discord.gg"  # <-- Plak de link nadat het vinkje aanstaat

idx_pad = Path("docs/index.html")
html = idx_pad.read_text(encoding="utf-8")
assert 'href="https://discord.com"' in html, "Kon de tijdelijke discord.com link niet vinden in docs/index.html."

idx_pad.write_text(html.replace('href="https://discord.com"', f'href="{DISCORD_INVITE}"', 1), encoding="utf-8")
print(f"[OK] Ripp-All werkserver gekoppeld in docs/index.html: {DISCORD_INVITE}")

# Berg dit script en eventuele losse hulpscriptjes op in 03_scripts_en_data/archief/
archief = Path("03_scripts_en_data/archief")
archief.mkdir(parents=True, exist_ok=True)
for old_py in ["enable_strip_subdomain.py", "set_discord_invite.py"]:
    p = Path(old_py)
    if p.exists():
        shutil.move(str(p), str(archief / p.name))
