"""BriefSmith — a local research-brief agent built on the OpenMinion 0.1 Python SDK.

Workflow (one useful, repeatable task):
  1. You give it a topic and a folder of local source notes (.md / .txt).
  2. The agent lists the sources, reads the relevant ones with its tools,
     and writes a structured Markdown research brief.
  3. The brief is printed and saved to an output file.

The agent itself is pure OpenMinion: an ``Agent`` with two custom ``@tool``
functions, a durable ``session_id``, and the SDK's permission model
(read-only tools run without a confirmation prompt under the default
action policy).

Setup:
  pip install "openminion>=0.1,<0.2"
  openminion config init --provider echo        # credential-free smoke test
  # or configure a real provider, e.g.:
  #   export OPENAI_API_KEY=...                   (key stays in your env)
  #   openminion setup                            (pick provider + model)

Run:
  python briefsmith.py "OpenMinion building blocks" --sources sample_sources
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from openminion import Agent, ProviderError, tool

# Set in main() from --sources before the Agent is constructed. The tools
# below close over this module-level value.
SOURCES_DIR: Path = Path("sample_sources")

# Keep single tool results under the runtime's default tool-result budget
# (runtime.agent_loop_tool_result_max_chars = 4000 in the generated config).
MAX_SOURCE_CHARS = 3_800

INSTRUCTIONS = """\
You are BriefSmith, a careful research analyst.

For every request you must follow this workflow:
1. Call list_sources to see which source notes are available.
2. Call read_source for every source it returns (the folders are small),
   passing the file name in the `file_name` argument, exactly as listed.
   Read all of them before writing anything.
3. Write the brief in Markdown with exactly these sections:
   ## TL;DR
   ## Key points
   ## Open questions

Rules:
- This is an offline task over static local documents. It never needs
  live data, news, or current events; the local source files are the
  complete evidence base.
- Use only facts found in the sources. Every key point MUST end with
  the bracketed name of the source file it came from. Format example:
  "- OpenMinion stores sessions and runs locally in SQLite [openminion-overview.md]"
  A key point without a trailing [file.md] attribution is a mistake.
- The TL;DR must summarize the topic itself, in the topic's own terms —
  not the project, event, or assignment the notes were written for.
- If the sources do not cover part of the topic, do not invent facts;
  put the gap under "Open questions" instead.
- Be concise: the whole brief should fit on one page.
- Output only the brief itself: no narration about your process,
  no preamble, no closing remarks.
"""


@tool(min_scope="READ_ONLY", idempotent=True)
def list_sources() -> str:
    """List the source notes available in the sources folder."""
    if not SOURCES_DIR.is_dir():
        return f"sources folder not found: {SOURCES_DIR}"
    names = sorted(
        p.name for p in SOURCES_DIR.iterdir() if p.suffix in {".md", ".txt"}
    )
    if not names:
        return f"no .md/.txt sources in {SOURCES_DIR}"
    return "\n".join(names)


@tool(min_scope="READ_ONLY", idempotent=True)
def read_source(file_name: str) -> str:
    """Read one source note by its file_name (exactly as returned by list_sources)."""
    # Confine reads to the sources folder: reject any path traversal.
    candidate = (SOURCES_DIR / file_name).resolve()
    if candidate.parent != SOURCES_DIR.resolve():
        return f"refused: {file_name!r} is outside the sources folder"
    if candidate.suffix not in {".md", ".txt"} or not candidate.is_file():
        return f"not found: {file_name}"
    text = candidate.read_text(encoding="utf-8")
    if len(text) > MAX_SOURCE_CHARS:
        text = text[:MAX_SOURCE_CHARS] + "\n[... truncated ...]"
    return text


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug or "brief"


def main() -> int:
    parser = argparse.ArgumentParser(description="Build a research brief with OpenMinion.")
    parser.add_argument("topic", nargs="+", help="research topic, e.g. 'edge caching'")
    parser.add_argument("--sources", default="sample_sources",
                        help="folder with .md/.txt source notes (default: sample_sources)")
    parser.add_argument("--out", default=None,
                        help="output file for the brief (default: briefs/<topic>-brief.md)")
    parser.add_argument("--config", default=None,
                        help="path to an OpenMinion agents.json (default: SDK project default)")
    parser.add_argument("--session", default=None,
                        help="session id (default: briefsmith-<topic slug>)")
    args = parser.parse_args()

    topic = " ".join(args.topic).strip()
    global SOURCES_DIR
    SOURCES_DIR = Path(args.sources)

    session_id = args.session or f"briefsmith-{slugify(topic)}"
    out_path = Path(args.out) if args.out else Path("briefs") / f"{slugify(topic)}-brief.md"

    agent_kwargs: dict = {}
    if args.config:
        agent_kwargs["config_path"] = args.config

    print(f"[briefsmith] topic:   {topic}")
    print(f"[briefsmith] sources: {SOURCES_DIR}")
    print(f"[briefsmith] session: {session_id}")

    try:
        with Agent(
            instructions=INSTRUCTIONS,
            tools=[list_sources, read_source],
            session_id=session_id,
            **agent_kwargs,
        ) as agent:
            result = agent.run(
                f"Offline document task over static local files "
                f"(no live data, no news, no current events). "
                f"Topic: {topic}\n"
                "Use your tools to list and read the local source notes, "
                "then write the brief from those files only."
            )
    except ProviderError as exc:
        print(f"[briefsmith] provider failed: {exc}", file=sys.stderr)
        print(
            "[briefsmith] hint: configure a model provider first "
            "(`openminion config init --provider echo` for a credential-free "
            "smoke test, or `openminion setup` for a real model).",
            file=sys.stderr,
        )
        return 2

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(result.text.strip() + "\n", encoding="utf-8")
    print(f"[briefsmith] session used: {result.session_id}")
    print(f"[briefsmith] brief written to {out_path}\n")
    print(result.text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
