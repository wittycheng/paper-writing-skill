# Bibliography Standards & Conference Submission Checklist

Use this reference when auditing `.bib` files, preparing a conference submission, or planning post-submission work.

---

## 1. Bibliography Standards

Ensure the bibliography meets all of the following standards:

1. **Sufficient coverage**: Include enough relevant literature so reviewers cannot criticize your knowledge of the field.
2. **Complete author lists**: Verify every entry has the full author list (no unintended `et al.` / `and others` truncations or missing co-authors).
3. **Proper capitalization of journal titles**: Capitalize journal names appropriately (not all-lowercase or inconsistently cased).
4. **Protected capitalization in titles**: Wrap acronyms, proper nouns, and method names with braces in BibTeX titles so BibTeX styles do not lowercase them—for example:
   - `{XGB}oost` (or `{XGBoost}`)
   - `{R}ashomon` (or `{Rashomon}`)
   - `{LLM}s`, `{SHAP}`, `{SMoLK}`, `{B}ayesian`
5. **Consistent conference naming**: Use consistent, canonical `booktitle` strings across all entries for the same venue.
   - **NeurIPS**: `booktitle={Advances in Neural Information Processing Systems}`
6. **Check arXiv preprints for publication**: For every arXiv entry, verify whether it has since been published at a conference or journal and update the citation to the published venue.
7. **No messy extra URLs**: Remove unnecessary `url`, raw PDF links, or tracking URLs from published papers (keep URLs only where genuinely needed, such as software repos or web-only technical reports).
8. **Reuse verified `.bib` entries**: When citing papers from the lab or verified collections, prefer clean maintained `.bib` entries over raw copy-pasted scraper output.

### Automated Audit Script

Run the bundled Python 3 checker (no external packages required):

```bash
python3 scripts/check_bib.py path/to/refs.bib
```

Useful flags:
- `--json`: emit structured JSON findings.
- `--strict`: exit with status code `1` if any errors or warnings are found (useful in pre-submission verification).

What `check_bib.py` verifies automatically:
- Duplicate cite keys and missing essential fields (`author`, `year`, `journal`/`booktitle`).
- Truncated or malformed author lists (`and others`, `et al.`, semicolon separators).
- Unprotected uppercase acronyms, CamelCase terms, and common proper nouns in `title` fields (brace-depth aware).
- Extra `url` fields or raw URLs in `note`/`howpublished` on published entries.
- Non-canonical NeurIPS `booktitle` strings and inconsistent `booktitle` variants for the same conference across the `.bib` file.
- Lowercase or poorly capitalized `journal`/`booktitle` names.
- Complete list of **arXiv / CoRR preprints** so you can verify online whether each has been published.

---

## 2. Paper Checklist for Conference Submissions (11 Items)

These checks should ideally be completed before the submission deadline; anything not completed in time should be tracked and finished during the review period.

| # | Check | How the Agent Helps |
| :--- | :--- | :--- |
| 1 | **Figure font sizes**: Are all fonts in figures large enough not to make readers squint (no text smaller than body text)? | Inspect figure generation scripts (`fontsize`) and rendered PDF if available; flag any small fonts or remind human to visually inspect the compiled PDF. |
| 2 | **Anticipate reviewer weaknesses**: Did you write down potential weaknesses a reviewer might raise and mitigate them? | Generate an adversarial list of likely methodological, experimental, theoretical, and scope weaknesses with concrete mitigations in the text or appendix. |
| 3 | **All co-authors read end-to-end**: Did every author read every part of the paper all the way through? | Remind the author to confirm sign-off from every co-author. |
| 4 | **Interpretable model examples (if relevant)**: Are examples of interpretable models included in the paper, with extra examples in the appendix (also great for talks)? | Check whether concrete model/explanation examples appear in the main paper and appendix when the paper involves interpretable models. |
| 5 | **Timing and scalability experiments (if relevant)**: Are runtime and scaling experiments sufficient? | Audit Experiments and Appendix for dataset-size scaling, feature-count scaling, runtime measurements, and at least one large dataset. |
| 6 | **Full bibliography pass**: Capitalized journal titles, consistent conference citations, arXiv papers checked for publication, capitalization braces set (e.g., `{R}ashomon`, `{XGB}oost`), complete authors, no ugly URLs. | Run `scripts/check_bib.py` and verify every flagged arXiv entry for published venues. |
| 7 | **Compilation errors and warnings**: Did you check all LaTeX compilation errors and warnings? | Inspect `.log` files or run a LaTeX build check if tools are available; list undefined references, overfull boxes, multiply defined labels, and package warnings. |
| 8 | **Collaborator Overleaf comments**: Did you go through and resolve all comments left on Overleaf? | Search `.tex` files for comment macros (`\todo`, `\comment`, author macros, `% TODO`, `% FIXME`, `% NOTE`) and list all unresolved items with line numbers. |
| 9 | **Last-minute assembly pass (especially notation)**: If constructed at the last minute, review every line carefully—especially mathematical notation consistency. | Audit symbol definitions, first-use consistency, overloading of symbols across sections, and index/dimension mismatches. |
| 10 | **Internal peer reviewer**: Did you get an internal peer review? | Prompt the author to arrange/confirm internal review; optionally draft a structured review rubric for the internal reviewer. |
| 11 | **LLM-generated reviews**: If you obtained LLM-generated reviews, did you inspect and critically filter them? | Help triage LLM review comments into genuine issues vs. false positives rather than blindly following them. |

---

## 3. Post-Submission Routine

Immediately after submitting:

1. **Write a to-do list**: Capture everything that could not be finished before the deadline (including leftover Overleaf comments and deferred checklist items).
2. **Take a break**: Step away for a couple of days to reset perspective.
3. **Get back to it**: Return to the to-do list during the review period so revisions, rebuttal experiments, or camera-ready polish start from a clean record.
