---
type: article
title: "Karpathy's LLM Wiki: Core Concepts"
author: "Philip A Senger"
category: "Artificial Intelligence"
tags:
  - karpathy
  - llm-wiki
  - knowledge-management
  - rag
  - architecture
  - personal-knowledge-base
  - markdown
  - obsidian
description: "The foundational concepts behind Karpathy's LLM Wiki pattern — what it is, why it outperforms RAG, and how the three-layer architecture works."
summary: >
  Karpathy's LLM Wiki replaces on-demand RAG with persistent, AI-compiled markdown knowledge.
  This guide explains the core shift from retrieval to compilation, the three-layer architecture
  (raw, wiki, schema), and why the Memex analogy finally has a practical implementation.
status: draft
date_created: 2026-04-09
date_updated: 2026-04-09
sources:
  - "[Karpathy's LLM Knowledge Bases — antigravity.codes](https://antigravity.codes/blog/karpathy-llm-knowledge-bases)"
  - "[Karpathy's LLM Wiki Idea File — antigravity.codes](https://antigravity.codes/blog/karpathy-llm-wiki-idea-file)"
---

# Karpathy's LLM Wiki: Core Concepts

The core insight is disarmingly simple: instead of asking an LLM to answer questions from raw documents every single time, you ask it to *read and compile everything once*, build a structured wiki, and then answer questions from that wiki going forward. Knowledge accumulates. It compounds. It does not start from scratch on every query.

This document covers what the LLM Wiki actually is, why it is better than the alternatives, and how the architecture is structured.

---

## The Problem with RAG

Retrieval-Augmented Generation became the default answer for "how do I make an LLM work with my documents." The pattern is familiar: embed documents, store vectors, retrieve relevant chunks at query time, inject them into the prompt. It works, but it has a fundamental ceiling.

Every time you ask a question, the LLM is re-discovering knowledge from scratch. It re-reads, re-synthesises, and re-connects the same dots. Nothing accumulates. The system has no memory of having already figured out that paper A contradicts paper B, or that concept X appears across 12 sources in three different forms. That synthesis work happens once per query and then evaporates.

At small scale this is fine. At 50–100+ sources, it becomes expensive, slow, and increasingly inconsistent — the LLM will synthesise the same connections differently across sessions.

---

## What the LLM Wiki Actually Is

An LLM Wiki is a structured directory of markdown files that an LLM builds, maintains, and queries on your behalf. You feed it raw sources. It compiles them into concept pages, entity pages, summaries, comparisons, and cross-linked syntheses. That compiled wiki becomes the knowledge substrate for all future queries.

The key distinction: **the LLM is the programmer; the wiki is the codebase; Obsidian is the IDE.**

You are not retrieving fragments of raw documents. You are querying a curated, interlinked knowledge base that grows richer with every source you add. A single new source may touch and update 10–15 existing wiki pages. Connections that would take hours to notice manually are surfaced automatically.

Karpathy built a research wiki covering approximately 100 articles and 400,000 words on a single topic through this process. At that scale, the wiki became powerful enough to answer complex multi-step questions requiring synthesis across dozens of sources — questions no single RAG query could answer reliably.

---

## The Three-Layer Architecture

Every LLM Wiki is built on three layers, each with a distinct ownership model.

### Layer 1 — Raw Sources (`raw/`)

This is your input layer. Articles, PDFs, papers, images, datasets, transcripts — anything you want the LLM to know about goes here. **The LLM reads this layer but never modifies it.** Raw sources are immutable. They are the ground truth, and every claim in the wiki should be traceable back to something in `raw/`.

This is also your contamination defence. When a wiki page makes a claim you are not sure about, you follow the backlink to the source summary, then to the raw file. The chain of evidence is always intact.

### Layer 2 — The Wiki (`wiki/`)

This is the compiled knowledge layer. Concept pages, entity pages, source summaries, comparisons, and synthesis documents live here. **The LLM owns this layer entirely** — it creates, updates, and links these files. You read them, query against them, and use them to think. You generally do not edit them directly; if the wiki is wrong, you fix the raw source and re-ingest.

Two files anchor the wiki:

- **`index.md`** — A content-oriented catalogue listing all wiki pages by category with brief descriptions. At moderate scale (~100 sources, hundreds of pages), this replaces the need for embedding-based retrieval. The LLM reads the index to understand what is available, then follows links.
- **`log.md`** — An append-only chronological record of every ingest, query, and lint operation. This is your session continuity mechanism. When you return to a wiki after a break, the log tells the LLM what has been done and what the current state is.

### Layer 3 — The Schema (`CLAUDE.md` / `AGENTS.md`)

This is the configuration layer. A schema file specifies page conventions, linking rules, how the LLM should handle conflicting sources, what counts as a concept worth its own page, and how operations should be conducted. The LLM reads this on every session to understand its role and responsibilities within this specific wiki.

> [!IMPORTANT]
> The schema file is what makes the wiki stable across sessions. Without it, each session risks drifting in structure or conventions. Invest time in writing a good schema early — it is the closest thing to a spec for your knowledge base.

---

## Why This Works at Scale

Standard RAG degrades as your source count grows — more documents means more retrieval noise and more re-synthesis work. The LLM Wiki gets *better* as it grows, because the compiled structure absorbs complexity.

When the wiki reaches critical mass (Karpathy's threshold is roughly 100 articles), the `index.md` alone becomes a navigable map of the knowledge domain. The LLM can follow concept links, read related pages, and synthesise answers with attribution — all without re-reading raw sources. The heavy lifting was done at ingest time.

> [!TIP]
> Think of it like compiling code. RAG is an interpreter that re-reads source every time. The LLM Wiki is a compiler — it does expensive work once and produces fast, queryable output. You pay at ingest, not at query.

---

## The Memex Connection

In 1945, Vannevar Bush described the **Memex** — a personal device for storing and indexing all the books, records, and communications a person accumulates, with the ability to create "associative trails" between documents. Bush saw this as the natural extension of human memory: not sequential, but linked.

His unsolved problem was maintenance. Building and maintaining associative trails through thousands of documents is labour that no human can sustain.

LLMs eliminate that problem entirely. The LLM Wiki is the first practical Memex implementation: you ingest, it handles all the bookkeeping — linking, categorising, summarising, cross-referencing. You retain the human roles that actually matter: deciding what to ingest and knowing what questions to ask.

---

## The Contamination Problem

The central risk in any AI-compiled knowledge base is false connections propagating through the structure. If the LLM incorrectly links two concepts at ingest time, that false connection becomes a fact in the wiki and will influence every future query that touches those pages.

Mitigations:

- **Vault separation**: Keep your AI-compiled wiki in a separate Obsidian vault from your personal notes. Steph Ango (Obsidian CEO) recommends a "messy vault" specifically for AI-generated content.
- **Immutable raw sources**: Every wiki claim should link back to a `raw/` file. If you cannot trace a claim, it is suspect.
- **Health checks (lint)**: Periodic LLM passes through the wiki specifically looking for contradictions, unsupported claims, and orphaned pages.
- **Human oversight on ingestion**: You decide what goes into `raw/`. Garbage in, garbage out — curating your source material is the most powerful quality lever you have.

> [!WARNING]
> Do not let the wiki grow unchecked without periodic lint passes. False connections compound: a bad ingest on day one influences 10 pages, which influence 50 queries, which eventually inform decisions you make with misplaced confidence.

---

## Quick-Start Checklist

Before you build anything, nail down these fundamentals:

- [ ] Pick a single focused domain for your first wiki — avoid trying to compile "everything"
- [ ] Identify 10–20 high-quality sources to start the `raw/` directory
- [ ] Write a `CLAUDE.md` schema file before running any compilation
- [ ] Decide your vault separation strategy (separate vault vs. separate directory)
- [ ] Set a lint schedule — weekly at minimum once the wiki has 20+ pages

---

## Further Reading

| Resource | Link |
|---|---|
| Full workflow guide | [[karpathy-workflow]] |
| Real-world use cases | [[karpathy-use-cases]] |
| Tools and ecosystem | [[karpathy-tools-ecosystem]] |
| Index | [[karpathy-index]] |
| Original source breakdown | [antigravity.codes/blog/karpathy-llm-knowledge-bases](https://antigravity.codes/blog/karpathy-llm-knowledge-bases) |
| Karpathy's idea file | [antigravity.codes/blog/karpathy-llm-wiki-idea-file](https://antigravity.codes/blog/karpathy-llm-wiki-idea-file) |

> [!abstract]
> **TL;DR** — The LLM Wiki compiles raw sources into a persistent, structured markdown knowledge base once, then answers queries from that compiled structure — rather than re-deriving knowledge on every question. It uses three layers (raw sources, compiled wiki, schema config) and scales better than RAG because compiled structure absorbs complexity rather than fighting it. The contamination risk is real; vault separation and lint passes are your defences.
