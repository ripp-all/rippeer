---
workID: V3-EXM
cafeID: exact-theory
title: "Example Submission: Short Notes on Prime Gaps"
subtitle: "A minimal template demonstrating RipPeer part-level structure"
author: "Your Name or Pseudonym"
stage: "Stage 1 · The Café"
solicitingFlairs:
  - Autodidact
  - Scientist
  - Layperson
onTheTable: "Does the heuristic bound in Section 2 hold for all intervals below 10^9?"
acceptedAuthorTerms: true
---

# Section 1 · Introduction & Core Question

Keep each paragraph focused on one self-contained claim (ideally under 160 words). When RipPeer converts your submission into a Workbench manifest, every paragraph and equation receives a permanent, addressable `partID` so reviewers can target their feedback with surgical precision.

Consider the normalized prime gap ratio for consecutive primes $p_n$ and $p_{n+1}$:

$$g_n = \frac{p_{n+1} - p_n}{\ln p_n}$$

Reviewers with the **Autodidact** or **Scientist** flair can attach counterexamples, proofs, or alternative derivations directly to this formula's `partID`.

# Section 2 · External Citation Clip Example (Citaat-only Policy)

If your argument references a public lecture or interview, never upload raw video or audio files. Instead, include a timestamped `media_ref` block (maximum **45 seconds**) with an analytical explanation:

- **Type:** `media_ref`
- **Source URL:** `https://youtube.com`
- **Window:** `00:12` – `00:40` (28s)
- **Analytical Rationale:** Brief explanation of why this exact 28-second excerpt supports or challenges the claim above.
