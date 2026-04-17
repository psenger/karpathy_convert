# Conversion Tool Rebuild — Shaping Notes

## Scope

Rebuild `karpathy_convert.py` from scratch. Replace the existing throwaway prototype with a clean, well-structured single-file Python CLI (stdlib-only for the core pass) that migrates an existing Obsidian vault into the Karpathy LLM-wiki three-layer pattern.

Same feature set as the existing tool, plus fixes for known bugs and two new capabilities: `--output` for non-destructive conversion and multi-backend LLM support (Anthropic + Ollama/OpenAI-compat).

## Decisions

- **Single file, stdlib-only core** — easy to distribute; `anthropic` package is optional dep for `--llm` without `--llm-host`
- **`--output <dir>` added** — copy vault to output dir before applying; original untouched. `--backup` remains for in-place safety.
- **LLM flags expanded** — `--llm`, `--llm-model`, `--llm-host`, `--llm-api-key`. If `--llm-host` is set, use urllib + OpenAI-compat endpoint (works for Ollama, any proxy). If not, use anthropic package.
- **`--llm` is NOT part of the original Karpathy spec** — it is a practical extension. The original gist uses the LLM only for wiki compilation, not for vault classification.
- **LLM degradation warnings → stderr** — fixes the existing bug where warnings went to stdout
- **Collision-safe moves** — `safe_move()` appends `_1`, `_2` suffixes instead of raising on conflict
- **Pre-flight validation** — `validate_vault()` checks dir existence, readability, non-empty before any work begins
- **CLAUDE.md embedded schema** — use the practical working schema from `docs/karpathy-schema-example.md` (Section 2), not the abstract gist

## Context

- **Visuals:** None (CLI tool)
- **References:** Existing `karpathy_convert.py` (417 lines, analyzed in references.md)
- **Product alignment:** This is Phase 0–1 of the roadmap — the migration/porting tool only. Agent workflow (Phase 2–3) is out of scope.
- **Original source:** Karpathy's gist at `docs/karpathy-llm-wiki-original.md`

## Standards Applied

- `cli/dry-run-by-default` — all mutations require `--apply`
- `cli/backup-before-destructive-ops` — `--backup` copies vault to timestamped sibling
- `cli/graceful-llm-degradation` — warn on stderr, never exit non-zero
- `cli/claude-md-collision-guard` — `CLAUDE.md` exists → write `CLAUDE.karpathy.md`
