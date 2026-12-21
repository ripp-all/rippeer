# RipPeer — Review In Parts PEER
### Flagship Foundation v1.0: *On the Volume of Number* (`V2-VON`)

> **Reader's Notice: Unverified Speculative Work · Escalation Stage 2 (The Workbench)**
>
> *On the Volume of Number* is the unverified work of an independent outsider. At first glance, its equations may intimidate non-specialists, while its unconventional leaps may give seasoned mathematicians a cold shiver. That tension is intentional—and it is the exact reason this work is hosted on **RipPeer**.
>
> - **Curious Layperson or Lecturer:** Skip the heavy notation, follow the *Core Thread* and figures, and point out where intuition breaks down or where a clearer analogy is needed.
> - **Mathematician or Physicist:** No proof of perfection is claimed here. Treat this manuscript as a structured hypothesis under stress-test—pick a single `partID` or jump straight to **OMQ (Open Mathematical Questions)** to test where it holds or fails.
>
> *Only after open, part-by-part review will we know whether this turns out to be a genuine insight or a well-documented brain-fart. Both outcomes are a win for honest inquiry.*

---

## How RipPeer Works

1. **Addressable Parts (`partID`):** Every paragraph, equation, figure, and table has a stable hash-based identifier (e.g., `V2-APP-P-f037`).
2. **My Research Track (`TRK-V2-...`):** Readers can pin parts while reading, take structured notes, and export or submit their investigation.
3. **Proposals Messageboard (`REV-V2-...`):** Submitted tracks become immutable revision proposals where contributors—tagged with self-selected community flairs (*Layperson*, *Autodidact*, *Expert*, *Lecturer*, *Scientist*, *Journalist*)—can upvote, add author addenda, reply, or close dead-end threads (*Closed — Divergent View*).
4. **Escalation Ladder:** Works progress transparently from **Stage 1 (The Café)** → **Stage 2 (The Workbench)** → **Stage 3 (The Touchstone)** → **Stage 4 (Consolidation `v1.1`)** → **Stage 5 (Verified Edition)**.

## Local Development

```bash
cd docs
python -m http.server 8000 --bind 127.0.0.1
# Open http://127.0.0
