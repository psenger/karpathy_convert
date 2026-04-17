---
type: article
title: "Karpathy's LLM Wiki: Use Cases and Advanced Patterns"
author: "Philip A Senger"
category: "Artificial Intelligence"
tags:
  - karpathy
  - llm-wiki
  - knowledge-management
  - use-cases
  - competitive-intelligence
  - personal-knowledge-base
  - research
  - agentic-workflows
description: "Real-world applications of the LLM Wiki pattern — competitive intelligence, literature reviews, personal learning, and advanced multi-wiki patterns."
summary: >
  Seven proven real-world applications for Karpathy's LLM Wiki, from competitive intelligence
  and technical due diligence to personal learning systems. Includes advanced patterns for
  multi-source ingestion, compilation profiles, and cross-wiki linking.
status: draft
date_created: 2026-04-09
date_updated: 2026-04-09
sources:
  - "[Karpathy's LLM Knowledge Bases — antigravity.codes](https://antigravity.codes/blog/karpathy-llm-knowledge-bases)"
  - "[Karpathy's LLM Wiki Idea File — antigravity.codes](https://antigravity.codes/blog/karpathy-llm-wiki-idea-file)"
---

# Karpathy's LLM Wiki: Use Cases and Advanced Patterns

The LLM Wiki pattern (see [[karpathy-core-concepts]] and [[karpathy-workflow]]) is domain-agnostic. The same three-layer architecture — raw sources, compiled wiki, schema — applies whether you are tracking competitors, conducting a literature review, or building a personal learning system. This guide covers the most valuable applications and the advanced patterns that emerge once you have a working wiki.

---

## Seven Real-World Applications

### Competitive Intelligence

Ingest competitor websites, changelog pages, job postings, investor filings, and press releases into `raw/`. The wiki compiles profiles per competitor, feature comparison matrices, pricing tables, and hiring trend analyses. When a competitor ships something new, you add it to `raw/` and run ingest — the relevant pages update automatically.

The result is a living competitive database you can query in natural language: *"What features has Competitor X shipped in the last 90 days that overlap with our Q3 roadmap?"*

### Technical Due Diligence

For evaluating a company or technology, ingest their public repos, documentation, architecture decision records, postmortems, and engineering blog posts. The wiki surfaces architecture patterns, identifies technical debt signals, and maps dependencies — without requiring you to read every document yourself.

This is particularly valuable during acquisition evaluation or when onboarding onto an unfamiliar codebase. The wiki becomes a structured guide to what the team has built and why.

### Literature Reviews

The original Karpathy use case. Compile 50–100 papers on a single research topic into a wiki that shows findings, methodologies, citation networks, and research gaps. At this scale, the wiki can answer questions like *"Which papers contradict each other on X, and what methodology differences explain the discrepancy?"* — synthesis that would take days manually.

> [!TIP]
> For literature reviews, configure your schema to always extract: research question, methodology, key findings, limitations, and citations. Consistent extraction structure makes cross-paper synthesis dramatically more reliable.

### Developer Documentation

Ingest README files, ADRs (architecture decision records), runbooks, postmortems, and RFCs for a product or team. The resulting wiki becomes a queryable knowledge base for architectural decisions: *"Why did we choose Postgres over MySQL in 2023, and what were the considered alternatives?"*

This scales to entire engineering organisations. Team members stop hunting through Slack history and Confluence pages and start querying a compiled, cross-linked knowledge base.

### Product Research

Compile user feedback transcripts, survey results, interview notes, support tickets, and competitive analysis into a single product intelligence wiki. The LLM surfaces recurring pain points, maps them to product areas, and identifies gaps between what users want and what competitors offer.

Product managers can query: *"What are the top three themes in enterprise customer feedback this quarter?"* — against a compiled, structured wiki rather than raw CRM exports.

### Legal and Compliance

Map regulatory documents to internal controls, surface compliance gaps, and track update notifications. A legal team can maintain a wiki of applicable regulations for their industry and run queries like *"Which of our current processes are affected by the new GDPR Article 22 guidelines?"*

The lint operation is particularly valuable here — scheduled monthly passes can flag pages that reference regulations that have been updated since they were written.

### Personal Learning

Transform articles and tutorials you consume into a structured curriculum wiki that reflects your actual learning progression. Rather than a flat folder of saved links, you get a knowledge base that knows which concepts you have covered, what their prerequisites are, and where your gaps are.

Query it for review sessions: *"What are the key concepts I've covered in distributed systems, and which ones have prerequisites I haven't addressed yet?"*

---

## Advanced Patterns

### Multi-Source Ingestion

Raw sources do not have to be manually saved. You can build pipelines that automatically populate `raw/`:

| Source Type | Automation |
|---|---|
| RSS feeds | Scheduled fetch → markdown conversion → `raw/` drop |
| YouTube channels | yt-dlp transcript export on new uploads |
| GitHub repositories | Webhook → clone/update on new releases |
| Podcast feeds | Whisper transcription on new episodes |
| Email newsletters | Forward to a markdown-conversion pipeline |

Automated ingestion means the wiki stays current without manual effort. Pair with daily ingest runs and you have a knowledge base that updates itself.

### Compilation Profiles

Different domains need different compilation strategies. Rather than one schema for everything, maintain profiles:

| Profile | What to Extract |
|---|---|
| Research | Methodology, findings, limitations, citations, open questions |
| Competitive Analysis | Pricing, features, positioning, hiring signals, recent changes |
| Personal Learning | Prerequisites, difficulty, key concepts, exercises, gaps |
| Decision Log | Decision, rationale, alternatives considered, participants, date |

A profile is just a section in your `CLAUDE.md` schema file. Switch profiles by telling the LLM which compilation strategy to use for the next ingest batch.

### Cross-Wiki Linking

Once you have multiple wikis on related domains, you can surface connections between them. A competitive intelligence wiki and a product roadmap wiki can be linked — the LLM identifies which competitor features map to which roadmap items, without either wiki needing to merge.

This mirrors the Graph RAG architecture: knowledge nodes that connect across graphs to find non-obvious relationships. Tools like Neural Composer can visualise these connections graphically.

### Version Control

Store the entire wiki directory in Git. This gives you:

- **History**: Track how understanding of a topic evolved over time
- **Diffs**: See exactly what changed between ingest runs
- **Rollback**: Revert a bad ingest that corrupted wiki pages
- **Collaboration**: Multiple people can contribute to `raw/` on separate branches and merge

```bash
git init my-research
echo "output/" >> .gitignore    # Output is ephemeral; don't version it
git add raw/ wiki/ _meta/
git commit -m "Initial wiki structure"
```

---

## Community Validation

The LLM Wiki pattern was validated quickly after Karpathy's April 2026 tweets:

**Steph Ango (Obsidian CEO)** recommended vault separation — keeping a dedicated "messy vault" for AI-generated content to prevent contamination of personal notes. This became the de facto standard recommendation for Obsidian users adopting the pattern.

**Elvis Saravia (DAIR.AI)** confirmed the pattern translates directly to AI research curation, noting that proper data structure is foundational to the quality of outputs.

**PKM community** recognised this as the next evolution beyond manual note-taking: automating the labour-intensive linking work while preserving human oversight of what gets ingested.

The broader developer community noted the connection to **Graph RAG** — the LLM Wiki is effectively a hand-curated graph where knowledge forms interconnected nodes, and the LLM traverses that graph at query time rather than searching an embedding space.

---

## What This Changes for Developers

The most significant implication is a shift in what "knowing your domain" means competitively. Developers with well-maintained, queryable knowledge systems will consistently provide their AI agents with better context — and better context produces better outputs.

The developer role is evolving from:
- Writing code → orchestrating agents writing code (2026)
- Querying documents → maintaining knowledge bases that agents query (now)

The new skill is curation: deciding what to ingest, writing schemas that produce coherent wikis, and asking questions good enough to extract value from the compiled knowledge.

---

## Further Reading

| Resource | Link |
|---|---|
| Core concepts and architecture | [[karpathy-core-concepts]] |
| Workflow and operations | [[karpathy-workflow]] |
| Tools and ecosystem | [[karpathy-tools-ecosystem]] |
| Index | [[karpathy-index]] |
| Original source breakdown | [antigravity.codes/blog/karpathy-llm-knowledge-bases](https://antigravity.codes/blog/karpathy-llm-knowledge-bases) |
| Karpathy's idea file | [antigravity.codes/blog/karpathy-llm-wiki-idea-file](https://antigravity.codes/blog/karpathy-llm-wiki-idea-file) |

> [!abstract]
> **TL;DR** — The LLM Wiki works across any domain requiring ongoing synthesis of many sources: competitive intel, literature reviews, developer docs, product research, compliance, and personal learning. Advanced patterns include automated ingestion pipelines, compilation profiles per domain, cross-wiki linking, and Git version control. Community adoption validated vault separation as the standard safeguard against knowledge contamination.
