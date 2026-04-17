---
type: article
title: "Karpathy's LLM Wiki: Index"
author: "Philip A Senger"
category: "Artificial Intelligence"
tags:
  - karpathy
  - llm-wiki
  - knowledge-management
  - obsidian
  - agentic-workflows
  - rag
  - personal-knowledge-base
description: "Index and starting point for Karpathy's LLM Wiki pattern — building persistent, AI-maintained knowledge bases in Obsidian."
summary: >
  Andrej Karpathy introduced a paradigm shift in April 2026: using LLMs to compile and
  maintain structured markdown wikis rather than querying raw documents on demand.
  This index links the four companion guides covering concepts, workflow, use cases, and tools.
status: draft
date_created: 2026-04-09
date_updated: 2026-04-09
sources:
  - "[Karpathy's LLM Knowledge Bases — antigravity.codes](https://antigravity.codes/blog/karpathy-llm-knowledge-bases)"
  - "[Karpathy's LLM Wiki Idea File — antigravity.codes](https://antigravity.codes/blog/karpathy-llm-wiki-idea-file)"
---

# Karpathy's LLM Wiki: Index

In April 2026, Andrej Karpathy shared a quiet but significant observation: a large fraction of his recent AI token usage had shifted from generating code to compiling and maintaining *knowledge*. The result was a pattern he called the LLM Wiki — a persistent, AI-maintained markdown knowledge base that compounds understanding over time rather than re-deriving it on every query.

This is not another RAG setup. It is closer to hiring a research librarian who reads everything you throw at them, files it properly, cross-references it, and keeps the whole thing consistent — indefinitely.

These four guides cover the pattern from every angle you need to get started and go deep.

---

## The Four Guides

| Guide | What It Covers |
|---|---|
| [[karpathy-core-concepts]] | What the LLM Wiki is, why it beats RAG, the three-layer architecture, and the Memex analogy |
| [[karpathy-workflow]] | The six-step operational workflow: ingest, compile, scale, query, output, health checks |
| [[karpathy-use-cases]] | Seven real-world applications, advanced patterns, and community validation |
| [[karpathy-tools-ecosystem]] | The full tool stack: Obsidian, MCP servers, qmd, Marp, Dataview, and Git |
| [[karpathy-schema-example]] | The full gist text + a ready-to-use `CLAUDE.md` schema — copy-paste to bootstrap a wiki |

---

## Where to Start

If you are new to this pattern, read [[karpathy-core-concepts]] first. When you are ready to build, [[karpathy-schema-example]] has Karpathy's full gist text and a working `CLAUDE.md` you can paste directly to your agent. It answers the question *why would I do this instead of just using RAG?* and gives you the mental model everything else builds on.

If you are ready to build right now, jump to [[karpathy-workflow]]. It walks through the directory structure, the three core operations (ingest, query, lint), and the key files that make it all work.

---

## The Original Idea File

Karpathy published his pattern as a GitHub Gist — intentionally abstract, designed to be interpreted by an LLM agent rather than copied directly. The gist describes the directory conventions, schema files (`CLAUDE.md` / `AGENTS.md`), and the three operations that drive the whole system.

> **How to use it:** Copy the gist, paste it to your LLM agent, describe your domain, and let the agent scaffold the structure for you. The abstraction is the point — your agent builds a version tuned to your tools, not a generic template.

Reference: [Karpathy's LLM Wiki Gist (via antigravity.codes)](https://antigravity.codes/blog/karpathy-llm-wiki-idea-file)

---

## The Bigger Picture

This pattern sits at the intersection of several trends Karpathy has been tracking:

| Year | Concept | What Changed |
|---|---|---|
| Feb 2025 | Vibe Coding | Generate and ship code without deep review |
| Jan 2026 | Agentic Engineering | Humans orchestrate agents generating code |
| Apr 2026 | **LLM Knowledge Bases** | **LLMs manage knowledge, not just software** |

The throughline is that **markdown is becoming the infrastructure layer for AI interaction** — from agent instruction files to compiled research wikis. The LLM Wiki is the logical next step for anyone already using agentic workflows.

---

## Related Reading

| Resource | Link |
|---|---|
| Part 1: Karpathy's LLM Knowledge Bases | [antigravity.codes/blog/karpathy-llm-knowledge-bases](https://antigravity.codes/blog/karpathy-llm-knowledge-bases) |
| Karpathy's LLM Wiki Idea File | [antigravity.codes/blog/karpathy-llm-wiki-idea-file](https://antigravity.codes/blog/karpathy-llm-wiki-idea-file) |
| Vibe Coding in 2026: Complete Guide | antigravity.codes |
| AGENTS.md Guide | antigravity.codes |
| Mastering Agent Skills | antigravity.codes |
| Build Your Own MCP Server | antigravity.codes |
| Agent Orchestration | antigravity.codes |

> [!abstract]
> **TL;DR** — Karpathy's LLM Wiki pattern replaces on-demand RAG retrieval with persistent, AI-compiled markdown knowledge bases. LLMs ingest raw sources once, build structured wiki pages, and maintain them across sessions. Start with [[karpathy-core-concepts]] to understand why, then [[karpathy-workflow]] to build.
