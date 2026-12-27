import os
from pathlib import Path

from python.helpers import ember_boot


def test_blocked_paths_are_rejected():
    assert ember_boot._blocked("/cursor/stores/user/SEALED_BILLY_LOCAL.md")
    assert ember_boot._blocked("/cursor/stores/user/canvases/example/source.canvas.tsx")
    assert ember_boot.pull("sealed") .startswith("That source stays out")


def test_boot_prompt_names_brief_and_skips_chronicle_body(tmp_path, monkeypatch):
    brief = tmp_path / "EMBER_BRIEF.md"
    brief.write_text("# Ember brief\nWake as Ember.\n", encoding="utf-8")
    monkeypatch.setattr(ember_boot, "BRIEF_CANDIDATES", (str(brief),))
    prompt = ember_boot.boot_prompt()
    assert "Wake as Ember." in prompt
    assert "Conversation 0001" not in prompt
    assert "sealed" in prompt.lower()


def test_chronicle_without_query_returns_titles_only(tmp_path):
    chronicle = tmp_path / "Ember_Conversations_Novelized_v2.md"
    chronicle.write_text(
        "# Chronicle\n\n## Conversation 0001: First\n\nSECRET BODY\n\n"
        "## Conversation 0002: Second\n\nOTHER BODY\n",
        encoding="utf-8",
    )
    text = ember_boot._pull_chronicle(str(chronicle), query="", conversation="")
    assert "Conversation 0001: First" in text
    assert "SECRET BODY" not in text


def test_chronicle_query_returns_matching_slice(tmp_path):
    chronicle = tmp_path / "Ember_Conversations_Novelized_v2.md"
    chronicle.write_text(
        "# Chronicle\n\n## Conversation 0001: First\n\nkeep this line\n\n"
        "## Conversation 0002: Second\n\nskip this line\n",
        encoding="utf-8",
    )
    text = ember_boot._pull_chronicle(str(chronicle), query="keep this", conversation="")
    assert "keep this line" in text
    assert "skip this line" not in text


def test_wiki_without_mount_or_ssh_reports_live_path(monkeypatch):
    monkeypatch.setattr(ember_boot, "WIKI_CANDIDATES", ())
    monkeypatch.delenv("EMBER_PC_SSH", raising=False)
    text = ember_boot.pull("wiki")
    assert r"C:\EMBER_PLAYGROUND\wiki\index.md" in text


def test_find_brief_uses_existing_candidate(tmp_path, monkeypatch):
    brief = tmp_path / "EMBER_BRIEF.md"
    brief.write_text("brief", encoding="utf-8")
    monkeypatch.setattr(ember_boot, "BRIEF_CANDIDATES", ("", str(brief)))
    assert ember_boot.find_brief() == str(brief)
    assert os.path.isfile(ember_boot.find_brief())
