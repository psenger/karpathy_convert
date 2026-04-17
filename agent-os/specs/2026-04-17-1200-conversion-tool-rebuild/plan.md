# Plan: Rebuild karpathy_convert.py

## Context

The existing `karpathy_convert.py` was written as a throwaway prototype. It works but has several issues: LLM warnings go to stdout instead of stderr, the frontmatter parser silently drops nested YAML, there's no filename collision handling during moves, no `--output` flag for non-destructive conversion, and the LLM pass is hardcoded to Anthropic with no way to point it at Ollama or another backend.

The rebuild replaces it with a clean, well-structured single-file Python CLI (stdlib-only for the core pass) that implements the same feature set correctly, adds `--output` and multi-backend LLM support, and follows all four documented CLI standards.

---

## Task 1: Save spec documentation ✓

`agent-os/specs/2026-04-17-1200-conversion-tool-rebuild/` created with plan.md, shape.md, standards.md, references.md.

---

## Task 2: Write the new karpathy_convert.py

Replace the existing file entirely.

### Full CLI interface

```
python karpathy_convert.py <vault>
python karpathy_convert.py <vault> --report plan.json
python karpathy_convert.py <vault> --apply --backup
python karpathy_convert.py <vault> --apply --output /path/to/new-vault
python karpathy_convert.py <vault> --apply --llm
python karpathy_convert.py <vault> --apply --llm --llm-host http://localhost:11434 --llm-model llama3.2:latest
python karpathy_convert.py <vault> --apply --sample 50
```

### New flags

| Flag | Default | Description |
|---|---|---|
| `--output <dir>` | None (mutate in place) | Copy vault to `<dir>` first, apply changes there. Original vault untouched. |
| `--llm` | Off | Enable LLM classification pass for unsorted notes |
| `--llm-model <name>` | `claude-haiku-4-5-20251001` | Model name |
| `--llm-host <url>` | None (Anthropic) | Base URL for OpenAI-compatible endpoint (Ollama, etc.) |
| `--llm-api-key <key>` | `ANTHROPIC_API_KEY` or `OPENAI_API_KEY` env var | API key override |

### Internal sections

1. Constants
2. NoteClassification dataclass
3. Frontmatter parser
4. Classifier (heuristic scoring)
5. LLM backends (_classify_via_anthropic, _classify_via_openai_compat)
6. LLM orchestrator (classify_with_llm)
7. Pre-flight validation (validate_vault)
8. Application (apply_conversion — --output, safe_move, frontmatter stamping)
9. Schema injection (write_claude_md — collision guard)
10. Reporting (print_summary, write_report)
11. Main (argparse, orchestration)

---

## Task 3: Verify

1. Dry-run against test directory — prints summary, touches nothing
2. `--apply --backup` — backup created; files moved; frontmatter stamped; CLAUDE.md written
3. `--apply --output /tmp/out` — original unchanged; converted copy at output path
4. `--llm` without API key — warning on stderr, exit code 0
5. `--llm --llm-host http://localhost:11434` — degrades gracefully if Ollama not running
6. Existing `CLAUDE.md` in vault — writes `CLAUDE.karpathy.md` instead
7. `--report plan.json` — valid JSON; counts match summary
8. Filename collision — both files moved with `_1` suffix, no error

---

## Files

- **Replace:** `karpathy_convert.py`
- **Created:** `agent-os/specs/2026-04-17-1200-conversion-tool-rebuild/` (4 files)
