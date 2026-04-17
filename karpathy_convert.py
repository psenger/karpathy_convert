#!/usr/bin/env python3
"""
karpathy_convert.py — Migrate an existing Obsidian vault to the Karpathy LLM-wiki pattern.

Three-layer architecture:
  raw/      — immutable source material (moved here by this tool)
  wiki/*    — compiled synthesis layer (your existing notes; agent writes to it going forward)
  _meta/    — CLAUDE.md schema, logs, indexes

DRY RUN by default. Nothing is mutated unless you pass --apply.

Usage:
    python karpathy_convert.py /vault                             # dry-run preview
    python karpathy_convert.py /vault --report plan.json          # full classification report
    python karpathy_convert.py /vault --apply --backup            # apply in-place with backup
    python karpathy_convert.py /vault --apply --output /new-vault # apply to a copy (non-destructive)
    python karpathy_convert.py /vault --apply --llm               # use Anthropic for ambiguous notes
    python karpathy_convert.py /vault --apply --llm \\
        --llm-host http://localhost:11434 \\
        --llm-model llama3.2:latest                               # use Ollama

Requirements:
    Core pass: stdlib only.
    --llm without --llm-host: pip install anthropic
    --llm with --llm-host: stdlib only (uses urllib + OpenAI-compatible endpoint)
"""

import argparse
import json
import os
import re
import shutil
import sys
import urllib.request
import urllib.error
from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path
from typing import Optional

# ---------------------------------------------------------------------------
# Constants — tune these for your vault before running
# ---------------------------------------------------------------------------

RAW_FRONTMATTER_KEYS = {"source", "url", "clipped_from", "imported_from", "link"}
RAW_FOLDER_NAMES = {
    "clippings", "inbox", "raw", "sources", "literature",
    "web", "articles", "readwise", "kindle", "pocket", "captures",
}
RAW_FILENAME_PATTERNS = [
    r".*clipped.*",
    r".*(highlight|kindle|readwise).*",
]

COMPILED_FOLDER_NAMES = {
    "concepts", "permanent", "evergreen", "zettelkasten", "zettel",
    "mocs", "atlas", "notes", "wiki", "topics",
}
COMPILED_TYPE_VALUES = {"concept", "moc", "permanent", "evergreen", "zettel", "topic"}

SKIP_DIRS = {".obsidian", ".trash", "_meta", "_indexes", ".git"}

DEFAULT_LLM_MODEL_ANTHROPIC = "claude-haiku-4-5-20251001"
DEFAULT_LLM_MODEL_OLLAMA = "llama3.2:latest"

# ---------------------------------------------------------------------------
# CLAUDE.md — embedded schema injected into converted vaults
# ---------------------------------------------------------------------------

CLAUDE_MD = """\
# LLM Wiki Schema

This vault follows Karpathy's LLM-wiki pattern. Read this file at the start of every session.

## Project Structure

- `raw/`               — immutable source material. NEVER modify files here.
- `raw/assets/`        — locally downloaded images referenced by raw articles.
- `_indexes/`          — auto-generated indexes (master.md, tags.md). Do not hand-edit.
- `_meta/`             — this file, activity log, conversion logs.
- `_meta/log.md`       — append-only activity log. Never truncate.
- `_meta/index.md`     — master catalog of all wiki pages. Update on every ingest.
- Everything else      — the compiled wiki layer. You own this. Human reads; you write.

## Frontmatter Convention

Every wiki page should have:

```yaml
---
status: raw | compiled | stale
type: concept | moc | person | paper | note | comparison | synthesis
summary: "One-line retrieval aid"
sources: [list of raw/ files referenced]
related: [list of wiki pages linked]
updated: YYYY-MM-DD
confidence: high | medium | low
---
```

Confidence levels:
- `high` — 3+ concordant sources
- `medium` — 1–2 sources, or sources partially agree
- `low` — single source, extrapolated, or sources conflict

## Your Job (as the agent)

**Compile raw → wiki.** When asked to "compile raw":
1. Read every file in `raw/` with `status: raw`
2. Extract key information; discuss takeaways with the user
3. Write or update concept pages in the wiki with full frontmatter
4. Cross-link with `[[wikilinks]]`
5. Update `_meta/index.md` with any new pages
6. Flip the source note's frontmatter to `status: compiled`
7. Append to `_meta/log.md`: `## [YYYY-MM-DD] ingest | [Source Title]`

A single ingest may touch 10–15 wiki pages. That is expected and correct.

**Query.** When asked a question:
1. Read `_meta/index.md` to find relevant pages
2. Read those pages and follow links as needed
3. Synthesize an answer with `[[wiki-link]]` citations
4. If the answer is valuable, offer to file it as a new wiki page
5. Append to `_meta/log.md`: `## [YYYY-MM-DD] query | [Question Summary]`

**Lint.** When asked to "lint":
1. Check for contradictions between pages
2. Find orphan pages with no inbound links
3. List concepts mentioned but lacking their own page
4. Identify stale claims (check updated date vs. newer sources)
5. Suggest 3–5 questions worth investigating next
6. Append to `_meta/log.md`: `## [YYYY-MM-DD] lint | [Brief summary]`

## Conflict Resolution

When sources contradict each other:
- Note the contradiction explicitly in both affected pages
- Set confidence to `low` or `medium` on the affected claim
- Do NOT silently prefer one source
- Flag it in the lint output

## Don't Hallucinate

If a claim in a wiki page isn't traceable back to `raw/` or a prior wiki page, flag it.
Never invent sources. Confidence `low` is better than a fabricated citation.
"""

# ---------------------------------------------------------------------------
# LLM classification prompt
# ---------------------------------------------------------------------------

LLM_PROMPT = """\
Classify this Obsidian note for migration to Karpathy's LLM-wiki pattern.

Decide whether this note is:
- "raw": imported source material — clipped articles, highlights, meeting transcripts,
  captures, reference material. The user did NOT synthesize it themselves.
- "compiled": a synthesized concept/MOC/evergreen note the user wrote in their own
  voice, weaving ideas together. The wiki layer.

Respond with a single JSON object: {{"classification": "raw" | "compiled", "reason": "..."}}

Filename: {name}
First 1500 chars:
---
{excerpt}
---"""


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------

@dataclass
class NoteClassification:
    path: str
    classification: str   # "raw" | "compiled" | "unsorted"
    confidence: float
    reasons: list = field(default_factory=list)
    raw_score: int = 0
    compiled_score: int = 0


# ---------------------------------------------------------------------------
# Frontmatter parser — lightweight, no PyYAML dep
# Handles simple key: value pairs. Skips nested/indented lines silently.
# ---------------------------------------------------------------------------

def parse_frontmatter(content: str) -> tuple[dict, str]:
    if not (content.startswith("---\n") or content.startswith("---\r\n")):
        return {}, content
    m = re.search(r"\n---\s*\n", content[4:])
    if not m:
        return {}, content
    fm_text = content[4 : 4 + m.start()]
    body = content[4 + m.end() :]
    fm: dict = {}
    for line in fm_text.splitlines():
        if ":" not in line or line.startswith(" ") or line.startswith("\t"):
            continue  # skip nested/indented YAML lines
        key, _, value = line.partition(":")
        fm[key.strip().lower()] = value.strip().strip("\"'")
    return fm, body


def serialize_frontmatter(fm: dict, body: str) -> str:
    if not fm:
        return body
    lines = ["---"]
    for k, v in fm.items():
        lines.append(f"{k}: {v}")
    lines += ["---", ""]
    return "\n".join(lines) + body


# ---------------------------------------------------------------------------
# Classifier
# ---------------------------------------------------------------------------

def classify_note(path: Path, vault_root: Path) -> NoteClassification:
    rel = path.relative_to(vault_root)
    try:
        content = path.read_text(encoding="utf-8", errors="replace")
    except Exception as e:
        return NoteClassification(str(rel), "unsorted", 0.0, [f"read error: {e}"])

    fm, body = parse_frontmatter(content)
    reasons: list[str] = []
    raw_score = 0
    compiled_score = 0

    # Frontmatter keys signal raw source material
    for key in RAW_FRONTMATTER_KEYS:
        if key in fm and fm[key]:
            raw_score += 2
            reasons.append(f"frontmatter '{key}' present")
            break

    # Folder names
    folders = [p.lower() for p in rel.parts[:-1]]
    for folder in folders:
        if folder in RAW_FOLDER_NAMES:
            raw_score += 3
            reasons.append(f"in folder '{folder}' (raw)")
        if folder in COMPILED_FOLDER_NAMES:
            compiled_score += 3
            reasons.append(f"in folder '{folder}' (compiled)")

    # type: field
    if "type" in fm and fm["type"].lower() in COMPILED_TYPE_VALUES:
        compiled_score += 3
        reasons.append(f"type: {fm['type']}")

    # Content signals
    wikilinks = len(re.findall(r"\[\[[^\]]+\]\]", body))
    word_count = len(body.split())
    has_url_early = bool(re.search(r"https?://", body[:300]))

    if word_count > 300 and wikilinks >= 3:
        compiled_score += 2
        reasons.append(f"{word_count}w, {wikilinks} wikilinks")

    if word_count < 150 and has_url_early:
        raw_score += 2
        reasons.append(f"short ({word_count}w) with URL near top")

    if word_count > 1500 and wikilinks == 0:
        raw_score += 1
        reasons.append(f"long ({word_count}w), no wikilinks — looks imported")

    # Filename patterns
    name = path.stem.lower()
    for pattern in RAW_FILENAME_PATTERNS:
        if re.search(pattern, name):
            raw_score += 1
            reasons.append(f"filename matches /{pattern}/")

    total = raw_score + compiled_score
    if raw_score > compiled_score and raw_score >= 2:
        return NoteClassification(
            str(rel), "raw", raw_score / (total + 1), reasons, raw_score, compiled_score
        )
    if compiled_score > raw_score and compiled_score >= 2:
        return NoteClassification(
            str(rel), "compiled", compiled_score / (total + 1), reasons, raw_score, compiled_score
        )
    return NoteClassification(
        str(rel), "unsorted", 0.0, reasons or ["no strong signal"], raw_score, compiled_score
    )


# ---------------------------------------------------------------------------
# LLM backends
# ---------------------------------------------------------------------------

def _classify_via_anthropic(
    name: str,
    excerpt: str,
    model: str,
    api_key: Optional[str],
) -> Optional[dict]:
    key = api_key or os.getenv("ANTHROPIC_API_KEY")
    if not key:
        print("  warning: ANTHROPIC_API_KEY not set — skipping LLM pass", file=sys.stderr)
        return None
    try:
        from anthropic import Anthropic
    except ImportError:
        print("  warning: anthropic package not installed — skipping LLM pass", file=sys.stderr)
        print("  hint: pip install anthropic", file=sys.stderr)
        return None

    try:
        client = Anthropic(api_key=key)
        msg = client.messages.create(
            model=model,
            max_tokens=200,
            messages=[{"role": "user", "content": LLM_PROMPT.format(name=name, excerpt=excerpt)}],
        )
        text = "".join(b.text for b in msg.content if hasattr(b, "text"))
        m = re.search(r"\{.*\}", text, re.DOTALL)
        return json.loads(m.group()) if m else None
    except Exception as e:
        print(f"  warning: Anthropic API error ({e}) — skipping this note", file=sys.stderr)
        return None


def _classify_via_openai_compat(
    name: str,
    excerpt: str,
    model: str,
    host: str,
    api_key: Optional[str],
) -> Optional[dict]:
    base = host.rstrip("/")
    url = f"{base}/v1/chat/completions"
    key = api_key or os.getenv("OPENAI_API_KEY") or "ollama"  # Ollama ignores the key

    payload = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": LLM_PROMPT.format(name=name, excerpt=excerpt)}],
        "max_tokens": 200,
    }).encode()

    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read())
        text = data["choices"][0]["message"]["content"]
        m = re.search(r"\{.*\}", text, re.DOTALL)
        return json.loads(m.group()) if m else None
    except urllib.error.URLError as e:
        print(f"  warning: LLM host unreachable ({host}): {e} — skipping LLM pass", file=sys.stderr)
        return None
    except Exception as e:
        print(f"  warning: LLM error ({e}) — skipping this note", file=sys.stderr)
        return None


# ---------------------------------------------------------------------------
# LLM orchestrator
# ---------------------------------------------------------------------------

def classify_with_llm(
    unsorted: list[NoteClassification],
    vault: Path,
    model: str,
    llm_host: Optional[str],
    api_key: Optional[str],
) -> None:
    if not unsorted:
        return

    use_openai_compat = bool(llm_host)
    if use_openai_compat:
        effective_model = model if model != DEFAULT_LLM_MODEL_ANTHROPIC else DEFAULT_LLM_MODEL_OLLAMA
    else:
        effective_model = model

    print(f"  Classifying {len(unsorted)} unsorted notes via LLM ({effective_model})...")

    for cls in unsorted:
        full = vault / cls.path
        try:
            excerpt = full.read_text(encoding="utf-8", errors="replace")[:1500]
        except Exception:
            continue

        if use_openai_compat:
            result = _classify_via_openai_compat(full.name, excerpt, effective_model, llm_host, api_key)
        else:
            result = _classify_via_anthropic(full.name, excerpt, effective_model, api_key)

        if result and "classification" in result:
            cls.classification = result["classification"]
            cls.confidence = 0.8
            cls.reasons.append(f"LLM: {result.get('reason', '')[:80]}")


# ---------------------------------------------------------------------------
# Pre-flight validation
# ---------------------------------------------------------------------------

def validate_vault(vault: Path) -> None:
    if not vault.exists():
        sys.exit(f"Error: path does not exist: {vault}")
    if not vault.is_dir():
        sys.exit(f"Error: not a directory: {vault}")
    if not os.access(vault, os.R_OK):
        sys.exit(f"Error: directory is not readable: {vault}")
    md_files = list(vault.glob("*.md")) + list(vault.glob("**/*.md"))
    if not md_files:
        sys.exit(f"Error: no .md files found in {vault}")


# ---------------------------------------------------------------------------
# File utilities
# ---------------------------------------------------------------------------

def safe_move(src: Path, dst: Path) -> Path:
    """Move src to dst, appending _1/_2/... if dst already exists."""
    if not dst.exists():
        shutil.move(str(src), str(dst))
        return dst
    stem, suffix = dst.stem, dst.suffix
    i = 1
    while True:
        candidate = dst.parent / f"{stem}_{i}{suffix}"
        if not candidate.exists():
            shutil.move(str(src), str(candidate))
            return candidate
        i += 1


def add_status_frontmatter(path: Path, status: str) -> None:
    try:
        content = path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return
    fm, body = parse_frontmatter(content)
    if "status" in fm:
        return
    fm["status"] = status
    path.write_text(serialize_frontmatter(fm, body), encoding="utf-8")


# ---------------------------------------------------------------------------
# Application
# ---------------------------------------------------------------------------

def apply_conversion(
    vault: Path,
    classifications: list[NoteClassification],
    backup: bool,
    output: Optional[Path],
) -> None:
    # If --output, copy vault to output dir and work there
    if output:
        if output.exists():
            sys.exit(f"Error: --output path already exists: {output}")
        print(f"Copying vault to {output}...")
        shutil.copytree(
            vault, output,
            ignore=shutil.ignore_patterns(".obsidian/workspace*", ".trash", ".git"),
        )
        work_vault = output
    else:
        work_vault = vault

    # If --backup (in-place only), copy first
    if backup and not output:
        backup_dir = work_vault.parent / f"{work_vault.name}.backup.{datetime.now():%Y%m%d_%H%M%S}"
        print(f"Backing up vault to {backup_dir}...")
        shutil.copytree(
            work_vault, backup_dir,
            ignore=shutil.ignore_patterns(".obsidian/workspace*", ".trash", ".git"),
        )

    # Ensure required directories exist
    (work_vault / "raw").mkdir(exist_ok=True)
    (work_vault / "_indexes").mkdir(exist_ok=True)
    (work_vault / "_meta" / "logs").mkdir(parents=True, exist_ok=True)

    moved = stamped = skipped = 0
    for cls in classifications:
        src = work_vault / cls.path
        if not src.exists():
            skipped += 1
            continue

        if cls.classification == "raw":
            already_raw = cls.path.startswith("raw" + os.sep) or cls.path.startswith("raw/")
            if already_raw:
                add_status_frontmatter(src, "raw")
                stamped += 1
            else:
                target = work_vault / "raw" / cls.path
                target.parent.mkdir(parents=True, exist_ok=True)
                final = safe_move(src, target)
                add_status_frontmatter(final, "raw")
                moved += 1

        elif cls.classification == "compiled":
            add_status_frontmatter(src, "compiled")
            stamped += 1

        # unsorted: leave in place, no frontmatter change

    log_path = work_vault / "_meta" / "logs" / f"convert-{datetime.now():%Y%m%d-%H%M%S}.json"
    log_path.write_text(json.dumps([asdict(c) for c in classifications], indent=2))

    target_desc = str(output) if output else "vault"
    print(f"  Moved to raw/:     {moved}")
    print(f"  Stamped in place:  {stamped}")
    if skipped:
        print(f"  Skipped (missing): {skipped}")
    print(f"  Log: {log_path}")
    print(f"  Applied to: {target_desc}")


# ---------------------------------------------------------------------------
# Schema injection
# ---------------------------------------------------------------------------

def write_claude_md(vault: Path) -> None:
    target = vault / "CLAUDE.md"
    if target.exists():
        target = vault / "CLAUDE.karpathy.md"
        print(f"  (CLAUDE.md already exists — wrote schema to {target.name} instead)")
    target.write_text(CLAUDE_MD, encoding="utf-8")
    print(f"  Schema: {target.name}")


# ---------------------------------------------------------------------------
# Classification scan
# ---------------------------------------------------------------------------

def plan_conversion(vault: Path) -> list[NoteClassification]:
    results: list[NoteClassification] = []
    count = 0
    for md in vault.rglob("*.md"):
        if any(part in SKIP_DIRS for part in md.parts):
            continue
        results.append(classify_note(md, vault))
        count += 1
        if count % 500 == 0:
            print(f"  Scanned {count} files...", flush=True)
    return results


# ---------------------------------------------------------------------------
# Reporting
# ---------------------------------------------------------------------------

def print_summary(classifications: list[NoteClassification]) -> None:
    n = len(classifications)
    if not n:
        print("No notes found.")
        return
    raw = sum(1 for c in classifications if c.classification == "raw")
    comp = sum(1 for c in classifications if c.classification == "compiled")
    uns = sum(1 for c in classifications if c.classification == "unsorted")
    print(f"\nTotal notes : {n}")
    print(f"  raw       : {raw:>5}  ({raw / n * 100:.0f}%)")
    print(f"  compiled  : {comp:>5}  ({comp / n * 100:.0f}%)")
    print(f"  unsorted  : {uns:>5}  ({uns / n * 100:.0f}%)")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    ap.add_argument("vault", type=Path, help="Path to your Obsidian vault root")
    ap.add_argument("--apply", action="store_true", help="Apply the conversion (default is dry-run)")
    ap.add_argument("--backup", action="store_true", help="Copy vault to sibling .backup dir before applying")
    ap.add_argument("--output", type=Path, metavar="DIR", help="Write converted vault to DIR (original untouched)")
    ap.add_argument("--report", type=Path, metavar="FILE", help="Write full classification JSON to FILE")
    ap.add_argument("--sample", type=int, default=25, metavar="N", help="Number of rows to show in dry-run output (default: 25)")
    ap.add_argument("--llm", action="store_true", help="Use LLM to classify ambiguous notes")
    ap.add_argument("--llm-model", default=DEFAULT_LLM_MODEL_ANTHROPIC, metavar="MODEL", help="LLM model name (default: claude-haiku-4-5-20251001)")
    ap.add_argument("--llm-host", metavar="URL", help="OpenAI-compatible API base URL (e.g. http://localhost:11434 for Ollama)")
    ap.add_argument("--llm-api-key", metavar="KEY", help="API key override (default: ANTHROPIC_API_KEY or OPENAI_API_KEY env var)")
    args = ap.parse_args()

    validate_vault(args.vault)

    print(f"Scanning {args.vault}...")
    classifications = plan_conversion(args.vault)
    if not classifications:
        sys.exit("No .md files found.")

    if args.llm:
        unsorted = [c for c in classifications if c.classification == "unsorted"]
        classify_with_llm(unsorted, args.vault, args.llm_model, args.llm_host, args.llm_api_key)

    print_summary(classifications)

    if args.report:
        args.report.write_text(json.dumps([asdict(c) for c in classifications], indent=2))
        print(f"\nFull report: {args.report}")

    if not args.apply:
        print(f"\n--- DRY RUN — sample of {args.sample} ---")
        for c in classifications[: args.sample]:
            print(f"  [{c.classification:8}] {c.path}")
            if c.reasons:
                print(f"             ↳ {'; '.join(c.reasons[:2])}")
        print("\nAdd --apply to execute.  Add --backup (or --output DIR) for safety.")
        return

    print("\nApplying conversion...")
    apply_conversion(args.vault, classifications, args.backup, args.output)

    # Write CLAUDE.md into the target vault (output dir if specified, else vault root)
    target_vault = args.output if args.output else args.vault
    write_claude_md(target_vault)

    print("\nDone. Open the vault in Claude Code and tell it to `compile raw`.")


if __name__ == "__main__":
    main()
