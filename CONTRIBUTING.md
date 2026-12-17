# Contributing to RipPeer — Community Guidelines

Welcome to **RipPeer** (*Review In Parts PEER*). Whether you are an independent autodidact, a high-school teacher, or a research mathematician, thank you for bringing your curiosity and critical eye.

---

## 1. The Golden Rule: Keep It Human (*MeatBrains*), this is Silly-cone-vally.
* **Write in your own voice:** Do not paste unedited AI-generated essays or generic summaries into discussions.
* **Use AI and code as instruments, not ghostwriters:** Using Python, GeoGebra, or an AI assistant to verify an integral, check prime sequences, or test statistical significance is encouraged—just explain *what you tested* and *what you concluded* in your own words.
* **Show your work:** Hand-drawn sketches, compass-and-straightedge photos, Python snippets, and honest doubts are valued just as highly as formal proofs.

---

## 2. How to Review a "Part"
To keep discussions productive and free of dogmatism:
1. **Anchor your feedback with a `partID`:** Click any paragraph, equation, table, or figure in the Interactive Reader to copy its unique `partID` (e.g., `V2-C03-T01` for Volume II, Chapter 3, Table 3.1) and include it in the title of your discussion thread.
2. **Separate notation from intuition:** If an equation uses unconventional notation or an informal limit, point out the formal issue clearly while checking whether the underlying geometric or numerical pattern still holds.
3. **Plain human language first — critique without gatekeeping:** Understand before formalizing. Many discoveries in this work were made intuitively, using mathematical instruments before knowing their formal names. Sharp, rigorous criticism is essential, but dismissive jargon is not. When reviewing a `partID`, structure your explanation in plain language along three steps:
   * **What was done intuitively:** Describe the underlying geometric or numerical move in everyday terms.
   * **The formal equivalent:** Name the standard mathematical concept, theorem, or operator being used.
   * **Verdict (valid, approximate, or flawed):** Explain clearly *why* it breaks down, or what specific context it is *good enough for*.

---

## 3. Submitting Work to the AI Press Room
1. Prepare a clear draft in **PDF**, **Markdown (`.md`)**, **Word (`.docx`)**, or a **LaTeX `.zip` bundle** (including all figures and tables).
2. State clearly:
   * What your core observation or hypothesis is.
   * Which parts you consider solid and where you suspect weak spots.
   * What kind of feedback or expertise you are looking for.
3. Submissions that gather sufficient community interest are promoted to the **Permanent Granular Archive** and assigned dedicated working-group threads.

---

## 4. Working Group Etiquette (Schools & Universities)
* **Education Leads:** Keep student workspaces supportive and focused on reproducible verification (e.g., running Python scripts or replicating compass constructions).
* **Academic Leads:** Feel free to claim any of the **Open Mathematical Questions** listed in the *Companion Reading Guide* and publish partial proofs, negative results, or formalizations back to the community.

---

## 5. LaTeX Pre-Flight Checklist ("Fix This First")
If you submit a LaTeX `.zip` bundle directly, please run through these six checks before uploading so your work can be parsed cleanly into the Interactive Reader:

1. **No cross-references inside math mode:** Never place `\ref{...}`, `\eqref{...}`, or `\pageref{...}` inside `$ ... $` or `\begin{equation}`. Place references in the surrounding prose instead.
2. **Balanced `$` signs and safe inequalities:** Ensure every inline `$` is properly closed, and write `$<$`, `$>$`, `\le`, or `\ge` rather than raw `<` or `>` characters in prose so HTML parsers do not mistake them for tags.
3. **Standard `\caption` + `\label` pairing:** Always place `\label{...}` immediately *below* `\caption{...}` inside `figure` and `table` environments, and avoid spaces in label names.
4. **Avoid page-dependent references (`\pageref`):** Because web readers flow continuously without fixed page breaks, use section, figure, or equation labels instead of page numbers.
5. **Self-contained relative asset paths:** Keep all external images inside a local `figures/` folder within your archive—avoid parent-directory traversals like `../../../../`.
6. **Clean local compilation:** Verify that your manuscript compiles locally without `??` warnings or leftover `[eq:...]` placeholders.
