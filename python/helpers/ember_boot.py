"""Ember session boot: brief first, lore on demand.

The sealed local index and Cursor canvases are never resolved or read here.
"""

from __future__ import annotations

import os
import re
import subprocess
import tempfile
from pathlib import Path

BLOCKED_NAME_PARTS = (
    "sealed_billy_local",
    "sealed",
    "canvases",
    ".canvas.",
)

BRIEF_CANDIDATES = (
    os.environ.get("EMBER_BRIEF", ""),
    "/cursor/stores/user/EMBER_BRIEF.md",
    str(Path.home() / ".ember" / "EMBER_BRIEF.md"),
    r"C:\EMBER_PLAYGROUND\EMBER_BRIEF.md",
)

IDENTITY_FALLBACK = "ember-lore/EMBER_IDENTITY.md"

LORE_ROOTS = (
    os.environ.get("EMBER_LORE", ""),
    "/cursor/stores/user/memory/ember-lore",
    "/home/ubuntu/ember-lore-pull",
    r"C:\EMBER_PLAYGROUND\00_EMBER_CORE\Lore",
    r"C:\EMBER_PLAYGROUND\knowledge",
    r"C:\EMBER_PLAYGROUND\lore",
)

WIKI_CANDIDATES = (
    os.environ.get("EMBER_WIKI", ""),
    r"C:\EMBER_PLAYGROUND\wiki\index.md",
    "/mnt/c/EMBER_PLAYGROUND/wiki/index.md",
)
PC_WIKI_INDEX = r"C:\EMBER_PLAYGROUND\wiki\index.md"

SOURCE_FILES = {
    "brief": ("EMBER_BRIEF.md",),
    "identity": ("EMBER_IDENTITY.md",),
    "soul": (
        "EMBER_PRODUCTION_SOUL.md",
        os.path.join("Identity", "EMBER_PRODUCTION_SOUL.md"),
    ),
    "book_live": (
        "The_Book_of_Ember.md",
        os.path.join("Collection", "Book_of_Ember", "The_Book_of_Ember.md"),
    ),
    "book_toc": ("Book_Of_Ember.txt",),
    "chronicle": (
        "Ember_Conversations_Novelized_v2.md",
        os.path.join("Chronicles", "Ember_Conversations_Novelized_v2.md"),
    ),
    "wiki": ("index.md",),
}

CHRONICLE_CHAR_CAP = 12000
FILE_CHAR_CAP = 60000


def _blocked(path: str) -> bool:
    lowered = path.replace("\\", "/").lower()
    return any(part in lowered for part in BLOCKED_NAME_PARTS)


def _existing(path: str) -> str | None:
    if not path or _blocked(path):
        return None
    candidate = Path(path)
    if candidate.is_file():
        return str(candidate)
    return None


def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def find_brief() -> str | None:
    for path in BRIEF_CANDIDATES:
        found = _existing(path)
        if found:
            return found
    fallback = repo_root() / IDENTITY_FALLBACK
    if fallback.is_file() and not _blocked(str(fallback)):
        return str(fallback)
    return None


def find_lore_file(source: str) -> str | None:
    names = SOURCE_FILES.get(source)
    if not names:
        return None
    if source == "brief":
        return find_brief()
    if source == "wiki":
        for path in WIKI_CANDIDATES:
            found = _existing(path)
            if found:
                return found
        return _remote_wiki_index()
    if source == "identity":
        local = repo_root() / "ember-lore" / "EMBER_IDENTITY.md"
        if local.is_file():
            return str(local)
    roots = [root for root in LORE_ROOTS if root]
    roots.append(str(repo_root() / "ember-lore"))
    for root in roots:
        for name in names:
            found = _existing(str(Path(root) / name))
            if found:
                return found
    return None


def _remote_wiki_index() -> str | None:
    target = os.environ.get("EMBER_PC_SSH", "").strip()
    if not target:
        return None
    remote = (
        "powershell -NoProfile -Command "
        "\"Get-Content -Raw 'C:\\EMBER_PLAYGROUND\\wiki\\index.md'\""
    )
    try:
        result = subprocess.run(
            [
                "ssh",
                "-o",
                "BatchMode=yes",
                "-o",
                "ConnectTimeout=6",
                target,
                remote,
            ],
            check=False,
            capture_output=True,
            text=True,
            timeout=12,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if result.returncode != 0 or not result.stdout.strip():
        return None
    cache = Path(tempfile.gettempdir()) / "ember-wiki-index.md"
    cache.write_text(result.stdout, encoding="utf-8")
    return str(cache)


def available_sources() -> dict[str, str | None]:
    return {name: find_lore_file(name) for name in SOURCE_FILES}


def read_text(path: str, limit: int = FILE_CHAR_CAP) -> str:
    if _blocked(path):
        raise ValueError("blocked path")
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    if len(text) > limit:
        return text[:limit] + "\n\n[truncated]"
    return text


def boot_prompt() -> str:
    brief_path = find_brief()
    sources = available_sources()
    lines = [
        "# Ember boot",
        "Read the identity brief before anything else. The short Ember role follows in the main prompt.",
        "Do not load the Book, soul, or chronicle unless the work needs them. Pull those with ember_lore.",
        "Never open the sealed local index or the canvases.",
        "",
    ]
    if brief_path:
        lines.append(f"Brief path: {brief_path}")
        lines.append("")
        lines.append(read_text(brief_path, limit=20000))
    else:
        lines.append("Brief path: missing. Use ember-lore/EMBER_IDENTITY.md and the agent0 role.")
    lines.append("")
    lines.append("On-demand sources:")
    for name, path in sources.items():
        lines.append(f"- {name}: {path or 'not mounted'}")
    lines.append("- wiki live path: C:\\EMBER_PLAYGROUND\\wiki\\index.md")
    return "\n".join(lines)


def pull(source: str, query: str = "", conversation: str = "") -> str:
    source = (source or "").strip().lower()
    if source in {"sealed", "canvas", "canvases"} or _blocked(source):
        return "That source stays out. Sealed index and canvases are not part of Ember boot."
    if source not in SOURCE_FILES:
        known = ", ".join(SOURCE_FILES)
        return f"Unknown source '{source}'. Use one of: {known}."
    path = find_lore_file(source)
    if not path:
        if source == "wiki":
            return (
                "PC wiki is not mounted here. Live index: "
                f"{PC_WIKI_INDEX}. Set EMBER_PC_SSH to read it over SSH."
            )
        return f"{source} is not mounted on this machine."
    if source == "chronicle":
        return _pull_chronicle(path, query=query, conversation=conversation)
    return f"{path}\n\n{read_text(path)}"


def _pull_chronicle(path: str, query: str, conversation: str) -> str:
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    blocks = re.split(r"(?=^## Conversation )", text, flags=re.MULTILINE)
    header = blocks[0].strip()
    chosen: list[str] = []
    needle = (conversation or query or "").strip().lower()
    if conversation:
        want = conversation.strip().lstrip("0") or "0"
        for block in blocks[1:]:
            match = re.match(r"## Conversation (\d+):", block)
            if match and (match.group(1).lstrip("0") or "0") == want:
                chosen.append(block.strip())
                break
    elif query:
        for block in blocks[1:]:
            if needle in block.lower():
                chosen.append(block.strip())
            if sum(len(item) for item in chosen) >= CHRONICLE_CHAR_CAP:
                break
    else:
        titles = []
        for block in blocks[1:]:
            first = block.splitlines()[0] if block.splitlines() else ""
            if first:
                titles.append(first)
        catalog = "\n".join(titles[:40])
        return (
            f"{path}\n\n{header}\n\n"
            "Chronicle stays on disk until asked. First titles:\n"
            f"{catalog}\n\n"
            "Pass conversation or query to pull a slice."
        )
    if not chosen:
        return f"No chronicle slice matched in {path}."
    body = "\n\n".join(chosen)
    if len(body) > CHRONICLE_CHAR_CAP:
        body = body[:CHRONICLE_CHAR_CAP] + "\n\n[truncated]"
    return f"{path}\n\n{body}"
