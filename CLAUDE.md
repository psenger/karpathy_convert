# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What This Project Does

`karpathy_convert.py` is a single-file Python utility that migrates an existing Obsidian vault into Karpathy's LLM Wiki pattern — a three-layer architecture with a `raw/` layer (immutable source material), a wiki layer (synthesized concept pages), and a schema layer (a `CLAUDE.md` with instructions for Claude Code agents).

## Running the Tool

```bash
# Dry run (no changes, previews first 25 files)
python karpathy_convert.py /path/to/vault

# Generate full classification report
python karpathy_convert.py /path/to/vault --report plan.json

# Apply changes (move raw files, add frontmatter)
python karpathy_convert.py /path/to/vault --apply --backup

# Use Claude to classify ambiguous notes (requires ANTHROPIC_API_KEY)
python karpathy_convert.py /path/to/vault --apply --llm
```

No build step, no dependencies for core use — stdlib only. The `anthropic` package is only required when using `--llm`.

## Architecture

Everything lives in `karpathy_convert.py` (417 lines). The flow:

1. Walk all `.md` files in the vault
2. `classify_note()` scores each note: `raw_score` vs `compiled_score` using heuristics (frontmatter keys, folder names, wikilink count, word count, URL patterns)
3. Optional: `classify_with_llm()` re-examines "unsorted" notes via the Claude API
4. Dry-run prints a sample; `--apply` calls `apply_conversion()` which moves files and writes frontmatter
5. Writes a JSON classification log to `_meta/logs/convert-*.json`
6. Optionally writes an embedded `CLAUDE.md` schema into the vault (lines 297–337) for ongoing agent use

**Tuning the classifier**: Edit the constants at the top of the file (`RAW_FRONTMATTER_KEYS`, `RAW_FOLDER_NAMES`, `COMPILED_SIGNALS`, etc.) before running on a new vault. The scoring formula is `raw_score / (raw_score + compiled_score + 1)` for confidence.

## Docs

`/docs/` contains six companion guides explaining the Karpathy LLM Wiki pattern (not code docs):

- `karpathy-index.md` — overview and entry point
- `karpathy-core-concepts.md` — three-layer architecture rationale
- `karpathy-workflow.md` — ingest/query/lint operational guide
- `karpathy-schema-example.md` — full schema with a working `CLAUDE.md` example
