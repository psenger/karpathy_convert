---
type: article
title: "Karpathy's LLM Wiki: Building and Running the Workflow"
author: "Philip A Senger"
category: "Artificial Intelligence"
tags:
  - karpathy
  - llm-wiki
  - knowledge-management
  - obsidian
  - workflow
  - agentic-workflows
  - automation
  - obsidian-web-clipper
description: "A practical guide to setting up and operating Karpathy's LLM Wiki — directory structure, the three core operations, and the six-step workflow."
summary: >
  This guide walks through the complete operational workflow for an LLM Wiki: directory setup,
  schema configuration, and the three core operations — ingest, query, and lint. It also covers
  the six phases from raw source collection through automated health checks.
status: draft
date_created: 2026-04-09
date_updated: 2026-04-09
sources:
  - "[Karpathy's LLM Knowledge Bases — antigravity.codes](https://antigravity.codes/blog/karpathy-llm-knowledge-bases)"
  - "[Karpathy's LLM Wiki Idea File — antigravity.codes](https://antigravity.codes/blog/karpathy-llm-wiki-idea-file)"
---

# Karpathy's LLM Wiki: Building and Running the Workflow

Once you understand *why* the LLM Wiki works (see [[karpathy-core-concepts]]), the practical question is: how do you actually set one up and run it? This guide covers everything from first directory to ongoing operations.

---

## The Directory Structure

Every LLM Wiki follows a four-directory layout. Each directory has a single owner and a single purpose.

```text
my-research/
  raw/          # You write here. LLM reads only.
  wiki/         # LLM writes here. You read only.
  output/       # Query results, slide decks, charts.
  _meta/        # Config and state (CLAUDE.md, log.md, index.md)
```

The boundary between `raw/` and `wiki/` is the most important line in the whole system. You put things in; the LLM compiles them out. If you find yourself editing `wiki/` files manually, stop — edit the raw source and re-ingest instead.

The `_meta/` directory holds three key files:

- **`CLAUDE.md` / `AGENTS.md`** — Your schema: page conventions, linking rules, operation guidelines. The LLM reads this at the start of every session.
- **`index.md`** — A living catalogue of every wiki page, categorised and described. Updated by the LLM on every ingest.
- **`log.md`** — An append-only record of every operation. Never truncated; always growing.

---

## Step 1 — Set Up the Structure

Create the directory layout and write your schema file before you add a single source. The schema is what keeps the wiki coherent across sessions.

```bash
mkdir -p my-research/{raw,wiki,output,_meta}
touch my-research/_meta/CLAUDE.md
touch my-research/_meta/index.md
touch my-research/_meta/log.md
```

Your `CLAUDE.md` should specify at minimum:

- What the wiki is about (the domain)
- Page types in use (concept pages, entity pages, source summaries, etc.)
- Linking conventions (when to create a new page vs. add to an existing one)
- How to handle conflicting sources
- The format for `log.md` entries

> [!TIP]
> Write the schema as if briefing a new research assistant on their first day. The more specific you are about conventions, the more consistent the wiki will be across sessions. Vague schemas produce vague wikis.

---

## Step 2 — Ingest Raw Sources

Drop source documents into `raw/`. Any format the LLM can read works: markdown files (from Obsidian Web Clipper), PDFs (processed via Claude Vision or pdf2md), plain text, images.

For web articles, the recommended flow is:

1. Use **Obsidian Web Clipper** to convert the web page to markdown
2. Save the `.md` file into `raw/`
3. Run an ingest operation (see below)

For other source types:

| Source Type | Method |
|---|---|
| PDFs | Claude Vision or `pdf2md` |
| YouTube videos | Export transcript via yt-dlp or third-party tools |
| GitHub repos | Clone and copy relevant files |
| Podcast episodes | Transcribe via Whisper |
| RSS feeds | Automate with a scheduled fetch → markdown pipeline |

---

## Step 3 — Compile the Wiki (Ingest Operation)

The **ingest operation** is the core loop. When you run it, the LLM:

1. Reads the schema from `_meta/CLAUDE.md`
2. Reads `_meta/log.md` to understand current state
3. Identifies new files in `raw/` that have not yet been processed
4. For each new source:
   - Creates a source summary page in `wiki/`
   - Identifies concepts mentioned and updates or creates concept pages
   - Adds backlinks between related pages
   - Updates `_meta/index.md` with any new pages
5. Appends an entry to `_meta/log.md` recording what was processed

A single source typically touches 10–15 wiki pages. This is the compilation cost you pay once, so you don't pay it at query time.

> [!NOTE]
> You do not need to process all sources at once. The LLM uses `log.md` to pick up where it left off. Add 5 sources today, 10 tomorrow — the wiki grows incrementally.

---

## Step 4 — Reach Critical Mass

The wiki becomes genuinely powerful at around 100 sources. Below that threshold, you are still in setup mode — the structure is there but the cross-connections are sparse.

Before critical mass, the wiki is most useful for:
- Quick reference on specific sources you have ingested
- Building familiarity with the domain vocabulary

After critical mass, the wiki can:
- Answer multi-step synthesis questions (e.g., "What do sources A, C, and G say about X, and where do they disagree?")
- Surface non-obvious connections between concepts
- Generate comparative analyses without re-reading raw sources

This is why Karpathy's threshold matters. The effort to get to 100 sources is the investment; everything after is the return.

---

## Step 5 — Query the Wiki

The **query operation** is how you extract value. Rather than dumping documents into a prompt, you point the LLM at the compiled wiki:

1. Ask your question
2. The LLM reads `_meta/index.md` to identify relevant pages
3. It follows wikilinks across the concept graph, reading related pages
4. It synthesises an answer with citations pointing back to specific wiki pages (and through them, to `raw/` sources)
5. If the answer reveals something worth preserving, it creates a new page in `wiki/` capturing the finding

Valuable queries often generate new wiki content. The wiki grows not just from ingestion but from the act of questioning it.

**Output formats** the LLM can render directly:

| Format | Tool | Use Case |
|---|---|---|
| Markdown document | Native | Reference answers, summaries |
| Marp slide deck | Marp | Presentations and briefings |
| Matplotlib chart | Python | Data visualisations |
| Dataview table | Dataview | Dynamic dashboards in Obsidian |

All output lands in `output/` and is viewable directly in Obsidian.

---

## Step 6 — Health Checks (Lint Operation)

The **lint operation** is a periodic audit pass. The LLM reads the entire wiki looking for:

- Contradictions between pages (source A says X, source B says not-X)
- Orphaned pages (created but never linked from anywhere)
- Missing concepts (referenced in multiple pages but lacking their own page)
- Interesting connections that were not made at ingest time
- Facts that may have become stale and need verification

Run lint on a schedule that matches how fast your domain changes:

| Cadence | Operation |
|---|---|
| Daily | Process new `raw/` files, trigger incremental ingest |
| Weekly | Consistency checks across the wiki |
| Monthly | Verify time-sensitive facts against live sources |
| On-demand | Deep analysis before a major decision |

> [!WARNING]
> Skipping lint passes lets errors compound silently. A single bad ingest can seed false connections across dozens of pages. Weekly lint is the minimum cadence for an active wiki; monthly is the floor for dormant ones.

---

## Putting It Together: Your First Wiki in Five Actions

1. **Create the structure** — directories and schema file
2. **Add 10–20 sources** to `raw/` using Obsidian Web Clipper
3. **Run the first ingest** — let the LLM build the initial wiki
4. **Ask one complex question** — something that requires connecting 3+ sources
5. **Review the output** — check that citations trace back to raw sources

If step 4 produces a coherent, cited answer, your wiki is working. If it halluccinates or cites nothing, review your schema and check that `log.md` is being updated correctly.

---

## Further Reading

| Resource | Link |
|---|---|
| Core concepts and architecture | [[karpathy-core-concepts]] |
| Real-world use cases | [[karpathy-use-cases]] |
| Tools and ecosystem | [[karpathy-tools-ecosystem]] |
| Index | [[karpathy-index]] |
| Original source breakdown | [antigravity.codes/blog/karpathy-llm-knowledge-bases](https://antigravity.codes/blog/karpathy-llm-knowledge-bases) |
| Karpathy's idea file | [antigravity.codes/blog/karpathy-llm-wiki-idea-file](https://antigravity.codes/blog/karpathy-llm-wiki-idea-file) |

> [!abstract]
> **TL;DR** — Set up four directories (`raw/`, `wiki/`, `output/`, `_meta/`), write a schema file first, then run three operations on a loop: **ingest** (compile new sources into the wiki), **query** (ask questions against the compiled structure), and **lint** (audit for consistency and gaps). The wiki gets useful around 100 sources; lint weekly to prevent error propagation.
