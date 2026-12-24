# Project RipPeer — Current Project State & Architecture Anchor

## 1. Platform Architecture & Granularity (*The RipPeer Strip*)
- **Live Domain:** `https://rippeer.com` (hosted via GitHub Pages from `/docs`).
- **The RipPeer Strip (`docs/index.html` + `docs/works/catalog.json`):** Central showcase with live search, **Escalation Stage filter**, **Cards / Compact List** toggle, and the **RipPeer Signature Prints & Merch** showcase.
- **Thematic Cafés:**
  - `exact-theory` (*The Zeta & Number Café*)
  - `nonfiction-history` (*The Witan & History Café*)
  - `literature-fiction` (*The Literature & Genre Café*)
- **The Interactive Workbench (`docs/reader.html`):** Bilingual (`EN | NL`) web reader with *Reader's Notice* banner, direct `#partID` deep-linking, **Workbench ↔ Original PDF** view toggle, MathJax 3 rendering, 4-state figure toggle, *Core Thread* filter, *My Research Track* (`TRK-...`), and the *Proposals* messageboard (`REV-...`) with community flairs.
- **Workbench Studio (`docs/studio.html`):** Browser-based authoring and formatting tool to split manuscripts into addressable `partID`s and export `manifest.json` packages.

## 2. Escalation Ladder & Contemplation Governance
1. **Stage 1 · The Café:** Initial exploratory essays and falsifiable hypotheses (capped at 60 parts per external PR).
2. **Stage 2 · The Workbench:** Granular part-by-part stress-testing on unique `partID`s.
3. **Stage 3 · The Touchstone:** Targeted review by solicited flairs; dead-end threads close after 3 rounds as `Closed — Divergent View`.
4. **Stage 4 · Consolidation (`v1.1`):** Traceable integration of accepted revision proposals.
5. **Stage 5 · Verified Edition:** Community-verified release.
- **Contemplation Friction:** Discord topic lounges enforce Slowmode as a deliberate feature to protect deep human reasoning over knee-jerk reactions.

## 3. Licensing & Sustainability (`AUTHOR_TERMS.md`)
- **Free for Authors & Reviewers:** Zero submission fees or administrative overhead.
- **100% Author Copyright:** Authors retain full ownership alongside a non-exclusive license for **RipPeer Signature Prints & Merch** (attributed with `RipPeer.com · partID`), a *Citaat-only Media Policy* (≤ 45s timestamped external clips), a 24-hour *Notice & Takedown* policy, and a strict ban on primary scripture/text dumps.

## 4. Automated Pipelines & Steward Tooling (`03_scripts_en_data/`)
- `validate_submission.py` + `.github/workflows/validate_rippeer.yml`: Automated Gatekeeper validating `catalog.json`, `manifest.json` schemas, unique `partID`s, MathJax balance, bulk-upload limits (≤ 60 parts), and `AUTHOR_TERMS.md` acceptance.
- `promote_submission.py`: Steward CLI tool that runs Gatekeeper checks, converts Markdown (`EXAMPLE_SUBMISSION.md` format) or `manifest.json` submissions into `docs/works/<WORK_ID>/foundation/`, updates `catalog.json`, and archives processed submissions to `submissions/_promoted/`.
- `ai_journalist.py` + `.github/workflows/ai_journalist.yml`: Autonomous ***UrBits et Orbits*** science journalist posting multi-layered dispatches to Discord (`#daily-digest-press`), equipped with an anti-AI-flooding speed/length contemplation filter and `ALLOWED_SEED_CAFES` scoping.
- `sync_work.py` & `03_pipeline_and_preflight.ipynb`: LaTeX-to-JSON build pipeline and interactive Steward operations notebook.

## 5. Active Works
- **`V2-VON` (*On the Volume of Number*):** Active standalone work at **Stage 2 (The Workbench)** — 12 chapters, 704 unique `partID`s, embedded `document.pdf` toggle, passing all Gatekeeper checks.
