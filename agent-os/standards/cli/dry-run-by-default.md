---
name: Dry-Run by Default
description: All mutating commands require explicit --apply; default mode only previews
type: project
---

# Dry-Run by Default

All commands that mutate files require an explicit `--apply` flag. Default mode only reads and previews.

```bash
# safe — preview only
python karpathy_convert.py /vault

# required to make changes
python karpathy_convert.py /vault --apply
```

- Never make the destructive path the default, even for convenience flags
- Reason: the classifier is heuristic-based (not guaranteed correct) AND a vault can have thousands of files — an accidental run against the wrong path is unrecoverable without a backup
- Any new subcommand or flag that moves, writes, or deletes files must follow this pattern
