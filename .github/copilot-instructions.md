# RipPeer — Copilot Workspace Instructions

## Project & Architecture
- Static GitHub Pages companion reader (`docs/reader.html`), landing/portal files, and per-work datasets under `docs/works/<WORK_ID>/`.
- Primary active work in local testing: `V2-VON` (`docs/works/V2-VON/foundation/manifest.json`, `reviews/annotations.json`, `reviews/revisions.json`).
- Local-first editing uses `localStorage` overrides (`rippeer_ann_overrides_<WORK_ID>`) with JSON export for repo synchronization.

## Data Schema Rules
- Friction notes on `manifest.parts[pid].friction_note` must preserve these keys when present:
  - `tag` (string)
  - `status` (string, e.g. `open`)
  - `provisional` (boolean)
  - `summary` (string)
  - `test_question` (string)
  - `charge_prompt` (string)
  - `decharge_prompt` (string)
- Always guard `manifestData`, `manifestData.parts`, and `parts[pid]` before reading or mutating `friction_note`.

## Safe Editing Rules for `docs/reader.html`
- Never place loose JavaScript outside `<script>` tags.
- Keep `escAttr` and `_curFn` in scope wherever template literals render `#edit-ann-panel`.
- Prefer delegated event listeners on `#context-box` and `#text-pane` so re-renders (`renderSidebar`, `renderChapterNav`, `selectChapter`) do not drop handlers.
- Keep `onlyFriction` filtering wired in both `renderChapterNav()` and `selectChapter()`, using `ch.code` (not `ch.id`).
- Avoid blind multi-step string replacements without assertions or quick verification.

## Response & Verification Style
- Be concise and concrete; state exact file paths modified.
- Always include a verification check: zero console `ReferenceError`s on hard reload (`Ctrl+Shift+R`), accurate `Having friction notes` count, and working `Save Draft` + `Export JSON`.
