# Optional Advisor Overlay

This is an **optional additive layer** on top of the core paper-writing guide. Keep the core skill unchanged; apply these additional rules when the user asks to enable the advisor overlay (e.g., mentions advisor writing expectations) or when workspace rules specify them.

---

## Additive Rules

1. **Explain technical terms in plain language before citing**:
   - Define every technical term in plain language on its first use.
   - Never drop a cluster of citations before first introducing what that line of work is about.

2. **Related Work paragraph internal ordering**:
   - Within each subfield paragraph, follow the strict sequence:
     1. **Research problem / approach** (what this subfield tries to do)
     2. **Relevant prior work** (key representative methods and findings)
     3. **How our work differs** (specific gap and contrast with our paper, naming the closest baseline compared in Experiments)

3. **Broad-to-narrow section organization**:
   - Structure sections and arguments from the broader research problem down to the specific phenomenon or method investigated in this paper.

4. **No catch-all side-topic paragraphs**:
   - Stay tightly focused on the paper's core phenomenon.
   - Remove or relocate tangential "miscellaneous related topics" paragraphs that dilute the main narrative.

5. **ABT reinforcement in Abstract and Introduction**:
   - Aligns directly with the core ABT framework (why it matters -> what the problem is -> what we do -> why it helps).

6. **Non-destructive drafting workflow**:
   - Write drafted or revised sections into a **separate file** (for example, `drafts/<section>_revision.tex` or `<section>_draft.md`) so the user can review and polish before integrating—do **not** overwrite the main `.tex` file directly unless the user explicitly instructs an in-place edit.
