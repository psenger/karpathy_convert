# Product Mission

## Problem

Obsidian users who want to adopt Karpathy's LLM-wiki pattern face a structural migration problem: their existing vault is a mix of raw captures and synthesized notes, all co-mingled. Restructuring it manually — separating raw from compiled, adding the right frontmatter, creating the `raw/` inbox and index directories, and wiring up agent instructions — is tedious, error-prone, and easy to get wrong at scale.

## Target Users

Obsidian users with an existing vault who want to convert it to the Karpathy LLM-wiki pattern: a three-layer architecture (raw sources / compiled wiki / schema) where the LLM owns the wiki layer and the human owns the raw inputs.

## Solution

`karpathy_convert.py` is a porting tool — a single-file Python CLI that automatically migrates an existing Obsidian vault into the Karpathy LLM-wiki structure as documented in `docs/`. It:

- **Classifies** every note as `raw` or `compiled` using heuristics (folder names, frontmatter keys, content signals)
- **Optionally uses Claude** to resolve ambiguous notes the heuristics can't confidently classify
- **Moves raw material** into the `raw/` inbox layer without touching synthesized notes
- **Stamps frontmatter** (`status: raw | compiled`) on every note so the agent can navigate by metadata
- **Generates the schema layer** — writes a `CLAUDE.md` into the vault with the agent instructions that make the LLM-wiki pattern work
- **Dry-runs by default** — every destructive operation requires `--apply`, with an optional `--backup` before anything moves

## Guiding Principles

1. Port the vault, don't replace it — preserve the user's synthesized writing
2. Dry-run everything destructive
3. Heuristics first, LLM as fallback for ambiguous cases
4. Stdlib-only for the core pass — no dependencies required
5. Output is a plain markdown vault any agent can work with
6. The tool teaches the pattern by generating the schema layer for you
