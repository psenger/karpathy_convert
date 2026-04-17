---
type: article
title: "Karpathy's LLM Wiki: Schema and Gist Reference"
author: "Philip A Senger"
category: "Artificial Intelligence"
tags:
  - karpathy
  - llm-wiki
  - knowledge-management
  - claude-md
  - agents-md
  - schema
  - obsidian
  - reference
description: "The complete text of Karpathy's LLM Wiki idea file gist and a working CLAUDE.md schema example for bootstrapping your own wiki."
summary: >
  Contains the full verbatim text of Karpathy's GitHub gist (the original LLM Wiki idea file),
  plus a practical CLAUDE.md schema example showing page conventions, ingest workflow,
  query workflow, and lint workflow. Use these to bootstrap your own wiki with an LLM agent.
status: draft
date_created: 2026-04-09
date_updated: 2026-04-09
sources:
  - "[Karpathy's LLM Wiki Gist](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)"
  - "[Karpathy's LLM Wiki Idea File — antigravity.codes](https://antigravity.codes/blog/karpathy-llm-wiki-idea-file)"
---

# Karpathy's LLM Wiki: Schema and Gist Reference

This document contains two things: the complete verbatim text of Karpathy's original idea file gist, and a practical `CLAUDE.md` schema example derived from it. Both are intended to be copy-pasted into your LLM agent to bootstrap a new wiki.

For the conceptual background on why these files exist and how they fit into the architecture, see [[karpathy-core-concepts]] and [[karpathy-workflow]].

---

## How to Use These Files

**To start a new wiki from scratch:**

1. Copy the gist text (Section 1 below) and paste it to your LLM agent
2. Tell it your domain: *"I want to build a wiki about [topic]. Set this up for me."*
3. The agent will scaffold the directory structure and create a customised `CLAUDE.md`
4. Review and adjust the generated schema before your first ingest

**To use the schema example directly:**

1. Copy the schema from Section 2 below
2. Save it as `_meta/CLAUDE.md` in your wiki directory
3. Edit the `## Domain` section to describe your specific topic
4. Run your first ingest

> [!IMPORTANT]
> The gist is intentionally abstract — it describes the *pattern*, not a specific implementation. Your LLM agent will interpret it and build a version suited to your tools and domain. Do not try to follow it as a step-by-step guide; give it to the LLM and let the LLM do the instantiation.

---

## Section 1 — Karpathy's Original Gist (Full Text)

Source: [gist.github.com/karpathy/442a6bf555914893e9891c11519de94f](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)

```markdown
# LLM Wiki

A pattern for building personal knowledge bases using LLMs.

This is an idea file, designed to be copy pasted to your own LLM Agent (e.g. OpenAI
Codex, Claude Code, OpenCode / Pi, or etc.). Its goal is to communicate the high level
idea, but your agent will build out the specifics in collaboration with you.

## The Core Idea

Most people's experience with LLMs and documents looks like RAG: you upload a collection
of files, the LLM retrieves relevant chunks at query time, and generates an answer. This
works, but the LLM is rediscovering knowledge from scratch on every question. There's no
accumulation. Ask a subtle question that requires synthesizing five documents, and the
LLM has to find and piece together the relevant fragments every time. Nothing is built
up. NotebookLM, ChatGPT file uploads, and most RAG systems work this way.

The idea here is different. Instead of just retrieving from raw documents at query time,
the LLM incrementally builds and maintains a persistent wiki — a structured, interlinked
collection of markdown files that sits between you and the raw sources. When you add a
new source, the LLM doesn't just index it for later retrieval. It reads it, extracts the
key information, and integrates it into the existing wiki — updating entity pages,
revising topic summaries, noting where new data contradicts old claims, strengthening or
challenging the evolving synthesis. The knowledge is compiled once and then kept current,
not re-derived on every query.

This is the key difference: the wiki is a persistent, compounding artifact. The
cross-references are already there. The contradictions have already been flagged. The
synthesis already reflects everything you've read. The wiki keeps getting richer with
every source you add and every question you ask.

You never (or rarely) write the wiki yourself — the LLM writes and maintains all of it.
You're in charge of sourcing, exploration, and asking the right questions. The LLM does
all the grunt work — the summarizing, cross-referencing, filing, and bookkeeping that
makes a knowledge base actually useful over time. In practice, I have the LLM agent open
on one side and Obsidian open on the other. The LLM makes edits based on our
conversation, and I browse the results in real time — following links, checking the
graph view, reading the updated pages. Obsidian is the IDE; the LLM is the programmer;
the wiki is the codebase.

## Applicable Contexts

This can apply to a lot of different contexts. A few examples:

- **Personal**: tracking your own goals, health, psychology, self-improvement — filing
  journal entries, articles, podcast notes, and building up a structured picture of
  yourself over time.
- **Research**: going deep on a topic over weeks or months — reading papers, articles,
  reports, and incrementally building a comprehensive wiki with an evolving thesis.
- **Reading a book**: filing each chapter as you go, building out pages for characters,
  themes, plot threads, and how they connect. By the end you have a rich companion wiki.
- **Business/team**: an internal wiki maintained by LLMs, fed by Slack threads, meeting
  transcripts, project documents, customer calls.
- **Competitive analysis, due diligence, trip planning, course notes, hobby deep-dives**
  — anything where you're accumulating knowledge over time and want it organized.

## Architecture

There are three layers:

**Raw sources** — your curated collection of source documents. Articles, papers, images,
data files. These are immutable — the LLM reads from them but never modifies them.
This is your source of truth.

**The wiki** — a directory of LLM-generated markdown files. Summaries, entity pages,
concept pages, comparisons, an overview, a synthesis. The LLM owns this layer entirely.
It creates pages, updates them when new sources arrive, maintains cross-references, and
keeps everything consistent. You read it; the LLM writes it.

**The schema** — a document (e.g. CLAUDE.md for Claude Code or AGENTS.md for Codex)
that tells the LLM how the wiki is structured, what the conventions are, and what
workflows to follow when ingesting sources, answering questions, or maintaining the wiki.
This is the key configuration file — it's what makes the LLM a disciplined wiki
maintainer rather than a generic chatbot. You and the LLM co-evolve this over time as
you figure out what works for your domain.

## Operations

**Ingest.** You drop a new source into the raw collection and tell the LLM to process
it. An example flow: the LLM reads the source, discusses key takeaways with you, writes
a summary page in the wiki, updates the index, updates relevant entity and concept pages
across the wiki, and appends an entry to the log. A single source might touch 10-15
wiki pages.

**Query.** You ask questions against the wiki. The LLM searches for relevant pages,
reads them, and synthesizes an answer with citations. Answers can take different forms —
a markdown page, a comparison table, a slide deck (Marp), a chart (matplotlib), a
canvas. Good answers can be filed back into the wiki as new pages.

**Lint.** Periodically, ask the LLM to health-check the wiki. Look for: contradictions
between pages, stale claims that newer sources have superseded, orphan pages with no
inbound links, important concepts mentioned but lacking their own page, missing
cross-references, data gaps that could be filled with a web search.

## Indexing and Logging

Two special files help the LLM (and you) navigate the wiki as it grows:

**index.md** is content-oriented. It's a catalog of everything in the wiki — each page
listed with a link, a one-line summary, and optionally metadata like date or source
count. Organized by category. The LLM updates it on every ingest. When answering a
query, the LLM reads the index first to find relevant pages, then drills into them.

**log.md** is chronological. It's an append-only record of what happened and when —
ingests, queries, lint passes. A useful tip: if each entry starts with a consistent
prefix (e.g. `## [2026-04-02] ingest | Article Title`), the log becomes parseable with
simple unix tools. `grep "^## \[" log.md | tail -5` gives you the last 5 entries.

## Optional: CLI Tools

At some point you may want to build small tools that help the LLM operate on the wiki
more efficiently. A search engine over the wiki pages is the most obvious one — at small
scale the index file is enough, but as the wiki grows you want proper search. qmd
(github.com/tobi/qmd) is a good option: a local search engine for markdown files with
hybrid BM25/vector search and LLM re-ranking, all on-device.

## Tips and Tricks

- **Obsidian Web Clipper** is a browser extension that converts web articles to
  markdown. Very useful for quickly getting sources into your raw collection.
- **Download images locally.** In Obsidian Settings → Files and links, set "Attachment
  folder path" to a fixed directory (e.g. `raw/assets/`). This lets the LLM view and
  reference images directly instead of relying on URLs that may break.
- **Obsidian's graph view** is the best way to see the shape of your wiki — what's
  connected to what, which pages are hubs, which are orphans.
- **Marp** is a markdown-based slide deck format. Obsidian has a plugin for it.
- **Dataview** is an Obsidian plugin that runs queries over page frontmatter.
- The wiki is just a git repo of markdown files. You get version history, branching,
  and collaboration for free.

## Why This Works

The tedious part of maintaining a knowledge base is not the reading or the thinking —
it's the bookkeeping. Updating cross-references, keeping summaries current, noting when
new data contradicts old claims, maintaining consistency across dozens of pages. Humans
abandon wikis because the maintenance burden grows faster than the value. LLMs don't
get bored, don't forget to update a cross-reference, and can touch 15 files in one pass.

The human's job is to curate sources, direct the analysis, ask good questions, and think
about what it all means. The LLM's job is everything else.

The idea is related in spirit to Vannevar Bush's Memex (1945) — a personal, curated
knowledge store with associative trails between documents. The part he couldn't solve
was who does the maintenance. The LLM handles that.

## Note

This document is intentionally abstract. It describes the idea, not a specific
implementation. The right way to use this is to share it with your LLM agent and work
together to instantiate a version that fits your needs.
```

---

## Section 2 — Working CLAUDE.md Schema Example

This is a practical schema derived from the gist, ready to drop into `_meta/CLAUDE.md`. Edit the `## Domain` section before first use.

```markdown
# LLM Wiki Schema

## Domain

[REPLACE THIS: Describe in 2-3 sentences what this wiki covers, who it is for, and
what kind of questions it should be able to answer.]

## Project Structure

- `raw/` — immutable source documents. NEVER modify files here.
- `raw/assets/` — locally downloaded images referenced by raw articles.
- `wiki/` — LLM-generated wiki. You own this layer entirely.
- `wiki/concepts/` — one page per key concept in this domain.
- `wiki/entities/` — one page per named entity (person, org, product, etc.).
- `wiki/sources/` — one summary page per ingested raw source.
- `wiki/comparisons/` — comparative analyses across multiple sources or entities.
- `output/` — query results, slide decks, charts. Ephemeral; do not version.
- `_meta/CLAUDE.md` — this file. Read at the start of every session.
- `_meta/index.md` — master catalog of all wiki pages. Update on every ingest.
- `_meta/log.md` — append-only activity log. Never truncate.

## Page Conventions

Every wiki page MUST have YAML frontmatter:

---
title: Page Title
type: concept | entity | source-summary | comparison | synthesis
sources: [list of raw/ files referenced]
related: [list of wiki pages linked]
created: YYYY-MM-DD
updated: YYYY-MM-DD
confidence: high | medium | low
---

Confidence levels:
- `high` — supported by 3+ concordant sources
- `medium` — supported by 1-2 sources, or sources partially agree
- `low` — single source, extrapolated, or sources conflict

## Ingest Workflow

When asked to "ingest [filename]":
1. Read the source file in raw/
2. Summarise key takeaways for discussion
3. Create a summary page in wiki/sources/ with full frontmatter
4. Identify concepts and entities — create new pages or update existing ones
5. Update _meta/index.md with any new pages
6. Append an entry to _meta/log.md:
   `## [YYYY-MM-DD] ingest | [Source Title]`
   Brief note on what was added or updated.

A single ingest may touch 10-15 wiki pages. That is expected and correct.

## Query Workflow

When asked a question:
1. Read _meta/index.md to identify relevant pages
2. Read those pages and follow links as needed
3. Synthesize an answer with [[wiki-link]] citations
4. If the answer is valuable, offer to file it as a new wiki page in wiki/
5. Append an entry to _meta/log.md:
   `## [YYYY-MM-DD] query | [Question Summary]`

## Lint Workflow

When asked to "lint":
1. Check for contradictions between pages — flag them explicitly
2. Find orphan pages with no inbound links
3. List concepts mentioned in multiple pages but lacking their own page
4. Identify claims that may be stale (check updated date vs. newer sources)
5. Suggest 3-5 questions worth investigating next
6. Append an entry to _meta/log.md:
   `## [YYYY-MM-DD] lint | [Brief summary of findings]`

## Conflict Resolution

When sources contradict each other:
- Note the contradiction explicitly in both affected pages
- Set confidence to `low` or `medium` on the affected claim
- Do NOT silently prefer one source over another
- Flag it in the lint output
```

---

## Notable Community Implementations

Since the gist was published, developers have built a range of tools on this pattern:

| Project | Description |
|---|---|
| **SwarmVault** | Parser-backed code analysis across 12+ languages with graph visualisation |
| **WikiMind** | Python/FastAPI + React with SQLite backend |
| **Wikigen** | CLI tool for turning any folder into a structured wiki |
| **AI-Context-OS** | Tauri desktop app with tiered memory (L0–L2) |
| **Grover** | In-process agentic file system treating the wiki as a semantic layer |
| **TreeSearch** | Structure-aware markdown search using SQLite FTS5 instead of embeddings |

These are community projects — search GitHub for current status and links.

---

## Further Reading

| Resource | Link |
|---|---|
| Core concepts and architecture | [[karpathy-core-concepts]] |
| Workflow and operations | [[karpathy-workflow]] |
| Use cases and advanced patterns | [[karpathy-use-cases]] |
| Tools and ecosystem | [[karpathy-tools-ecosystem]] |
| Index | [[karpathy-index]] |
| Original gist | [gist.github.com/karpathy/442a6bf555914893e9891c11519de94f](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) |
| Idea file breakdown | [antigravity.codes/blog/karpathy-llm-wiki-idea-file](https://antigravity.codes/blog/karpathy-llm-wiki-idea-file) |

> [!abstract]
> **TL;DR** — Section 1 is the full verbatim text of Karpathy's gist — paste it to your LLM agent with your domain description to bootstrap a new wiki. Section 2 is a ready-to-use `CLAUDE.md` schema covering page conventions, ingest, query, and lint workflows. Edit the `## Domain` section before first use.
