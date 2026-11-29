# OpenMinion overview

OpenMinion is a Python-first, local-first runtime for tool-using AI agents.
One shared runtime spans four surfaces: a CLI, a Python API, a local HTTP
API, and daemon-backed workflows. It is published on PyPI as `openminion`
(current line 0.1.x, public preview) and requires Python 3.11+.

State is local and durable: sessions, conversations, threads, runs,
artifacts, and memory records are stored on the operator's machine
(SQLite by default). Runs are inspectable — status, logs, and diagnostics
are first-class surfaces (`openminion agent status`, `openminion agent logs`,
`openminion doctor`).

Agents are embedded from Python with `from openminion import Agent, tool`.
Custom tools are plain functions decorated with `@tool`; declaring
`min_scope="READ_ONLY"` lets the default action policy run a tool without a
confirmation prompt, while write tools are confirmed first. Configuration
lives in an `agents.json` file: `~/.openminion/agents.json` for interactive
use, or a project-scoped `./.openminion/agents.json`.

OpenMinion explicitly does not claim finished walk-away autonomy or a
managed cloud control plane; its stated best fit is bounded local
workflows, tool use, integrations, and operator-driven agents.
