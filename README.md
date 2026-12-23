# Paper Writing Skill

A portable Agent Skill for structuring, drafting, revising, and auditing ML/CS research papers, compatible with both **Antigravity (`agy`)** and **OpenAI Codex (`codex`)**.

## Repository Layout

```text
.
├── install.sh                                         # Symlink installer for agy, codex, or a paper repo
└── .agents/
    └── skills/
        └── paper-writing/                             # Single source of truth (Agent Skills standard)
            ├── SKILL.md                               # Entry point & task router
            ├── agents/
            │   └── openai.yaml                        # Codex UI metadata (ignored by agy)
            ├── references/
            │   ├── section-guide.md                   # Title, Abstract/Intro (ABT), Related Work, Methodology, Conclusion
            │   ├── experiments-figures.md             # Question-driven Experiments, Appendix triage, Figures & Tables rules
            │   ├── bibliography-checklist.md          # BibTeX standards, 11-item conference checklist, post-submission routine
            │   └── advisor-overlay.md                 # Optional additive layer (advisor writing preferences)
            └── scripts/
                └── check_bib.py                       # Zero-dependency Python 3 BibTeX auditor
```

## Installation

### Global installation (Antigravity + Codex)

Symlink the skill into `~/.gemini/config/skills/paper-writing` and `~/.codex/skills/paper-writing`:

```bash
./install.sh            # install for both agy and codex
./install.sh --dry-run  # preview without modifying files
```

Other options:
- `./install.sh --agy-only` — symlink for Antigravity only
- `./install.sh --codex-only` — symlink for Codex only
- `./install.sh --project /path/to/paper-repo` — symlink into a specific paper repo's `.agents/skills/` (auto-discovered by both `agy` and `codex`)
- `./install.sh --uninstall` — remove symlinks pointing to this repo

## Usage

- **In Antigravity (`agy`)**: Ask naturally (e.g., *"Use the paper-writing skill to outline our paper"*, *"Audit `refs.bib`"*, *"Run the conference pre-submission checklist"*). Add *"enable advisor overlay"* when you also want `references/advisor-overlay.md` applied.
- **In Codex (`codex`)**: Invoke explicitly with `$paper-writing` or trigger implicitly from a paper-writing request.
- **Standalone BibTeX audit**:
  ```bash
  python3 .agents/skills/paper-writing/scripts/check_bib.py path/to/refs.bib
  python3 .agents/skills/paper-writing/scripts/check_bib.py --json --strict path/to/refs.bib
  ```
