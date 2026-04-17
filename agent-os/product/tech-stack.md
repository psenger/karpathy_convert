# Tech Stack

## Storage

**Plain markdown on disk** — portability, no vendor lock-in, every tool can read it

## Viewer / IDE

**Obsidian** — graph view, backlinks, plugin ecosystem; used as reader, not as authoring tool for the wiki layer

## Version Control

**Git** — rollback, history, remote backup; vault committed as a repo

## Conversion

**Python (`karpathy_convert.py`)** — stdlib-only for the structural pass; `anthropic` package optional for `--llm` flag

## Agent

**Claude Code (primary)** — best MCP story, file-first workflow; agent-agnostic skill files also work with Cursor, Aider, opencode

## LLM Backend

**Claude API (Sonnet/Opus) + Ollama fallback**
- Claude API for compile passes (quality when it matters)
- Ollama local (Llama 3.x, Qwen) for classification, lint, small compiles (free, fully local)

## Search

**SQLite FTS5** — local full-text search with BM25 ranking; zero dependencies, fast

## MCP

**Custom tools exposing the vault** — `search_vault`, `read_note`, `list_raw_unprocessed`; bridges agent ↔ vault

## Automation

**Cron / launchd / Obsidian plugins** — scheduled compile passes, post-capture triggers

---

## Frontmatter Convention

```yaml
---
status: raw | compiled | stale
type: concept | moc | person | paper | note
summary: "One-line retrieval aid for the agent"
source: https://...              # raw/ items only
tags: [topic, subtopic]
updated: YYYY-MM-DD
---
```

## Folder Convention

```
vault/
├── CLAUDE.md                    # Agent instructions
├── raw/                         # Inbox — human drops, agent reads
│   ├── readwise/
│   ├── web/
│   └── inbox/
├── Concepts/                    # Compiled wiki
├── MOCs/
├── _indexes/                    # Auto-generated — do not hand-edit
│   ├── master.md
│   ├── tags.md
│   └── recent.md
└── _meta/
    ├── DECISIONS.md
    ├── scripts/
    └── logs/
```
