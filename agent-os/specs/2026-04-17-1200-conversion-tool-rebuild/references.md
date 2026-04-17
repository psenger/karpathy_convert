# References for Conversion Tool Rebuild

## Existing Implementation

### karpathy_convert.py (prototype — being replaced)

- **Location:** `karpathy_convert.py` (417 lines)
- **Relevance:** Defines the full feature set and CLI interface the rebuild must replicate
- **Key patterns to preserve:**
  - `NoteClassification` dataclass — good structure for serialization, keep it
  - `classify_note()` heuristic scoring — logic is sound, clean it up
  - Dry-run gate in `main()` — the `if not args.apply: ... return` pattern
  - `parse_frontmatter()` / `serialize_frontmatter()` — rewrite to be more robust
  - JSON log to `_meta/logs/convert-*.json` — keep this audit trail
- **Known bugs to fix in rebuild:**
  - LLM degradation warnings go to stdout → must go to stderr
  - `shutil.move()` raises on filename collision → needs `safe_move()` with `_1`/`_2` suffix
  - No pre-flight validation before work starts
  - LLM hardcoded to Anthropic; no Ollama/OpenAI-compat support
  - No `--output` flag for non-destructive conversion

## Design Reference Documents

### docs/karpathy-llm-wiki-original.md
- Karpathy's original gist — the canonical description of the pattern
- Key: LLM classification (`--llm`) is NOT part of the original spec; it is a practical extension we add

### docs/karpathy-schema-example.md
- Section 2 contains the practical working CLAUDE.md schema
- This is what gets embedded in the tool as the `CLAUDE_MD` constant

### docs/karpathy-core-concepts.md
- Three-layer architecture: raw (human input) / wiki (LLM output) / schema (CLAUDE.md)
- Informs the directory structure the tool creates

### docs/karpathy-workflow.md
- Defines the `raw/`, `wiki/`, `output/`, `_meta/` directory conventions
- Informs what directories `apply_conversion()` must create
