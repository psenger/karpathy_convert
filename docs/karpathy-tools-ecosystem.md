---
type: article
title: "Karpathy's LLM Wiki: Tools and Ecosystem"
author: "Philip A Senger"
category: "Artificial Intelligence"
tags:
  - karpathy
  - llm-wiki
  - obsidian
  - obsidian-web-clipper
  - mcp
  - tools
  - knowledge-management
  - markdown
  - git
description: "The complete tool stack for building and operating a Karpathy-style LLM Wiki — Obsidian, MCP servers, qmd, Marp, Dataview, and Git."
summary: >
  Every tool you need to build a production-ready LLM Wiki: Obsidian as the IDE,
  Web Clipper for ingestion, MCP servers to expose the wiki to AI assistants,
  and supporting tools for search, presentation, and version control.
status: draft
date_created: 2026-04-09
date_updated: 2026-04-09
sources:
  - "[Karpathy's LLM Knowledge Bases — antigravity.codes](https://antigravity.codes/blog/karpathy-llm-knowledge-bases)"
  - "[Karpathy's LLM Wiki Idea File — antigravity.codes](https://antigravity.codes/blog/karpathy-llm-wiki-idea-file)"
---

# Karpathy's LLM Wiki: Tools and Ecosystem

The LLM Wiki pattern (see [[karpathy-core-concepts]]) is tool-agnostic in principle, but in practice there is a well-validated stack that works. This guide covers every tool in that stack, what it does, and why it belongs in the setup.

The division of roles is simple: **Obsidian is the IDE; the LLM is the programmer; the wiki is the codebase.** Every tool here supports one of those three roles.

---

## Obsidian — The IDE

Obsidian is the primary interface for reading, navigating, and querying the wiki. It is local-first (all files on disk as plain markdown), has 1.5M+ active users, and renders wikilinks, callouts, and graph views natively.

For the LLM Wiki, Obsidian provides:

- **Graph view** — Visual map of how wiki pages link to each other. Useful for spotting orphaned pages and dense concept clusters.
- **Backlinks panel** — See every wiki page that references the current one. Essential for navigating the compiled knowledge graph.
- **Search** — Full-text search across `raw/`, `wiki/`, and `output/` in a single interface.
- **Dataview plugin** — Query page frontmatter to build dynamic dashboards (e.g., all pages tagged `needs-review`, sorted by `date_updated`).
- **Canvas** — Visual arrangement of wiki pages and their relationships. Useful for presenting the knowledge structure to others.

> [!TIP]
> Use a **dedicated Obsidian vault** for each LLM Wiki, separate from your personal notes vault. Steph Ango (Obsidian CEO) recommends this as the primary safeguard against AI-generated content contaminating hand-written personal knowledge. The two vaults can still cross-link via absolute paths when needed.

---

## Obsidian Web Clipper — Raw Source Ingestion

Web Clipper is the browser extension that converts web pages to markdown and saves them directly into your `raw/` directory. It handles:

- Article text with preserved headings and structure
- Inline images saved locally (critical for LLM vision reference)
- YAML frontmatter generation (title, source URL, date clipped)
- Direct vault targeting — clips land exactly where you want them

This is the primary ingestion tool for web-based sources. The local-first model means everything is immediately available to the LLM without network calls at compilation time.

---

## The Agentic IDE — Where the LLM Lives

The LLM that compiles, queries, and lints the wiki operates from an agentic IDE: Claude Code, Cursor, or similar. The LLM reads the `_meta/CLAUDE.md` schema, operates on the file system directly, and writes output as markdown files.

The key requirement is that the LLM can:

1. Read the entire `_meta/` directory at session start
2. Read and write files in `wiki/` and `output/`
3. Read (but not write) files in `raw/`
4. Run health check scripts if you have them

Any agentic environment that gives the LLM file system access meets these requirements.

---

## MCP Servers — Exposing the Wiki to AI Assistants

Once the wiki is compiled, MCP (Model Context Protocol) servers let you query it from any AI assistant that supports MCP — Claude Desktop, Cursor, and others. Two servers are particularly relevant:

### gnosis-mcp

Loads your markdown wiki files into a local SQLite database and exposes a search interface to the AI. The LLM can query the wiki through the MCP server without needing direct file system access. Useful for:

- Read-only wiki access from assistants that shouldn't modify files
- Faster search across large wikis without reading every file
- Sharing wiki access with teammates via a shared server

### library-mcp

Explores markdown knowledge bases through Claude Desktop. Designed specifically for the wiki exploration use case: the LLM navigates the index, follows links, and synthesises answers — all through the MCP protocol.

> [!NOTE]
> MCP servers are optional but valuable once you have a mature wiki. They let you query your compiled knowledge from chat interfaces without opening your development environment. See [Build Your Own MCP Server](https://antigravity.codes) for setup guidance.

---

## qmd — Local Markdown Search

For large wikis (hundreds of pages), qmd provides a local search engine with three ranking strategies working in combination:

- **BM25** — Traditional keyword-based relevance ranking
- **Vector similarity** — Semantic search using local embeddings
- **LLM re-ranking** — Final pass where the LLM reorders results by relevance to the actual query

qmd is optional at small scale — the `index.md` file serves as the navigation layer up to ~200 pages. At larger scale, qmd significantly improves the LLM's ability to find relevant pages without reading the entire index.

---

## Marp — Presentations from Wiki Content

Marp converts markdown files into slide decks. When a query produces findings worth presenting, the LLM generates a Marp-formatted markdown file in `output/`. The result renders immediately in Obsidian (with the Marp plugin) or exports to HTML/PDF.

This matters because it keeps the entire workflow in markdown. There is no context switch to a presentation tool — the LLM writes a slide deck the same way it writes any other output file.

```markdown
---
marp: true
theme: default
---

# Key Findings: Q1 Competitive Analysis

---

## Feature Gaps

- Competitor A shipped X in March
- Competitor B has had Y since January
- Our roadmap addresses neither until Q3
```

---

## Dataview — Dynamic Dashboards

The Dataview Obsidian plugin queries YAML frontmatter across your vault using a SQL-like syntax. For wiki management, it is invaluable for surfacing pages by state:

```sql
TABLE date_updated, status
FROM "wiki"
WHERE status = "needs-review"
SORT date_updated ASC
```

Use Dataview to build a maintenance dashboard that shows:

- Pages not updated in 30+ days
- Pages tagged `needs-verification`
- Orphaned pages with no inbound links
- Source summaries missing a `date_ingested` field

The LLM can also write Dataview queries into `output/` as part of a lint report.

---

## Git — Version Control for Knowledge

Store the wiki in Git. The benefits compound over time:

| Benefit | Why It Matters |
|---|---|
| **History** | See how understanding evolved; when did you first document X? |
| **Diffs** | Review exactly what changed after each ingest run |
| **Rollback** | Revert a bad ingest that corrupted wiki pages |
| **Collaboration** | Multiple contributors to `raw/`; merge on a schedule |
| **Audit trail** | For compliance wikis, prove when knowledge was captured |

```bash
# Recommended .gitignore for an LLM Wiki
output/           # Ephemeral query results — regenerate on demand
raw/**/*.pdf      # Large binaries — store references, not files
.obsidian/        # Personal Obsidian settings
```

Commit after each ingest run with a message describing what was added. Over time, the git log becomes a chronicle of your knowledge domain's evolution.

---

## Obsidian Plugins Worth Adding

| Plugin | Purpose |
|---|---|
| **Dataview** | Dynamic tables and lists from frontmatter queries |
| **Obsidian Skills** | Teaches agents to work with wikilinks, callouts, Bases, and Canvas |
| **Notemd** | Auto-generates wiki-links and concept notes from plain text |
| **AI Knowledge Filler** | Creates structured, LLM-ready content with YAML frontmatter |
| **Marp** | Renders slide decks from markdown files in the vault |
| **Graph Analysis** | Enhanced graph view with community detection and link strength |

---

## Putting the Stack Together

A minimal working setup:

1. **Obsidian** — installed, with a dedicated vault for the wiki
2. **Obsidian Web Clipper** — browser extension for web source ingestion
3. **An agentic IDE** (Claude Code or Cursor) — for LLM compilation operations
4. **Git** — version control on the wiki directory

Add these when the wiki matures:

5. **qmd** — when wiki exceeds ~200 pages
6. **An MCP server** — when you want to query from chat interfaces
7. **Marp plugin** — when you need presentation output
8. **Dataview plugin** — when you want live maintenance dashboards

---

## Further Reading

| Resource | Link |
|---|---|
| Core concepts and architecture | [[karpathy-core-concepts]] |
| Workflow and operations | [[karpathy-workflow]] |
| Real-world use cases | [[karpathy-use-cases]] |
| Index | [[karpathy-index]] |
| Original source breakdown | [antigravity.codes/blog/karpathy-llm-knowledge-bases](https://antigravity.codes/blog/karpathy-llm-knowledge-bases) |
| Karpathy's idea file | [antigravity.codes/blog/karpathy-llm-wiki-idea-file](https://antigravity.codes/blog/karpathy-llm-wiki-idea-file) |
| Build Your Own MCP Server | antigravity.codes |
| Agent Orchestration | antigravity.codes |
| Mastering Agent Skills | antigravity.codes |

> [!abstract]
> **TL;DR** — The core stack is Obsidian (IDE) + Web Clipper (ingestion) + an agentic IDE (LLM operations) + Git (version control). Add qmd for search at scale, MCP servers to expose the wiki to chat interfaces, Marp for presentation output, and Dataview for maintenance dashboards. Keep AI-compiled wikis in a separate vault from personal notes.
