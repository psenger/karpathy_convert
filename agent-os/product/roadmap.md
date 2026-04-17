# Product Roadmap

## Phase 0 — Prep (½ day)

- [ ] Inventory current vault: count of notes, folder structure, existing frontmatter conventions
- [ ] Commit vault to git and push a tag `pre-karpathy-conversion`
- [ ] Run `karpathy_convert.py --report plan.json` in dry-run mode
- [ ] Review the report — note any misclassifications
- [ ] Decide preservation strategy, LLM backend, agent of choice
- [ ] Document chosen decisions in `_meta/DECISIONS.md`

**Exit criteria:** You can articulate what "done" looks like for Phase 1 in one sentence.

**Key decisions before starting:**
- Preservation strategy: Pragmatic (synthesized notes stay) / Purist (full LLM regeneration) / Hybrid
- LLM backend: Claude API / OpenAI / Ollama local / Mixed
- Agent: Claude Code / Cursor / Aider / Custom
- Capture pipeline: Readwise export / Browser clipper / Manual drag-and-drop / Email / Voice (Whisper)

---

## Phase 1 — Structural Conversion (½ day)

- [ ] Tune heuristics in `karpathy_convert.py` (`RAW_FOLDER_NAMES`, `COMPILED_FOLDER_NAMES`, `RAW_FRONTMATTER_KEYS`)
- [ ] Re-run dry-run, verify classifications look right
- [ ] (Optional) Run `--llm` pass for the unsorted bucket
- [ ] Back up vault externally (filesystem copy, not just git)
- [ ] Run `--apply --backup`
- [ ] Spot-check in Obsidian: graph view, wikilink resolution, no duplicate filenames

**Exit criteria:** Vault has `raw/`, `_indexes/`, `_meta/`, `CLAUDE.md`. Every note has `status: raw | compiled`. Nothing lost.

---

## Phase 2 — Wire Up the Agent (1 day)

- [ ] Install Claude Code (or chosen agent), verify it reads `CLAUDE.md`
- [ ] Install or write a wiki skill pack
- [ ] First test: compile 3–5 raw files, review voice/tone, wikilinks, hallucinations
- [ ] Refine `CLAUDE.md` conventions based on what went wrong
- [ ] Establish approve/reject loop — don't let agent write unsupervised on day 1

**Exit criteria:** Agent can take a raw file and produce a compiled wiki page you'd keep.

---

## Phase 3 — Core Workflow (1 week of iteration)

- [ ] Set up capture pipeline (1–2 sources to start)
- [ ] Establish compile cadence: on-demand / scheduled / post-capture
- [ ] Index generation: `_indexes/master.md`, `_indexes/tags.md`, `_indexes/recent.md`
- [ ] Draft review workflow: agent writes to `wiki/drafts/`, you promote or reject
- [ ] Link integrity check after every compile pass

**Exit criteria:** Drop a source into `raw/`, run one command, get a cross-linked wiki page that references existing pages correctly.

---

## Phase 4 — Search & Retrieval (3–5 days)

- [ ] Local full-text search (SQLite FTS5 with BM25 ranking) over the compiled wiki
- [ ] (Optional) Semantic search via embeddings — only if BM25 isn't sufficient
- [ ] MCP server: `search_vault(query)`, `read_note(path)`, `list_raw_unprocessed()`
- [ ] Vault linter: broken wikilinks, orphan pages, stale raw items (>14 days), naming violations

**Exit criteria:** Ask the agent a research question about your vault; it returns grounded answers with citations.

---

## Phase 5 — Maintenance & Quality (ongoing)

- [ ] Scheduled weekly health checks: contradiction detection, gap detection, duplicate detection
- [ ] Agent-suggested merges for duplicates
- [ ] Auto-fill for gaps (optionally with web search)
- [ ] Stale content flagging (not updated in N months + low inbound links → archive candidate)
- [ ] (Advanced) LoRA fine-tune on compiled vault as training set

**Exit criteria:** Vault quality improves over time without manual intervention.

---

## Phase 6 — Outputs & Multi-Surface (flex)

- [ ] Agent produces files-as-outputs: Marp slides, Matplotlib charts, PDF reports
- [ ] Web search integration in agent loop for gap-filling
- [ ] Shareable subset via Obsidian Publish or static site (Quartz, Jekyll)
- [ ] Multi-vault support (work / personal / research)
- [ ] Agent-agnostic skill layer that works in Claude Code, Cursor, Aider

**Exit criteria:** Vault is generating public-facing output, not just consumed privately.

---

## Minimum Viable Milestone

If you do nothing else, do this in the first sitting:

1. Git-commit your vault
2. Run `karpathy_convert.py <vault> --apply --backup`
3. Open vault in Claude Code
4. Drop one article into `raw/`
5. Tell Claude Code: "compile raw"
6. Decide whether the output is good enough to keep
