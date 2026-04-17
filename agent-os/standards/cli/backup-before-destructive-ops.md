---
name: Backup Before Destructive Ops
description: --backup copies vault to a timestamped sibling dir before any file mutations
type: project
---

# Backup Before Destructive Ops

When `--backup` is passed alongside `--apply`, copy the entire vault to a timestamped sibling directory before touching any files.

```python
backup_dir = vault.parent / f"{vault.name}.backup.{datetime.now():%Y%m%d_%H%M%S}"
shutil.copytree(vault, backup_dir,
    ignore=shutil.ignore_patterns(".obsidian/workspace*", ".trash", ".git"))
```

- Backup goes to `<vault-name>.backup.YYYYMMDD_HHMMSS` as a sibling of the vault root
- Exclude `.obsidian/workspace*`, `.trash`, and `.git` — these are session state, deleted files, or regenerable; not user data worth preserving
- The backup is a full copy, not a diff — simple to restore by renaming
