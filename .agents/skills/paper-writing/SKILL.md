---
name: paper-writing
description: >-
  Structure, draft, revise, and audit ML and CS research papers using a
  structured lab paper-writing guide: ABT narrative for Abstract and
  Introduction, early subfield-organized Related Work, motivating-theorem
  Methodology, question-driven Experiments, figure-first presentation with
  body-size font enforcement, BibTeX hygiene, and an 11-item conference
  submission checklist. Use when outlining a paper, drafting or revising paper
  sections, deciding what belongs in the appendix, auditing a .bib file, or
  running a pre-submission review.
metadata:
  compatibility: "Antigravity (agy) and OpenAI Codex (codex)"
  version: "1.0"
---

# Research Paper Writing Guide

A structured workflow for planning, drafting, revising, and auditing ML/CS research papers, with an optional advisor overlay.

## Core Invariants

Apply these non-negotiable standards across all tasks unless the user explicitly overrides them:

1. **ABT Narrative (Abstract & Introduction)**: Follow **And** (why the topic matters) -> **But** (the gap or challenge) -> **Therefore** (what this work does and why it helps).
2. **Early, Subfield-Organized Related Work**: Write Related Work early to avoid missing baselines. Organize as one paragraph per subfield, explicitly stating the gap and identifying the closest baseline compared in Experiments.
3. **Motivated Methodology**: Open Methodology with a motivating theorem when appropriate to justify the technique and engage readers; use figures to clarify mechanisms.
4. **Question-Driven Experiments**: Open Experiments with a short list of interesting research questions mapped to subsections. Put the most important experiments first; move boring setup details and sanity checks to the appendix.
5. **Figures Over Tables & Readable Fonts**: Prefer figures over tables of numbers. Never allow figure text to be smaller than the manuscript body font (verify on the rendered paper).
6. **Clean Bibliography & Submission Discipline**: Audit BibTeX entries for capitalization braces, complete authors, consistent conference names, no messy extra URLs, and published versions of arXiv preprints. Run the 11-item pre-submission checklist and keep a post-submission to-do list.

## Task Router (Progressive Disclosure)

Load only the reference files needed for the user's current request (all paths are relative to this skill directory):

| Task | Load First | Run Script |
| :--- | :--- | :--- |
| Outline a new paper or restructure a draft | [references/section-guide.md](./references/section-guide.md) and [references/experiments-figures.md](./references/experiments-figures.md) | — |
| Draft or revise Title, Abstract, Intro, Related Work, Methodology, or Conclusion | [references/section-guide.md](./references/section-guide.md) | — |
| Design, order, or critique Experiments, Figures, Tables, or Appendix split | [references/experiments-figures.md](./references/experiments-figures.md) | — |
| Audit or clean a `.bib` file | [references/bibliography-checklist.md](./references/bibliography-checklist.md) | `python3 ./scripts/check_bib.py <file.bib>` |
| Conference pre-submission review or post-submission to-do plan | [references/bibliography-checklist.md](./references/bibliography-checklist.md) | `python3 ./scripts/check_bib.py <file.bib>` (if `.bib` present) |

### Optional Advisor Overlay

Load [references/advisor-overlay.md](./references/advisor-overlay.md) **only when**:
- The user explicitly asks to enable the advisor overlay (e.g., mentions advisor writing rules or the overlay file), or
- The active workspace's `AGENTS.md`, `GEMINI.md`, or user rules already mandate those expectations.

When enabled, apply the overlay rules on top of the core paper-writing guide (plain-language term explanations on first use before listing citations, `problem/approach -> prior work -> how we differ` paragraph order, broad-to-narrow section structure, no catch-all side-topic paragraphs, and writing drafted revisions to a separate file instead of overwriting the main `.tex` directly).

## Standard Execution Procedures

### 1. Outlining a Paper
1. Read [references/section-guide.md](./references/section-guide.md) and [references/experiments-figures.md](./references/experiments-figures.md).
2. Ask for (or extract from workspace notes/code) the core problem, method, key results, and target venue. Do not invent missing results or claims.
3. Produce a concrete outline containing:
   - Candidate interesting titles.
   - Four-beat ABT skeleton for Abstract and expanded ABT beats for Introduction (plus proposed intro figure).
   - Subfield list for Related Work and an **early baseline checklist** so no comparison is missed.
   - Methodology structure (flagging candidate motivating theorem and method diagram).
   - Numbered interesting research questions for Experiments mapped to subsections, covering the four standard methods-paper components and separating main-text vs. appendix items.
   - Conclusion beats and strong closing line direction.

### 2. Drafting or Revising a Section
1. Read [references/section-guide.md](./references/section-guide.md) (and [references/experiments-figures.md](./references/experiments-figures.md) for Experiments; [references/advisor-overlay.md](./references/advisor-overlay.md) if active).
2. Diagnose structural issues against the core paper-writing formula before line-editing prose.
3. Preserve all factual numbers, notation, and claims from source materials. Flag unverified numbers or missing citations explicitly as `[VERIFY]`.
4. Unless the user asks for direct edits to the main `.tex`, clarify or present revisions cleanly (and if the advisor overlay is active, always write drafted revisions to a separate file).

### 3. Auditing Bibliography (`.bib`)
1. Run the zero-dependency Python checker from the skill directory (or using its resolved path):
   ```bash
   python3 scripts/check_bib.py path/to/references.bib
   ```
   Use `--json` if structured output is easier to post-process.
2. Review every flagged category using [references/bibliography-checklist.md](./references/bibliography-checklist.md): capitalization braces (`{XGB}oost`, `{R}ashomon`), journal/conference capitalization, NeurIPS and conference `booktitle` consistency, incomplete authors, and extra URLs.
3. For every entry listed under **arXiv Preprints to Verify**, check whether a peer-reviewed version has been published (using available literature/web search tools, or return a checklist table if offline). Never fabricate venue metadata.

### 4. Conference Pre-Submission Audit
1. Read [references/bibliography-checklist.md](./references/bibliography-checklist.md).
2. Run `scripts/check_bib.py` on every `.bib` file in the manuscript.
3. Inspect the manuscript `.tex` files, build logs (if present), and figures/PDF against all 11 checklist items.
4. Report findings in two explicit buckets:
   - **Verified from files**: concrete issues with exact file paths, line numbers, or cite keys.
   - **Requires human/co-author confirmation**: items not verifiable from files alone (e.g., all authors read end-to-end, internal peer review, visual inspection of rendered PDF figure font sizes if no rendered PDF is available).
5. If preparing for post-submission wrap-up, generate a prioritized post-submission to-do list from unresolved items and Overleaf comments.

## Guardrails

- **No fabrication**: Never invent experimental numbers, baseline results, theorems, or bibliographic fields.
- **Keep edits focused**: Stay faithful to the paper's actual contribution; avoid padding sections with generic filler.
- **Cross-agent portability**: Rely only on standard file reading/editing and Python 3 standard library (`scripts/check_bib.py`). Do not assume agent-specific plugins or third-party Python packages.
