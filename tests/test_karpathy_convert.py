"""Tests for karpathy_convert.py"""

import json
import sys
import os
import urllib.error
import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock

sys.path.insert(0, str(Path(__file__).parent.parent))

import karpathy_convert as kc


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def make_vault(tmp_path: Path, files: dict[str, str]) -> Path:
    """Create a minimal vault from a dict of {relative_path: content}."""
    for rel, content in files.items():
        p = tmp_path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
    return tmp_path


# ---------------------------------------------------------------------------
# parse_frontmatter
# ---------------------------------------------------------------------------

class TestParseFrontmatter:
    def test_no_frontmatter(self):
        fm, body = kc.parse_frontmatter("# Title\n\nContent")
        assert fm == {}
        assert "# Title" in body

    def test_simple_frontmatter(self):
        content = "---\ntype: concept\nstatus: raw\n---\n# Title"
        fm, body = kc.parse_frontmatter(content)
        assert fm["type"] == "concept"
        assert fm["status"] == "raw"
        assert "# Title" in body

    def test_nested_yaml_skipped(self):
        # top-level "tags:" is parsed (empty value); indented "  - foo" lines are skipped
        content = "---\ntags:\n  - foo\n  - bar\ntype: note\n---\nbody"
        fm, body = kc.parse_frontmatter(content)
        assert "type" in fm
        assert fm.get("tags") == ""  # parsed as empty string, not as list
        assert "body" in body

    def test_strips_quotes(self):
        content = '---\ntitle: "My Note"\nauthor: \'Alice\'\n---\nbody'
        fm, _ = kc.parse_frontmatter(content)
        assert fm["title"] == "My Note"
        assert fm["author"] == "Alice"

    def test_unclosed_frontmatter(self):
        content = "---\ntype: concept\n# no closing"
        fm, body = kc.parse_frontmatter(content)
        assert fm == {}

    def test_windows_line_endings(self):
        content = "---\r\ntype: concept\r\n---\r\nbody"
        fm, body = kc.parse_frontmatter(content)
        assert fm["type"] == "concept"


# ---------------------------------------------------------------------------
# serialize_frontmatter
# ---------------------------------------------------------------------------

class TestSerializeFrontmatter:
    def test_empty_fm_returns_body(self):
        assert kc.serialize_frontmatter({}, "body") == "body"

    def test_round_trip(self):
        fm = {"type": "concept", "status": "raw"}
        body = "# Title\n"
        result = kc.serialize_frontmatter(fm, body)
        assert result.startswith("---\n")
        assert "type: concept" in result
        assert "# Title" in result

    def test_existing_fm_preserved_after_roundtrip(self):
        content = "---\ntype: moc\n---\n# Wiki page\n"
        fm, body = kc.parse_frontmatter(content)
        out = kc.serialize_frontmatter(fm, body)
        fm2, body2 = kc.parse_frontmatter(out)
        assert fm2["type"] == "moc"
        assert "# Wiki page" in body2


# ---------------------------------------------------------------------------
# classify_note
# ---------------------------------------------------------------------------

class TestClassifyNote:
    def test_raw_by_folder(self, tmp_path):
        vault = make_vault(tmp_path, {
            "inbox/note.md": "# Clipped\nshort note https://example.com",
        })
        cls = kc.classify_note(vault / "inbox/note.md", vault)
        assert cls.classification == "raw"

    def test_raw_by_frontmatter_key(self, tmp_path):
        vault = make_vault(tmp_path, {
            "misc/clip.md": "---\nsource: https://example.com\n---\n# Clipped",
        })
        cls = kc.classify_note(vault / "misc/clip.md", vault)
        assert cls.classification == "raw"

    def test_compiled_by_folder(self, tmp_path):
        vault = make_vault(tmp_path, {
            "concepts/ml.md": (
                "---\ntype: concept\n---\n# Machine Learning\n\n"
                "[[neural networks]] [[backpropagation]] [[gradient descent]] "
                "are foundational. " + "word " * 300
            ),
        })
        cls = kc.classify_note(vault / "concepts/ml.md", vault)
        assert cls.classification == "compiled"

    def test_compiled_by_type_field(self, tmp_path):
        vault = make_vault(tmp_path, {
            "notes/page.md": (
                "---\ntype: moc\n---\n# Index\n\n"
                "[[topic-a]] [[topic-b]] [[topic-c]] " + "word " * 200
            ),
        })
        cls = kc.classify_note(vault / "notes/page.md", vault)
        assert cls.classification == "compiled"

    def test_unsorted_no_signal(self, tmp_path):
        vault = make_vault(tmp_path, {
            "misc/random.md": "# Random note\n\nJust some text.",
        })
        cls = kc.classify_note(vault / "misc/random.md", vault)
        assert cls.classification == "unsorted"
        assert cls.confidence == 0.0

    def test_raw_short_with_url(self, tmp_path):
        # "notes" is in COMPILED_FOLDER_NAMES, so use a neutral folder
        vault = make_vault(tmp_path, {
            "misc/link.md": "# Title\n\nhttps://example.com/article\n\nShort.",
        })
        cls = kc.classify_note(vault / "misc/link.md", vault)
        assert cls.classification == "raw"

    def test_read_error_returns_unsorted(self, tmp_path):
        vault = tmp_path
        fake = vault / "ghost.md"
        cls = kc.classify_note(fake, vault)
        assert cls.classification == "unsorted"
        assert any("read error" in r for r in cls.reasons)

    def test_reasons_populated(self, tmp_path):
        vault = make_vault(tmp_path, {
            "inbox/clip.md": "---\nurl: https://x.com\n---\n# Clip",
        })
        cls = kc.classify_note(vault / "inbox/clip.md", vault)
        assert len(cls.reasons) > 0

    def test_confidence_range(self, tmp_path):
        vault = make_vault(tmp_path, {
            "concepts/x.md": (
                "---\ntype: concept\n---\n[[a]] [[b]] [[c]] " + "word " * 350
            ),
        })
        cls = kc.classify_note(vault / "concepts/x.md", vault)
        assert 0.0 <= cls.confidence <= 1.0


# ---------------------------------------------------------------------------
# safe_move
# ---------------------------------------------------------------------------

class TestSafeMove:
    def test_no_collision(self, tmp_path):
        src = tmp_path / "a.md"
        dst = tmp_path / "sub" / "a.md"
        src.write_text("content")
        dst.parent.mkdir()
        result = kc.safe_move(src, dst)
        assert result == dst
        assert dst.read_text() == "content"
        assert not src.exists()

    def test_collision_appends_suffix(self, tmp_path):
        (tmp_path / "a.md").write_text("original")
        src = tmp_path / "b.md"
        src.write_text("new")
        dst = tmp_path / "a.md"
        result = kc.safe_move(src, dst)
        assert result == tmp_path / "a_1.md"
        assert (tmp_path / "a.md").read_text() == "original"
        assert (tmp_path / "a_1.md").read_text() == "new"

    def test_multiple_collisions(self, tmp_path):
        (tmp_path / "a.md").write_text("1")
        (tmp_path / "a_1.md").write_text("2")
        src = tmp_path / "b.md"
        src.write_text("3")
        result = kc.safe_move(src, tmp_path / "a.md")
        assert result == tmp_path / "a_2.md"


# ---------------------------------------------------------------------------
# validate_vault
# ---------------------------------------------------------------------------

class TestValidateVault:
    def test_valid_vault(self, tmp_path):
        (tmp_path / "note.md").write_text("# Note")
        kc.validate_vault(tmp_path)   # should not raise

    def test_missing_path(self, tmp_path):
        with pytest.raises(SystemExit):
            kc.validate_vault(tmp_path / "nonexistent")

    def test_not_a_directory(self, tmp_path):
        f = tmp_path / "file.txt"
        f.write_text("text")
        with pytest.raises(SystemExit):
            kc.validate_vault(f)

    def test_no_md_files(self, tmp_path):
        (tmp_path / "file.txt").write_text("text")
        with pytest.raises(SystemExit):
            kc.validate_vault(tmp_path)


# ---------------------------------------------------------------------------
# write_claude_md
# ---------------------------------------------------------------------------

class TestWriteClaudeMd:
    def test_writes_claude_md(self, tmp_path):
        kc.write_claude_md(tmp_path)
        assert (tmp_path / "CLAUDE.md").exists()
        assert "LLM Wiki Schema" in (tmp_path / "CLAUDE.md").read_text()

    def test_collision_writes_fallback(self, tmp_path):
        (tmp_path / "CLAUDE.md").write_text("# Existing")
        kc.write_claude_md(tmp_path)
        assert (tmp_path / "CLAUDE.md").read_text() == "# Existing"
        assert (tmp_path / "CLAUDE.karpathy.md").exists()
        assert "LLM Wiki Schema" in (tmp_path / "CLAUDE.karpathy.md").read_text()


# ---------------------------------------------------------------------------
# add_status_frontmatter
# ---------------------------------------------------------------------------

class TestAddStatusFrontmatter:
    def test_adds_status_when_missing(self, tmp_path):
        p = tmp_path / "note.md"
        p.write_text("---\ntype: concept\n---\n# Title")
        kc.add_status_frontmatter(p, "compiled")
        fm, _ = kc.parse_frontmatter(p.read_text())
        assert fm["status"] == "compiled"

    def test_does_not_overwrite_existing_status(self, tmp_path):
        p = tmp_path / "note.md"
        p.write_text("---\nstatus: raw\n---\n# Title")
        kc.add_status_frontmatter(p, "compiled")
        fm, _ = kc.parse_frontmatter(p.read_text())
        assert fm["status"] == "raw"

    def test_no_frontmatter_adds_status(self, tmp_path):
        p = tmp_path / "note.md"
        p.write_text("# Title\n\nContent")
        kc.add_status_frontmatter(p, "raw")
        fm, _ = kc.parse_frontmatter(p.read_text())
        assert fm["status"] == "raw"


# ---------------------------------------------------------------------------
# apply_conversion — integration
# ---------------------------------------------------------------------------

class TestApplyConversion:
    def _vault(self, tmp_path):
        return make_vault(tmp_path, {
            "inbox/clip.md": "---\nsource: https://x.com\n---\n# Clipped",
            "concepts/ml.md": (
                "---\ntype: concept\n---\n[[a]] [[b]] [[c]] " + "word " * 350
            ),
            "misc/random.md": "# Random",
        })

    def test_output_flag_leaves_original_untouched(self, tmp_path):
        vault = self._vault(tmp_path / "vault")
        output = tmp_path / "out"
        classifications = kc.plan_conversion(vault)
        kc.apply_conversion(vault, classifications, backup=False, output=output)
        # Original inbox still has the file
        assert (vault / "inbox/clip.md").exists()
        # Output has it under raw/
        assert (output / "raw/inbox/clip.md").exists()

    def test_required_dirs_created(self, tmp_path):
        vault = self._vault(tmp_path / "vault")
        output = tmp_path / "out"
        classifications = kc.plan_conversion(vault)
        kc.apply_conversion(vault, classifications, backup=False, output=output)
        assert (output / "raw").is_dir()
        assert (output / "_indexes").is_dir()
        assert (output / "_meta" / "logs").is_dir()

    def test_log_written(self, tmp_path):
        vault = self._vault(tmp_path / "vault")
        output = tmp_path / "out"
        classifications = kc.plan_conversion(vault)
        kc.apply_conversion(vault, classifications, backup=False, output=output)
        logs = list((output / "_meta" / "logs").glob("convert-*.json"))
        assert len(logs) == 1
        data = json.loads(logs[0].read_text())
        assert isinstance(data, list)
        assert len(data) == 3

    def test_backup_creates_sibling(self, tmp_path):
        vault = self._vault(tmp_path / "vault")
        classifications = kc.plan_conversion(vault)
        kc.apply_conversion(vault, classifications, backup=True, output=None)
        backups = list(tmp_path.glob("vault.backup.*"))
        assert len(backups) == 1

    def test_already_raw_files_stamped_not_moved(self, tmp_path):
        vault = make_vault(tmp_path / "vault", {
            "raw/existing.md": "---\nsource: https://x.com\n---\n# Already raw",
        })
        output = tmp_path / "out"
        classifications = kc.plan_conversion(vault)
        kc.apply_conversion(vault, classifications, backup=False, output=output)
        assert (output / "raw/existing.md").exists()
        assert not (output / "raw/raw/existing.md").exists()

    def test_collision_safe_move(self, tmp_path):
        vault = make_vault(tmp_path / "vault", {
            "inbox/clip.md": "---\nsource: https://x.com\n---\n# Clipped A",
            "raw/inbox/clip.md": "---\nstatus: raw\n---\n# Already there",
        })
        output = tmp_path / "out"
        classifications = kc.plan_conversion(vault)
        kc.apply_conversion(vault, classifications, backup=False, output=output)
        assert (output / "raw/inbox/clip.md").exists()
        assert (output / "raw/inbox/clip_1.md").exists()


# ---------------------------------------------------------------------------
# plan_conversion
# ---------------------------------------------------------------------------

class TestPlanConversion:
    def test_skips_system_dirs(self, tmp_path):
        vault = make_vault(tmp_path, {
            ".obsidian/config.md": "# obsidian internal",
            ".git/COMMIT_EDITMSG.md": "# git internal",
            "_meta/log.md": "# meta",
            "notes/real.md": "# Real note",
        })
        results = kc.plan_conversion(vault)
        paths = [c.path for c in results]
        assert all(".obsidian" not in p for p in paths)
        assert all(".git" not in p for p in paths)
        assert all("_meta" not in p for p in paths)
        assert any("real.md" in p for p in paths)

    def test_returns_all_md_files(self, tmp_path):
        vault = make_vault(tmp_path, {
            "a.md": "# A",
            "sub/b.md": "# B",
            "sub/deep/c.md": "# C",
        })
        results = kc.plan_conversion(vault)
        assert len(results) == 3


# ---------------------------------------------------------------------------
# Classifier — missing signal paths
# ---------------------------------------------------------------------------

class TestClassifyNoteSignals:
    def test_long_no_wikilinks_raw_signal(self, tmp_path):
        vault = make_vault(tmp_path, {
            "misc/longimport.md": "# Long imported article\n\n" + "word " * 1600,
        })
        cls = kc.classify_note(vault / "misc/longimport.md", vault)
        assert any("looks imported" in r for r in cls.reasons)

    def test_filename_pattern_clipped(self, tmp_path):
        vault = make_vault(tmp_path, {
            "misc/article-clipped-2026.md": "---\nsource: https://x.com\n---\n# Clip",
        })
        cls = kc.classify_note(vault / "misc/article-clipped-2026.md", vault)
        assert any("filename matches" in r for r in cls.reasons)

    def test_filename_pattern_readwise(self, tmp_path):
        vault = make_vault(tmp_path, {
            "misc/my-readwise-export.md": "---\nsource: https://x.com\n---\n# Export",
        })
        cls = kc.classify_note(vault / "misc/my-readwise-export.md", vault)
        assert any("filename matches" in r for r in cls.reasons)


# ---------------------------------------------------------------------------
# print_summary
# ---------------------------------------------------------------------------

class TestPrintSummary:
    def test_empty_list(self, capsys):
        kc.print_summary([])
        assert "No notes found" in capsys.readouterr().out

    def test_summary_counts(self, capsys):
        notes = [
            kc.NoteClassification("a.md", "raw", 0.8),
            kc.NoteClassification("b.md", "compiled", 0.9),
            kc.NoteClassification("c.md", "unsorted", 0.0),
        ]
        kc.print_summary(notes)
        out = capsys.readouterr().out
        assert "Total notes" in out
        assert "raw" in out
        assert "compiled" in out
        assert "unsorted" in out


# ---------------------------------------------------------------------------
# add_status_frontmatter — read error path
# ---------------------------------------------------------------------------

class TestAddStatusFrontmatterErrors:
    def test_unreadable_file_silently_skipped(self, tmp_path):
        missing = tmp_path / "ghost.md"
        kc.add_status_frontmatter(missing, "raw")   # should not raise


# ---------------------------------------------------------------------------
# apply_conversion — edge paths
# ---------------------------------------------------------------------------

class TestApplyConversionEdgePaths:
    def test_output_exists_exits(self, tmp_path):
        vault = make_vault(tmp_path / "vault", {"note.md": "# Note"})
        existing_output = tmp_path / "out"
        existing_output.mkdir()
        classifications = [kc.NoteClassification("note.md", "compiled", 0.9)]
        with pytest.raises(SystemExit):
            kc.apply_conversion(vault, classifications, backup=False, output=existing_output)

    def test_skipped_missing_files_counted(self, tmp_path, capsys):
        vault = make_vault(tmp_path / "vault", {"real.md": "# Real"})
        classifications = [
            kc.NoteClassification("real.md", "compiled", 0.9),
            kc.NoteClassification("ghost.md", "raw", 0.8),   # doesn't exist
        ]
        kc.apply_conversion(vault, classifications, backup=False, output=None)
        out = capsys.readouterr().out
        assert "Skipped" in out


# ---------------------------------------------------------------------------
# LLM backends — mocked
# ---------------------------------------------------------------------------

class TestClassifyViaAnthropic:
    def test_missing_api_key_warns_stderr(self, tmp_path, capsys):
        with patch.dict(os.environ, {}, clear=True):
            os.environ.pop("ANTHROPIC_API_KEY", None)
            result = kc._classify_via_anthropic("note.md", "content", "model", api_key=None)
        assert result is None
        assert "ANTHROPIC_API_KEY" in capsys.readouterr().err

    def test_import_error_warns_stderr(self, capsys):
        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "fake"}):
            with patch.dict(sys.modules, {"anthropic": None}):
                result = kc._classify_via_anthropic("note.md", "content", "model", api_key=None)
        assert result is None
        assert "anthropic package not installed" in capsys.readouterr().err

    def test_successful_response_parsed(self):
        mock_block = MagicMock()
        mock_block.text = '{"classification": "raw", "reason": "looks clipped"}'
        mock_msg = MagicMock()
        mock_msg.content = [mock_block]

        mock_client = MagicMock()
        mock_client.messages.create.return_value = mock_msg
        mock_anthropic = MagicMock()
        mock_anthropic.Anthropic.return_value = mock_client

        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "fake"}):
            with patch.dict(sys.modules, {"anthropic": mock_anthropic}):
                result = kc._classify_via_anthropic("note.md", "excerpt", "model", api_key=None)

        assert result == {"classification": "raw", "reason": "looks clipped"}

    def test_api_exception_warns_stderr(self, capsys):
        mock_client = MagicMock()
        mock_client.messages.create.side_effect = Exception("rate limit")
        mock_anthropic = MagicMock()
        mock_anthropic.Anthropic.return_value = mock_client

        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "fake"}):
            with patch.dict(sys.modules, {"anthropic": mock_anthropic}):
                result = kc._classify_via_anthropic("note.md", "excerpt", "model", api_key=None)

        assert result is None
        assert "Anthropic API error" in capsys.readouterr().err


class TestClassifyViaOpenAICompat:
    def test_successful_response_parsed(self):
        response_body = json.dumps({
            "choices": [{"message": {"content": '{"classification": "compiled", "reason": "synthesized"}'}}]
        }).encode()
        mock_resp = MagicMock()
        mock_resp.read.return_value = response_body
        mock_resp.__enter__ = lambda s: s
        mock_resp.__exit__ = MagicMock(return_value=False)

        with patch("urllib.request.urlopen", return_value=mock_resp):
            result = kc._classify_via_openai_compat(
                "note.md", "excerpt", "llama3.2", "http://localhost:11434", api_key=None
            )
        assert result == {"classification": "compiled", "reason": "synthesized"}

    def test_url_error_warns_stderr(self, capsys):
        with patch("urllib.request.urlopen", side_effect=urllib.error.URLError("refused")):
            result = kc._classify_via_openai_compat(
                "note.md", "excerpt", "llama3.2", "http://localhost:11434", api_key=None
            )
        assert result is None
        assert "unreachable" in capsys.readouterr().err

    def test_generic_exception_warns_stderr(self, capsys):
        with patch("urllib.request.urlopen", side_effect=ValueError("bad json")):
            result = kc._classify_via_openai_compat(
                "note.md", "excerpt", "llama3.2", "http://localhost:11434", api_key=None
            )
        assert result is None
        assert "LLM error" in capsys.readouterr().err

    def test_uses_ollama_as_default_key(self):
        """Falls back to 'ollama' when no API key env var is set."""
        response_body = json.dumps({
            "choices": [{"message": {"content": '{"classification": "raw", "reason": "x"}'}}]
        }).encode()
        mock_resp = MagicMock()
        mock_resp.read.return_value = response_body
        mock_resp.__enter__ = lambda s: s
        mock_resp.__exit__ = MagicMock(return_value=False)

        with patch.dict(os.environ, {}, clear=True):
            os.environ.pop("OPENAI_API_KEY", None)
            with patch("urllib.request.urlopen", return_value=mock_resp) as mock_open:
                kc._classify_via_openai_compat(
                    "note.md", "excerpt", "llama3.2", "http://localhost:11434", api_key=None
                )
        call_args = mock_open.call_args[0][0]
        assert "ollama" in call_args.headers.get("Authorization", "")


# ---------------------------------------------------------------------------
# classify_with_llm orchestrator
# ---------------------------------------------------------------------------

class TestClassifyWithLLM:
    def test_empty_unsorted_returns_early(self, tmp_path):
        vault = make_vault(tmp_path, {"note.md": "# Note"})
        kc.classify_with_llm([], vault, "model", None, None)  # should not raise

    def test_anthropic_path_called(self, tmp_path):
        vault = make_vault(tmp_path, {"misc/note.md": "# Note"})
        cls = kc.NoteClassification("misc/note.md", "unsorted", 0.0)

        with patch.object(kc, "_classify_via_anthropic", return_value={"classification": "raw", "reason": "test"}) as mock_fn:
            kc.classify_with_llm([cls], vault, kc.DEFAULT_LLM_MODEL_ANTHROPIC, llm_host=None, api_key="key")

        mock_fn.assert_called_once()
        assert cls.classification == "raw"
        assert cls.confidence == 0.8

    def test_openai_compat_path_called_when_host_set(self, tmp_path):
        vault = make_vault(tmp_path, {"misc/note.md": "# Note"})
        cls = kc.NoteClassification("misc/note.md", "unsorted", 0.0)

        with patch.object(kc, "_classify_via_openai_compat", return_value={"classification": "compiled", "reason": "test"}) as mock_fn:
            kc.classify_with_llm([cls], vault, "llama3.2", llm_host="http://localhost:11434", api_key=None)

        mock_fn.assert_called_once()
        assert cls.classification == "compiled"

    def test_default_model_swapped_for_ollama(self, tmp_path):
        vault = make_vault(tmp_path, {"misc/note.md": "# Note"})
        cls = kc.NoteClassification("misc/note.md", "unsorted", 0.0)

        with patch.object(kc, "_classify_via_openai_compat", return_value=None) as mock_fn:
            kc.classify_with_llm(
                [cls], vault, kc.DEFAULT_LLM_MODEL_ANTHROPIC,
                llm_host="http://localhost:11434", api_key=None
            )

        _, _, effective_model, _, _ = mock_fn.call_args[0]
        assert effective_model == kc.DEFAULT_LLM_MODEL_OLLAMA

    def test_no_result_leaves_classification_unchanged(self, tmp_path):
        vault = make_vault(tmp_path, {"misc/note.md": "# Note"})
        cls = kc.NoteClassification("misc/note.md", "unsorted", 0.0)

        with patch.object(kc, "_classify_via_anthropic", return_value=None):
            kc.classify_with_llm([cls], vault, "model", None, None)

        assert cls.classification == "unsorted"


# ---------------------------------------------------------------------------
# main() — via sys.argv patching
# ---------------------------------------------------------------------------

class TestMain:
    def test_dry_run(self, tmp_path, capsys):
        vault = make_vault(tmp_path, {"inbox/clip.md": "---\nsource: https://x.com\n---\n# Clip"})
        with patch("sys.argv", ["karpathy-convert", str(vault)]):
            kc.main()
        out = capsys.readouterr().out
        assert "DRY RUN" in out
        assert "raw" in out

    def test_dry_run_with_report(self, tmp_path):
        vault = make_vault(tmp_path, {"inbox/clip.md": "---\nsource: https://x.com\n---\n# Clip"})
        report = tmp_path / "report.json"
        with patch("sys.argv", ["karpathy-convert", str(vault), "--report", str(report)]):
            kc.main()
        data = json.loads(report.read_text())
        assert isinstance(data, list)
        assert len(data) == 1

    def test_apply_with_output(self, tmp_path):
        vault = make_vault(tmp_path / "vault", {"inbox/clip.md": "---\nsource: https://x.com\n---\n# Clip"})
        out = tmp_path / "out"
        with patch("sys.argv", ["karpathy-convert", str(vault), "--apply", "--output", str(out)]):
            kc.main()
        assert (out / "CLAUDE.md").exists()
        assert (out / "raw/inbox/clip.md").exists()

    def test_apply_with_llm_no_key(self, tmp_path, capsys):
        vault = make_vault(tmp_path / "vault", {"misc/note.md": "# Note"})
        out = tmp_path / "out"
        with patch.dict(os.environ, {}, clear=True):
            os.environ.pop("ANTHROPIC_API_KEY", None)
            with patch("sys.argv", ["karpathy-convert", str(vault), "--apply", "--output", str(out), "--llm"]):
                kc.main()
        assert "ANTHROPIC_API_KEY" in capsys.readouterr().err

    def test_invalid_vault_exits(self, tmp_path):
        with patch("sys.argv", ["karpathy-convert", str(tmp_path / "nonexistent")]):
            with pytest.raises(SystemExit):
                kc.main()
