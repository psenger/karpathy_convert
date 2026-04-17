# Standards for Conversion Tool Rebuild

The following standards apply to this work.

---

## cli/dry-run-by-default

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

---

## cli/backup-before-destructive-ops

When `--backup` is passed alongside `--apply`, copy the entire vault to a timestamped sibling directory before touching any files.

```python
backup_dir = vault.parent / f"{vault.name}.backup.{datetime.now():%Y%m%d_%H%M%S}"
shutil.copytree(vault, backup_dir,
    ignore=shutil.ignore_patterns(".obsidian/workspace*", ".trash", ".git"))
```

- Backup goes to `<vault-name>.backup.YYYYMMDD_HHMMSS` as a sibling of the vault root
- Exclude `.obsidian/workspace*`, `.trash`, and `.git` — these are session state, deleted files, or regenerable; not user data worth preserving
- The backup is a full copy, not a diff — simple to restore by renaming

---

## cli/graceful-llm-degradation

The `--llm` pass is optional. If the `anthropic` package is missing or `ANTHROPIC_API_KEY` is unset, warn on stderr and continue without the LLM step.

```python
if not os.getenv("ANTHROPIC_API_KEY"):
    print("  warning: ANTHROPIC_API_KEY not set — skipping LLM pass", file=sys.stderr)
    return
```

- Write to stderr so scripts/CI can detect the skip without parsing stdout
- Never raise an exception or exit non-zero — the heuristic pass alone is a valid result
- The same pattern applies to any future optional dependency: warn + continue, don't fail

---

## cli/claude-md-collision-guard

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
