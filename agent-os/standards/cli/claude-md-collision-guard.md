---
name: CLAUDE.md Collision Guard
description: Never overwrite an existing CLAUDE.md; fall back to CLAUDE.karpathy.md
type: project
---

# CLAUDE.md Collision Guard

Never silently overwrite an existing `CLAUDE.md`. If it exists, write to `CLAUDE.karpathy.md` and tell the user.

```python
target = vault / "CLAUDE.md"
if target.exists():
    target = vault / "CLAUDE.karpathy.md"
    print(f"  (CLAUDE.md exists — wrote to {target.name} instead)")
target.write_text(CLAUDE_MD, encoding="utf-8")
```

- `CLAUDE.md` is the active agent schema for the vault — destroying it silently breaks the user's existing agent workflow
- Broader principle: the tool is additive, never destructive. Any file the tool would overwrite must either be opt-in or written under a different name
- The fallback name (`CLAUDE.karpathy.md`) is namespaced to this tool so it doesn't collide with other tooling
