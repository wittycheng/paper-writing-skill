#!/usr/bin/env python3
"""Deterministic BibTeX auditor for the paper-writing skill.

Checks performed (zero external dependencies, Python 3 stdlib only):
  1. Duplicate cite keys (case-insensitive) and missing required fields.
  2. Incomplete or malformed author lists ("and others", "et al.", semicolons).
  3. Unprotected capitalization in titles (acronyms, CamelCase, proper nouns/eponyms
     not wrapped in BibTeX braces, e.g., {XGB}oost, {R}ashomon).
  4. Extra URLs on published entries (url field or raw http(s) in note/howpublished).
  5. Journal and booktitle title capitalization.
  6. NeurIPS canonical booktitle check ("Advances in Neural Information Processing Systems")
     and cross-entry conference naming consistency across major ML/CS venues.
  7. Dedicated inventory of arXiv / CoRR preprints to verify for peer-reviewed publication.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple


MINOR_TITLE_WORDS = {
    "a",
    "an",
    "and",
    "as",
    "at",
    "but",
    "by",
    "de",
    "del",
    "der",
    "des",
    "du",
    "en",
    "et",
    "for",
    "from",
    "in",
    "into",
    "la",
    "le",
    "nor",
    "of",
    "on",
    "or",
    "over",
    "per",
    "the",
    "to",
    "under",
    "upon",
    "via",
    "vs",
    "with",
}

# Common proper nouns, eponyms, datasets, benchmarks, and venues in ML/CS/stats
# that lose capitalization under standard BibTeX styles unless brace-protected.
PROPER_NOUNS = {
    "Banach",
    "Bayes",
    "Bayesian",
    "Bernoulli",
    "Bernstein",
    "Boltzmann",
    "Bonferroni",
    "Boolean",
    "Brier",
    "Carlo",
    "Cauchy",
    "Chebyshev",
    "Chernoff",
    "Chinese",
    "Dirac",
    "Dirichlet",
    "English",
    "Euclidean",
    "Euler",
    "Fisher",
    "Fourier",
    "Frobenius",
    "Galois",
    "Gauss",
    "Gaussian",
    "Gibbs",
    "Google",
    "Gumbel",
    "Hadamard",
    "Hamiltonian",
    "Hastings",
    "Hausdorff",
    "Hermite",
    "Hessian",
    "Hilbert",
    "Hoeffding",
    "Jacobian",
    "Jensen",
    "Kalman",
    "Kaplan",
    "Kendall",
    "Kolmogorov",
    "Kronecker",
    "Kruskal",
    "Kullback",
    "Lagrange",
    "Lagrangian",
    "Langevin",
    "Laplace",
    "Laplacian",
    "Leibler",
    "Linux",
    "Lipschitz",
    "Mahalanobis",
    "Markov",
    "Meier",
    "Metropolis",
    "Minkowski",
    "Monte",
    "Nash",
    "Newton",
    "Neyman",
    "Overleaf",
    "Pareto",
    "Pearson",
    "Poisson",
    "Python",
    "Rademacher",
    "Rashomon",
    "Riemannian",
    "Schwarz",
    "Shannon",
    "Shapley",
    "Sobolev",
    "Spearman",
    "Stanford",
    "Toeplitz",
    "Tukey",
    "Turing",
    "Viterbi",
    "Wald",
    "Wallis",
    "Wasserstein",
    "Whitney",
    "Wiener",
    "Wilcoxon",
}

NEURIPS_CANONICAL = "Advances in Neural Information Processing Systems"

CONFERENCE_FAMILIES: List[Tuple[str, re.Pattern[str]]] = [
    (
        "NeurIPS",
        re.compile(
            r"\b(?:neurips|nips)\b|neural information processing systems",
            re.IGNORECASE,
        ),
    ),
    (
        "ICML",
        re.compile(
            r"\bicml\b|international conference on machine learning",
            re.IGNORECASE,
        ),
    ),
    (
        "ICLR",
        re.compile(
            r"\biclr\b|international conference on learning representations",
            re.IGNORECASE,
        ),
    ),
    (
        "CVPR",
        re.compile(
            r"\bcvpr\b|computer vision and pattern recognition",
            re.IGNORECASE,
        ),
    ),
    (
        "ICCV",
        re.compile(
            r"\biccv\b|international conference on computer vision",
            re.IGNORECASE,
        ),
    ),
    (
        "ECCV",
        re.compile(
            r"\beccv\b|european conference on computer vision",
            re.IGNORECASE,
        ),
    ),
    (
        "ACL",
        re.compile(
            r"\bacl\b|association for computational linguistics",
            re.IGNORECASE,
        ),
    ),
    (
        "EMNLP",
        re.compile(
            r"\bemnlp\b|empirical methods in natural language processing",
            re.IGNORECASE,
        ),
    ),
    (
        "NAACL",
        re.compile(
            r"\bnaacl\b|north american chapter of the association for computational linguistics",
            re.IGNORECASE,
        ),
    ),
    (
        "AAAI",
        re.compile(
            r"\baaai\b|aaai conference on artificial intelligence",
            re.IGNORECASE,
        ),
    ),
    (
        "IJCAI",
        re.compile(
            r"\bijcai\b|international joint conference on artificial intelligence",
            re.IGNORECASE,
        ),
    ),
    (
        "AISTATS",
        re.compile(
            r"\baistats\b|artificial intelligence and statistics",
            re.IGNORECASE,
        ),
    ),
    (
        "UAI",
        re.compile(
            r"\buai\b|uncertainty in artificial intelligence",
            re.IGNORECASE,
        ),
    ),
    (
        "KDD",
        re.compile(
            r"\bkdd\b|\bsigkdd\b|knowledge discovery and data mining",
            re.IGNORECASE,
        ),
    ),
    (
        "COLT",
        re.compile(
            r"\bcolt\b|conference on learning theory",
            re.IGNORECASE,
        ),
    ),
    (
        "FAccT",
        re.compile(
            r"\bfacct\b|fairness,\s*accountability,\s*and transparency",
            re.IGNORECASE,
        ),
    ),
    (
        "CHI",
        re.compile(
            r"\bchi\b|human factors in computing systems",
            re.IGNORECASE,
        ),
    ),
]

ARXIV_ID_RE = re.compile(
    r"(?:arxiv[:\s/]+)?(\d{4}\.\d{4,5}(?:v\d+)?|[a-z-]+(?:\.[A-Z]{2})?/\d{7}(?:v\d+)?)",
    re.IGNORECASE,
)
URL_RE = re.compile(r"https?://\S+", re.IGNORECASE)


@dataclass
class BibEntry:
    entry_type: str
    key: str
    file: str
    line: int
    fields: Dict[str, str]


@dataclass
class Finding:
    severity: str  # "error" | "warning" | "info"
    category: str
    file: str
    line: int
    key: str
    message: str


@dataclass
class ArxivRecord:
    file: str
    line: int
    key: str
    year: str
    arxiv_id: str
    title: str


def strip_bibtex_braces(text: str) -> str:
    """Remove BibTeX grouping braces and collapse whitespace for plain inspection."""
    out: List[str] = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch == "\\" and i + 1 < n and text[i + 1] in "{}":
            out.append(text[i + 1])
            i += 2
            continue
        if ch in "{}":
            i += 1
            continue
        out.append(ch)
        i += 1
    return re.sub(r"\s+", " ", "".join(out)).strip()


def unwrap_outer_delimiters(raw: str) -> str:
    """Unwrap one outer layer of {...} or \"...\" if it encloses the entire value."""
    s = raw.strip()
    if len(s) >= 2 and s[0] == "{" and s[-1] == "}":
        depth = 0
        encloses_all = True
        for i, ch in enumerate(s):
            if ch == "\\" and i + 1 < len(s):
                continue
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0 and i < len(s) - 1:
                    encloses_all = False
                    break
        if encloses_all and depth == 0:
            return s[1:-1]
    if len(s) >= 2 and s[0] == '"' and s[-1] == '"':
        return s[1:-1]
    return s


def parse_bib_file(path: Path) -> Tuple[List[BibEntry], List[Finding]]:
    """Parse a .bib file preserving raw brace structure inside field values."""
    text = path.read_text(encoding="utf-8", errors="replace")
    n = len(text)
    i = 0
    entries: List[BibEntry] = []
    findings: List[Finding] = []
    strings: Dict[str, str] = {}

    def line_of(pos: int) -> int:
        return text.count("\n", 0, pos) + 1

    def skip_ws_and_comments(pos: int) -> int:
        while pos < n:
            if text[pos].isspace():
                pos += 1
            elif text[pos] == "%":
                nl = text.find("\n", pos)
                pos = n if nl == -1 else nl + 1
            else:
                break
        return pos

    def read_braced(pos: int) -> Tuple[str, int]:
        start = pos
        depth = 0
        while pos < n:
            ch = text[pos]
            if ch == "\\" and pos + 1 < n:
                pos += 2
                continue
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return text[start : pos + 1], pos + 1
            pos += 1
        return text[start:n], n

    def read_quoted(pos: int) -> Tuple[str, int]:
        start = pos
        pos += 1  # skip opening quote
        depth = 0
        while pos < n:
            ch = text[pos]
            if ch == "\\" and pos + 1 < n:
                pos += 2
                continue
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth = max(0, depth - 1)
            elif ch == '"' and depth == 0:
                return text[start : pos + 1], pos + 1
            pos += 1
        return text[start:n], n

    def read_value_atom(pos: int) -> Tuple[str, int]:
        pos = skip_ws_and_comments(pos)
        if pos >= n:
            return "", pos
        if text[pos] == "{":
            return read_braced(pos)
        if text[pos] == '"':
            return read_quoted(pos)
        start = pos
        while pos < n and text[pos] not in ",})#\r\n%":
            pos += 1
        token = text[start:pos].strip()
        if token.lower() in strings:
            return strings[token.lower()], pos
        return token, pos

    def read_field_value(pos: int) -> Tuple[str, int]:
        parts: List[str] = []
        while True:
            atom, pos = read_value_atom(pos)
            parts.append(atom)
            pos = skip_ws_and_comments(pos)
            if pos < n and text[pos] == "#":
                pos += 1
                continue
            break
        if len(parts) == 1:
            return parts[0], pos
        joined = "".join(unwrap_outer_delimiters(p) for p in parts)
        return "{" + joined + "}", pos

    while i < n:
        at_pos = text.find("@", i)
        if at_pos == -1:
            break
        # Ignore '@' inside a line comment
        line_start = text.rfind("\n", 0, at_pos) + 1
        if "%" in text[line_start:at_pos]:
            nl = text.find("\n", at_pos)
            i = n if nl == -1 else nl + 1
            continue

        entry_line = line_of(at_pos)
        pos = at_pos + 1
        while pos < n and (text[pos].isalnum() or text[pos] in "_-"):
            pos += 1
        entry_type = text[at_pos + 1 : pos].strip().lower()
        pos = skip_ws_and_comments(pos)
        if not entry_type or pos >= n or text[pos] not in "{(":
            i = pos + 1
            continue

        open_delim = text[pos]
        close_delim = "}" if open_delim == "{" else ")"
        pos += 1
        pos = skip_ws_and_comments(pos)

        if entry_type in {"comment", "preamble"}:
            # Skip to matching close delimiter
            depth = 1
            while pos < n and depth > 0:
                if text[pos] == "\\" and pos + 1 < n:
                    pos += 2
                    continue
                if text[pos] == open_delim:
                    depth += 1
                elif text[pos] == close_delim:
                    depth -= 1
                pos += 1
            i = pos
            continue

        if entry_type == "string":
            kstart = pos
            while pos < n and text[pos] not in "=" + close_delim:
                pos += 1
            sname = text[kstart:pos].strip().lower()
            if pos < n and text[pos] == "=":
                pos += 1
                sval, pos = read_field_value(pos)
                if sname:
                    strings[sname] = sval
            pos = skip_ws_and_comments(pos)
            if pos < n and text[pos] == close_delim:
                pos += 1
            i = pos
            continue

        # Read cite key
        key_start = pos
        while pos < n and text[pos] not in "," + close_delim + "\r\n":
            pos += 1
        key = text[key_start:pos].strip()
        pos = skip_ws_and_comments(pos)
        if pos < n and text[pos] == ",":
            pos += 1

        fields: Dict[str, str] = {}
        while pos < n:
            pos = skip_ws_and_comments(pos)
            if pos >= n:
                findings.append(
                    Finding(
                        severity="error",
                        category="parse_error",
                        file=str(path),
                        line=entry_line,
                        key=key or "<unknown>",
                        message="Unterminated BibTeX entry (reached EOF).",
                    )
                )
                break
            if text[pos] == close_delim:
                pos += 1
                break

            fstart = pos
            while pos < n and text[pos] not in "=," + close_delim + "\r\n":
                pos += 1
            fname = text[fstart:pos].strip().lower()
            pos = skip_ws_and_comments(pos)
            if not fname:
                if pos < n and text[pos] == ",":
                    pos += 1
                    continue
                break
            if pos >= n or text[pos] != "=":
                findings.append(
                    Finding(
                        severity="error",
                        category="parse_error",
                        file=str(path),
                        line=line_of(fstart),
                        key=key or "<unknown>",
                        message=f"Expected '=' after field name '{fname}'.",
                    )
                )
                # Advance to next comma or closing delimiter
                while pos < n and text[pos] not in "," + close_delim:
                    pos += 1
                if pos < n and text[pos] == ",":
                    pos += 1
                continue

            pos += 1  # skip '='
            fval, pos = read_field_value(pos)
            fields[fname] = fval
            pos = skip_ws_and_comments(pos)
            if pos < n and text[pos] == ",":
                pos += 1

        if key:
            entries.append(
                BibEntry(
                    entry_type=entry_type,
                    key=key,
                    file=str(path),
                    line=entry_line,
                    fields=fields,
                )
            )
        i = pos

    return entries, findings


def is_arxiv_venue_text(text: str) -> bool:
    low = text.lower()
    return "arxiv" in low or bool(re.search(r"\bcorr\b", low))


def extract_arxiv_info(entry: BibEntry) -> Optional[str]:
    """Return arXiv ID (or 'unknown-id') if entry is an arXiv/CoRR preprint without a published venue."""
    journal = strip_bibtex_braces(entry.fields.get("journal", ""))
    booktitle = strip_bibtex_braces(entry.fields.get("booktitle", ""))
    howpub = strip_bibtex_braces(entry.fields.get("howpublished", ""))
    publisher = strip_bibtex_braces(entry.fields.get("publisher", ""))
    url = strip_bibtex_braces(entry.fields.get("url", ""))
    note = strip_bibtex_braces(entry.fields.get("note", ""))
    eprint = strip_bibtex_braces(entry.fields.get("eprint", ""))
    archive_prefix = strip_bibtex_braces(entry.fields.get("archiveprefix", "")).lower()

    has_published_venue = bool(
        (journal and not is_arxiv_venue_text(journal) and "preprint" not in journal.lower())
        or (booktitle and not is_arxiv_venue_text(booktitle))
    )
    if has_published_venue:
        return None

    is_arxiv = False
    if eprint and (not archive_prefix or archive_prefix == "arxiv"):
        is_arxiv = True
    if any(is_arxiv_venue_text(x) for x in (journal, booktitle, howpub, publisher, note)):
        is_arxiv = True
    if "arxiv.org" in url.lower():
        is_arxiv = True

    if not is_arxiv:
        return None

    for candidate in (eprint, journal, booktitle, url, howpub, note):
        if not candidate:
            continue
        m = ARXIV_ID_RE.search(candidate)
        if m:
            return m.group(1)
    return "unknown-id"


def find_unprotected_title_caps(raw_title: str) -> List[str]:
    """Identify acronyms, CamelCase words, and proper nouns unprotected by BibTeX braces."""
    inner = unwrap_outer_delimiters(raw_title)

    # Collect unprotected segments (brace_depth == 0 and outside $...$ math)
    # Track word indices across the whole title so index 0 is known.
    tokens: List[Tuple[str, bool]] = []  # (word_text, has_unprotected_upper)
    cur_chars: List[str] = []
    cur_has_unprotected_upper = False

    depth = 0
    in_math = False
    i = 0
    n = len(inner)

    def flush_token() -> None:
        nonlocal cur_chars, cur_has_unprotected_upper
        if cur_chars:
            word = "".join(cur_chars)
            tokens.append((word, cur_has_unprotected_upper))
        cur_chars = []
        cur_has_unprotected_upper = False

    while i < n:
        ch = inner[i]
        if ch == "\\" and i + 1 < n:
            # Skip LaTeX command sequence like \textbf, \emph, \'e, \&
            nxt = inner[i + 1]
            if nxt.isalpha():
                j = i + 1
                while j < n and inner[j].isalpha():
                    j += 1
                i = j
            else:
                i += 2
            continue
        if ch == "$":
            in_math = not in_math
            flush_token()
            i += 1
            continue
        if in_math:
            i += 1
            continue
        if ch == "{":
            depth += 1
            i += 1
            continue
        if ch == "}":
            depth = max(0, depth - 1)
            i += 1
            continue

        if ch.isalnum() or ch == "'":
            cur_chars.append(ch)
            if depth == 0 and ch.isupper():
                cur_has_unprotected_upper = True
        else:
            flush_token()
        i += 1
    flush_token()

    flagged: List[str] = []
    seen = set()
    for idx, (word, unprotected_upper) in enumerate(tokens):
        if not unprotected_upper:
            continue
        clean = word.strip("'")
        if len(clean) < 2:
            continue

        upper_count = sum(1 for c in clean if c.isupper())
        has_internal_upper = any(c.isupper() for c in clean[1:])
        is_acronym = upper_count >= 2 and (
            clean.isupper() or (clean[:-1].isupper() and clean.endswith("s"))
        )
        is_camelcase = has_internal_upper and any(c.islower() for c in clean)
        is_known_proper = clean in PROPER_NOUNS and idx > 0

        if is_acronym or is_camelcase or is_known_proper:
            if clean not in seen:
                seen.add(clean)
                flagged.append(clean)

    return flagged


def check_venue_capitalization(venue_text: str) -> List[str]:
    """Return major words in a journal/booktitle that start with a lowercase letter."""
    plain = strip_bibtex_braces(venue_text)
    if not plain or is_arxiv_venue_text(plain):
        return []
    words = re.findall(r"[A-Za-z][A-Za-z'-]*", plain)
    bad: List[str] = []
    for idx, w in enumerate(words):
        if w[0].islower():
            if idx == 0 or w.lower() not in MINOR_TITLE_WORDS:
                # Ignore ordinal suffixes or common abbreviations like "pp", "vol", "no"
                if w.lower() not in {"pp", "vol", "no", "ed", "eds", "th", "st", "nd", "rd"}:
                    bad.append(w)
    return bad


def audit_entries(entries: List[BibEntry]) -> Tuple[List[Finding], List[ArxivRecord]]:
    findings: List[Finding] = []
    arxiv_records: List[ArxivRecord] = []

    seen_keys: Dict[str, Tuple[str, int]] = {}
    conference_variants: Dict[str, Dict[str, List[str]]] = defaultdict(lambda: defaultdict(list))

    for entry in entries:
        klow = entry.key.lower()
        if klow in seen_keys:
            prev_file, prev_line = seen_keys[klow]
            findings.append(
                Finding(
                    severity="error",
                    category="duplicate_key",
                    file=entry.file,
                    line=entry.line,
                    key=entry.key,
                    message=f"Duplicate cite key (previously defined at {prev_file}:{prev_line}).",
                )
            )
        else:
            seen_keys[klow] = (entry.file, entry.line)

        fields = entry.fields
        title_raw = fields.get("title", "")
        title_plain = strip_bibtex_braces(title_raw)
        author_plain = strip_bibtex_braces(fields.get("author", ""))
        editor_plain = strip_bibtex_braces(fields.get("editor", ""))
        year_plain = strip_bibtex_braces(fields.get("year", ""))
        journal_plain = strip_bibtex_braces(fields.get("journal", ""))
        booktitle_plain = strip_bibtex_braces(fields.get("booktitle", ""))
        url_plain = strip_bibtex_braces(fields.get("url", ""))
        note_plain = strip_bibtex_braces(fields.get("note", ""))
        howpub_plain = strip_bibtex_braces(fields.get("howpublished", ""))

        # 1. Missing essential fields
        if not title_plain:
            findings.append(
                Finding(
                    severity="error",
                    category="missing_field",
                    file=entry.file,
                    line=entry.line,
                    key=entry.key,
                    message="Missing 'title' field.",
                )
            )
        if not year_plain and not strip_bibtex_braces(fields.get("date", "")):
            findings.append(
                Finding(
                    severity="warning",
                    category="missing_field",
                    file=entry.file,
                    line=entry.line,
                    key=entry.key,
                    message="Missing 'year' field.",
                )
            )
        if entry.entry_type == "article" and not journal_plain:
            findings.append(
                Finding(
                    severity="warning",
                    category="missing_field",
                    file=entry.file,
                    line=entry.line,
                    key=entry.key,
                    message="@article entry is missing 'journal'.",
                )
            )
        if entry.entry_type == "inproceedings" and not booktitle_plain:
            findings.append(
                Finding(
                    severity="warning",
                    category="missing_field",
                    file=entry.file,
                    line=entry.line,
                    key=entry.key,
                    message="@inproceedings entry is missing 'booktitle'.",
                )
            )

        # 2. Author completeness & formatting
        if not author_plain and not (
            entry.entry_type in {"book", "proceedings", "collection"} and editor_plain
        ):
            findings.append(
                Finding(
                    severity="warning",
                    category="incomplete_authors",
                    file=entry.file,
                    line=entry.line,
                    key=entry.key,
                    message="Missing 'author' field.",
                )
            )
        elif author_plain:
            if re.search(r"\band\s+others\b|\bet\s+al\.?", author_plain, re.IGNORECASE):
                findings.append(
                    Finding(
                        severity="warning",
                        category="incomplete_authors",
                        file=entry.file,
                        line=entry.line,
                        key=entry.key,
                        message="Author list appears truncated ('and others' / 'et al.'); list all authors.",
                    )
                )
            if ";" in author_plain:
                findings.append(
                    Finding(
                        severity="warning",
                        category="incomplete_authors",
                        file=entry.file,
                        line=entry.line,
                        key=entry.key,
                        message="Author list contains ';'; BibTeX expects authors separated by ' and '.",
                    )
                )

        # 3. Title capitalization protection
        if title_raw:
            unprotected = find_unprotected_title_caps(title_raw)
            if unprotected:
                examples = ", ".join(unprotected[:8])
                if len(unprotected) > 8:
                    examples += f" (+{len(unprotected) - 8} more)"
                findings.append(
                    Finding(
                        severity="warning",
                        category="unprotected_caps",
                        file=entry.file,
                        line=entry.line,
                        key=entry.key,
                        message=f"Title has unprotected capitalization (wrap in braces, e.g., {{XGB}}oost / {{R}}ashomon): {examples}",
                    )
                )

        # 4. arXiv preprint detection
        arxiv_id = extract_arxiv_info(entry)
        if arxiv_id is not None:
            arxiv_records.append(
                ArxivRecord(
                    file=entry.file,
                    line=entry.line,
                    key=entry.key,
                    year=year_plain or "?",
                    arxiv_id=arxiv_id,
                    title=title_plain,
                )
            )

        # 5. Extra / messy URLs on published entries
        has_published_venue = bool(
            (journal_plain and not is_arxiv_venue_text(journal_plain))
            or (booktitle_plain and not is_arxiv_venue_text(booktitle_plain))
        )
        if entry.entry_type in {"article", "inproceedings", "incollection", "book"} and has_published_venue:
            if url_plain:
                findings.append(
                    Finding(
                        severity="warning",
                        category="extra_url",
                        file=entry.file,
                        line=entry.line,
                        key=entry.key,
                        message=f"Published entry has an extra 'url' field ({url_plain}); remove unless essential.",
                    )
                )
            for fname, fval in (("note", note_plain), ("howpublished", howpub_plain)):
                if fval and URL_RE.search(fval):
                    findings.append(
                        Finding(
                            severity="warning",
                            category="extra_url",
                            file=entry.file,
                            line=entry.line,
                            key=entry.key,
                            message=f"Published entry contains a raw URL inside '{fname}'.",
                        )
                    )

        # 6. Journal & booktitle capitalization + NeurIPS / conference consistency
        if journal_plain:
            bad_words = check_venue_capitalization(fields.get("journal", ""))
            if bad_words:
                findings.append(
                    Finding(
                        severity="warning",
                        category="venue_capitalization",
                        file=entry.file,
                        line=entry.line,
                        key=entry.key,
                        message=f"Journal title has uncapitalized word(s) ({', '.join(bad_words)}): '{journal_plain}'.",
                    )
                )

        if booktitle_plain:
            bad_words = check_venue_capitalization(fields.get("booktitle", ""))
            if bad_words:
                findings.append(
                    Finding(
                        severity="warning",
                        category="venue_capitalization",
                        file=entry.file,
                        line=entry.line,
                        key=entry.key,
                        message=f"Conference booktitle has uncapitalized word(s) ({', '.join(bad_words)}): '{booktitle_plain}'.",
                    )
                )

            for family, pattern in CONFERENCE_FAMILIES:
                if pattern.search(booktitle_plain):
                    conference_variants[family][booktitle_plain].append(entry.key)
                    if family == "NeurIPS" and booktitle_plain != NEURIPS_CANONICAL:
                        findings.append(
                            Finding(
                                severity="warning",
                                category="neurips_booktitle",
                                file=entry.file,
                                line=entry.line,
                                key=entry.key,
                                message=(
                                    f"NeurIPS booktitle is '{booktitle_plain}'; "
                                    f"the standard booktitle is '{NEURIPS_CANONICAL}'."
                                ),
                            )
                        )
                    break

    # Cross-entry conference naming consistency
    for family, variants in sorted(conference_variants.items()):
        if len(variants) > 1:
            detail = "; ".join(
                f"'{v}' ({', '.join(keys[:4])}{'...' if len(keys) > 4 else ''})"
                for v, keys in sorted(variants.items(), key=lambda kv: -len(kv[1]))
            )
            findings.append(
                Finding(
                    severity="warning",
                    category="venue_inconsistency",
                    file="<global>",
                    line=0,
                    key=family,
                    message=f"Inconsistent {family} booktitle strings across entries: {detail}",
                )
            )

    return findings, arxiv_records


def format_text_report(
    files: List[Path],
    entry_count: int,
    findings: List[Finding],
    arxiv_records: List[ArxivRecord],
) -> str:
    lines: List[str] = []
    err_count = sum(1 for f in findings if f.severity == "error")
    warn_count = sum(1 for f in findings if f.severity == "warning")

    lines.append("BibTeX Audit Report")
    lines.append("=" * 19)
    lines.append(f"Files scanned : {', '.join(str(p) for p in files)}")
    lines.append(f"Entries parsed: {entry_count}")
    lines.append(
        f"Summary       : {err_count} error(s), {warn_count} warning(s), "
        f"{len(arxiv_records)} arXiv preprint(s) to verify"
    )
    lines.append("")

    if findings:
        grouped: Dict[str, List[Finding]] = defaultdict(list)
        for f in findings:
            grouped[f.category].append(f)

        for cat, items in sorted(grouped.items()):
            lines.append(f"[{cat}] ({len(items)})")
            for it in items:
                loc = f"{it.file}:{it.line}" if it.line > 0 else it.file
                lines.append(f"  - ({it.severity.upper()}) {it.key} [{loc}]: {it.message}")
            lines.append("")
    else:
        lines.append("No formatting or structural BibTeX issues detected.")
        lines.append("")

    if arxiv_records:
        lines.append(f"[arxiv_preprints_to_verify] ({len(arxiv_records)})")
        lines.append("Check whether each preprint has since been published in a conference or journal:")
        for rec in arxiv_records:
            lines.append(
                f"  - {rec.key} ({rec.year}, arXiv:{rec.arxiv_id}) [{rec.file}:{rec.line}] — {rec.title}"
            )
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Audit BibTeX (.bib) files against conference bibliography standards."
    )
    parser.add_argument("bib_files", nargs="+", type=Path, help="One or more .bib files to audit.")
    parser.add_argument("--json", action="store_true", help="Emit JSON output instead of text.")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit with code 1 if any errors, warnings, or unverified arXiv entries are found.",
    )
    args = parser.parse_args(argv)

    all_entries: List[BibEntry] = []
    parse_findings: List[Finding] = []
    for path in args.bib_files:
        if not path.exists():
            print(f"Error: file not found: {path}", file=sys.stderr)
            return 2
        entries, pf = parse_bib_file(path)
        all_entries.extend(entries)
        parse_findings.extend(pf)

    audit_findings, arxiv_records = audit_entries(all_entries)
    findings = parse_findings + audit_findings

    if args.json:
        payload = {
            "files": [str(p) for p in args.bib_files],
            "entries_parsed": len(all_entries),
            "summary": {
                "errors": sum(1 for f in findings if f.severity == "error"),
                "warnings": sum(1 for f in findings if f.severity == "warning"),
                "arxiv_preprints": len(arxiv_records),
            },
            "findings": [asdict(f) for f in findings],
            "arxiv_preprints": [asdict(r) for r in arxiv_records],
        }
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        print(format_text_report(args.bib_files, len(all_entries), findings, arxiv_records), end="")

    if args.strict and (findings or arxiv_records):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
