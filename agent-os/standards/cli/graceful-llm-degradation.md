---
name: Graceful LLM Degradation
description: Missing anthropic package or API key warns on stderr and continues; never fails
type: project
---

# Graceful LLM Degradation

The `--llm` pass is optional. If the `anthropic` package is missing or `ANTHROPIC_API_KEY` is unset, warn on stderr and continue without the LLM step.

```python
if not os.getenv("ANTHROPIC_API_KEY"):
    print("  warning: ANTHROPIC_API_KEY not set — skipping LLM pass", file=sys.stderr)
    return
```

- Write to stderr so scripts/CI can detect the skip without parsing stdout
- Never raise an exception or exit non-zero — the heuristic pass alone is a valid result
- The same pattern applies to any future optional dependency: warn + continue, don't fail

> **Note:** current implementation prints to stdout — update to stderr to match this standard.
