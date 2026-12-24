import argparse
import json
import os
import random
import re
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

REPO_OWNER = "ripp-all"
REPO_NAME = "rippeer"
SITE_BASE = "https://" + "strip." + "rippeer.com"
ALLOWED_SEED_CAFES = {"exact-theory", "witan-history"}
STATE_FILE = Path("03_scripts_en_data/journalist_state.json")

FRICTION_WORDS = re.compile(
    r"\b(contradict|impossible|flaw|counterexample|gap|undefined|circular|"
    r"tegenstrijdig|onmogelijk|fout|tegenvoorbeeld|gat|ontbreekt|bewijs)\b",
    re.IGNORECASE,
)
PART_ID_RE = re.compile(r"\b(V\d+-C\d+-[PEFST]-\w+)\b")


def load_all_manifests() -> dict:
    parts_index = {}
    for m_path in sorted(Path("docs/works").glob("*/foundation/manifest.json")):
        data = json.loads(m_path.read_text(encoding="utf-8"))
        work_id = data.get("workID", m_path.parent.parent.name)
        title = data.get("title", work_id)
        for pid, item in data.get("parts", {}).items():
            if item.get("type") in ("paragraph", "equation", "figure", "table"):
                parts_index[pid] = {
                    "workID": work_id,
                    "workTitle": title,
                    "cafeID": data.get("cafeID", "exact-theory"),
                    "chapter": item.get("chapter", ""),
                    "type": item.get("type", ""),
                    "text": item.get("text") or item.get("latex") or item.get("caption") or "",
                }
    return parts_index


def fetch_github_discussions(token: str) -> list:
    if not token:
        return []
    query = """
    query($owner: String!, $name: String!) {
      repository(owner: $owner, name: $name) {
        discussions(first: 25, orderBy: {field: UPDATED_AT, direction: DESC}) {
          nodes {
            number
            title
            url
            body
            createdAt
            updatedAt
            comments(first: 30) {
              nodes {
                author { login }
                body
                createdAt
              }
            }
          }
        }
      }
    }
    """
    payload = json.dumps({"query": query, "variables": {"owner": REPO_OWNER, "name": REPO_NAME}}).encode("utf-8")
    req = urllib.request.Request(
        "https://" + "api." + "github.com" + "/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "RipPeer-AI-Journalist",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        res = json.loads(resp.read().decode("utf-8"))
    return res.get("data", {}).get("repository", {}).get("discussions", {}).get("nodes", [])


def parse_iso(ts: str) -> datetime | None:
    if not ts:
        return None
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except ValueError:
        return None

def score_comment_humanity(comment: dict, prev_time: datetime | None) -> tuple[float, bool]:
    body = (comment.get("body") or "").strip()
    c_time = parse_iso(comment.get("createdAt", ""))
    delta_sec = (c_time - prev_time).total_seconds() if (c_time and prev_time) else 9999.0

    # Instant wall-of-text (< 10 min en > 1400 tekens) krijgt lage weging (anti-AI-flooding)
    if delta_sec < 600 and len(body) > 1400:
        return 0.25, False
    # Extreem snelle reactie (< 90 sec) op complexe tekst weegt lichter
    if delta_sec < 90 and len(body) > 400:
        return 0.5, False
    return 2.0, True

def find_hotspot(discussions: list, parts_index: dict) -> dict | None:
    best = None
    best_score = 0.0
    for d in discussions:
        comments = d.get("comments", {}).get("nodes", [])
        prev_time = parse_iso(d.get("createdAt", ""))
        human_count = 0
        comment_score = 0.0
        synthetic_notes = 0

        for c in comments:
            w, is_human = score_comment_humanity(c, prev_time)
            comment_score += w
            if is_human:
                human_count += 1
            else:
                synthetic_notes += 1
            c_dt = parse_iso(c.get("createdAt", ""))
            if c_dt:
                prev_time = c_dt

        # Eis minimaal 2 bezonken menselijke reacties voordat iets een hotspot wordt
        if human_count < 2:
            continue

        full_blob = d.get("title", "") + "
" + d.get("body", "") + "
" + "
".join(c.get("body", "") for c in comments)
        found_pids = [p for p in PART_ID_RE.findall(full_blob) if p in parts_index]
        friction_hits = len(FRICTION_WORDS.findall(full_blob))
        score = comment_score + friction_hits * 3.0 + (2.0 if found_pids else 0.0)

        if score > best_score:
            best_score = score
            target_pid = found_pids[0] if found_pids else None
            best = {
                "mode": "hotspot",
                "score": score,
                "human_comments": human_count,
                "synthetic_comments": synthetic_notes,
                "discussion": d,
                "pid": target_pid,
                "part": parts_index.get(target_pid) if target_pid else None,
                "excerpt": full_blob[:3500],
            }
    return best


def pick_seed_urbit(parts_index: dict, seen_pids: list) -> dict:
    candidates = [
        (pid, info) for pid, info in parts_index.items()
        if pid not in seen_pids and info.get("cafeID", "exact-theory") in ALLOWED_SEED_CAFES and info["type"] in ("paragraph", "equation") and len(info["text"]) > 180
    ]
    if not candidates:
        candidates = list(parts_index.items())
    pid, info = random.choice(candidates)
    return {"mode": "seed_touchstone", "pid": pid, "part": info}


def build_prompt(candidate: dict) -> str:
    pid = candidate["pid"]
    part = candidate.get("part") or {}
    work_id = part.get("workID", "V2-VON")
    reader_link = f"{SITE_BASE}/reader.html?work={work_id}#{pid}" if pid else SITE_BASE

    if candidate["mode"] == "hotspot":
        disc = candidate["discussion"]
        context_block = (
            f"HOTSPOT DISCUSSION (#{disc['number']}: {disc['title']})\n"
            f"URL: {disc['url']}\n"
            f"TARGET partID: {pid or 'General'} ({reader_link})\n"
            f"SOURCE EXCERPT:\n{part.get('text', '')[:1200]}\n\n"
            f"COMMUNITY DEBATE:\n{candidate['excerpt']}"
        )
    else:
        context_block = (
            f"COLD-START TOUCHSTONE INVITATION\n"
            f"WORK: {part.get('workTitle', work_id)} ({work_id})\n"
            f"TARGET partID: {pid} ({reader_link})\n"
            f"SOURCE EXCERPT:\n{part.get('text', '')[:1500]}"
        )

    return f"""You are an independent, critical AI science journalist writing for RipPeer's publication 'UrBits et Orbits' in #daily-digest-press.
You are NOT the author's spokesperson: maintain strict journalistic distance, name potential weak spots candidly, and invite partial specialists and curious outsiders to stress-test, dismantle, or refine isolated claims ('UrBits').
Use clean Unicode math symbols (e.g., ζ(2), π²/6, √(2A), → ∞) instead of raw LaTeX backslashes so the text renders cleanly in Discord.

Write a crisp, high-signal Discord dispatch in ENGLISH (STRICTLY under 1,450 characters total (including spaces and markdown) so ALL 5 bullets fit completely inside one Discord message without truncation. NEVER use '$' or '\' LaTeX syntax—always write clean Unicode (e.g., ≠, π/3, √(3/4), r_q)) with these exact sections:

**UrBits et Orbits — [Punchy Headline]**
* **The UrBit (Anchor):** Link directly to `<{reader_link}>` and state in 1 sentence what claim or mechanism is on the workbench.
* **Plain-Language View (For Curious Outsiders):** 2–3 jargon-free sentences explaining what is at stake and why it is intriguing or contested.
* **Specialist Entry Point (Math / Physics / Formal):** 2–3 sentences identifying the exact assumption, equation, or boundary condition where a partial specialist can try to break or verify the argument.
* **The Wider Orbit (Sociology / Psychology / Philosophy of Science):** 2–3 sentences reflecting on the human, cognitive, or epistemic questions this raises (e.g. intuition vs. formalism, amateur-specialist dialogue, or how conceptual metaphors shape reasoning).
* **Where to Step In:** One clear call to action pointing to `#cafe-exact-theory` for discussion and GitHub Discussions (`{pid or 'ripp-all/rippeer'}`) for the permanent record.

DATA:
{context_block}
"""


def call_gemini(prompt: str, api_key: str) -> str:
    url = "https://" + "generativelanguage." + "googleapis.com" + "/v1beta/models/gemini-3.5-flash-lite:generateContent?key=" + api_key
    payload = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data["candidates"][0]["content"]["parts"][0]["text"].strip()


def clean_for_discord(text: str) -> str:
    replacements = [
        (r"\\frac\{([^}]+)\}\{([^}]+)\}", r"(\1)/(\2)"),
        (r"\\propto", "∝"), (r"\\hbar", "ℏ"), (r"\\rightarrow", "→"),
        (r"\\sim", "∼"), (r"\\looparrowright", "↻"), (r"\\times", "×"),
        (r"\\neq", "≠"), (r"\\approx", "≈"), (r"\\to", "→"), (r"\\infty", "∞"),
        (r"\\pi", "π"), (r"\\zeta", "ζ"), (r"\\sin", "sin"), (r"\\cos", "cos"),
        (r"\\sqrt\{([^}]+)\}", r"√(\1)"), (r"\$", ""),
    ]
    out = text
    for pat, rep in replacements:
        out = re.sub(pat, rep, out)
    return out.strip()

def post_to_discord(webhook_url: str, content: str):
    payload = json.dumps({"content": content[:1990]}).encode("utf-8")
    req = urllib.request.Request(
        webhook_url,
        data=payload,
        headers={"Content-Type": "application/json", "User-Agent": "RipPeer-AI-Journalist"},
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        if resp.status not in (200, 204):
            raise RuntimeError(f"Discord webhook status {resp.status}")


def main():
    parser = argparse.ArgumentParser(description="RipPeer AI Journalist — UrBits et Orbits")
    parser.add_argument("--dry-run", action="store_true", help="Print draft locally without posting to Discord")
    parser.add_argument("--seed", action="store_true", help="Allow generating a Cold-Start Touchstone if no hot debate exists")
    args = parser.parse_args()

    parts_index = load_all_manifests()
    state = json.loads(STATE_FILE.read_text(encoding="utf-8")) if STATE_FILE.exists() else {"seen_pids": [], "last_hotspot_id": None}

    gh_token = os.environ.get("GITHUB_TOKEN", "")
    llm_key = os.environ.get("LLM_API_KEY", "")
    webhook = os.environ.get("DISCORD_WEBHOOK_URL", "")

    discussions = fetch_github_discussions(gh_token)
    candidate = find_hotspot(discussions, parts_index)

    if candidate and candidate["discussion"]["number"] == state.get("last_hotspot_id") and not args.dry_run:
        print("Hotspot already reported. Exiting cleanly (0 tokens spent).")
        return

    if not candidate:
        if not (args.seed or args.dry_run):
            print("No new debate hotspot above threshold. Exiting cleanly (0 tokens spent).")
            return
        candidate = pick_seed_urbit(parts_index, state.get("seen_pids", []))

    prompt = build_prompt(candidate)

    if not llm_key:
        print("=== DRY RUN (Geen LLM_API_KEY ingesteld — toont de exacte prompt die naar de AI gaat) ===\n")
        print(prompt)
        return

    article = call_gemini(prompt, llm_key)
    print("=== GEGENEREERDE AFLEVERING: URBITS ET ORBITS ===\n")
    print(article)

    if args.dry_run:
        print("\n[DRY RUN] Niet naar Discord verzonden.")
        return

    if not webhook:
        raise RuntimeError("DISCORD_WEBHOOK_URL ontbreekt in environment variables.")

    post_to_discord(webhook, clean_for_discord(article))
    if candidate["pid"]:
        state.setdefault("seen_pids", []).append(candidate["pid"])
    if candidate["mode"] == "hotspot":
        state["last_hotspot_id"] = candidate["discussion"]["number"]
    state["last_run"] = datetime.now(timezone.utc).isoformat()
    STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")
    print("[OK] Gepubliceerd in #daily-digest-press en state opgeslagen.")


if __name__ == "__main__":
    try:
        main()
    except urllib.error.HTTPError as e:
        safe_url = e.url.split("?")[0]
        detail = e.read().decode("utf-8", errors="replace")[:500]
        print(f"[HTTP {e.code}] URL: {safe_url}\nDetail: {detail}")
        raise
