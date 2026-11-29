# BriefSmith — a research-brief agent on the OpenMinion 0.1 SDK

**Cortensor Hackathon #5 entry.**

BriefSmith turns a folder of local source notes into a structured research
brief. Give it a topic and a directory of Markdown/text notes; the agent
lists the sources, reads the relevant ones with its tools, and writes a
one-page brief with a TL;DR, source-attributed key points, and open
questions — flagging gaps instead of inventing facts.

It is a deliberately small, repeatable workflow built entirely on the
OpenMinion 0.1 Python SDK: one `Agent`, two custom `@tool` functions, a
durable session, and the SDK's permission model.

## How it uses the OpenMinion SDK

- **Agent execution** — `briefsmith.py` embeds the runtime with
  `from openminion import Agent, tool, ProviderError` and runs one bounded
  task per invocation: `agent.run(...)` inside an `Agent(...)` context
  manager (same pattern as the official `examples/starter/quickstart.py`).
- **Tools** — two custom tools declared with
  `@tool(min_scope="READ_ONLY", idempotent=True)`:
  `list_sources()` enumerates the notes in the sources folder and
  `read_source(file_name)` returns one note's text (path traversal refused,
  output capped under the runtime's tool-result budget). Because both are
  read-only, the default action policy (`mode=auto`,
  `allow_read_only_without_prompt`) runs them without a confirmation
  prompt — the permissions building block is exercised, not bypassed.
- **Sessions** — each topic gets a stable `session_id`
  (`briefsmith-<topic-slug>`), so re-running a topic resumes its durable
  local session instead of starting cold.
- **Models / providers** — model access goes through OpenMinion's provider
  abstraction via `agents.json`. The `echo` provider gives a
  credential-free smoke test; any configured provider (OpenAI, Anthropic,
  OpenRouter, Groq, Ollama locally, Cortensor Portal, …) runs the same
  code unchanged.
- **Diagnostics** — run state is inspectable with the stock surfaces:
  `openminion status readiness`, `openminion agent status`,
  `openminion doctor --check-turn`.

## Setup

Requires Python 3.11+.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Keep OpenMinion state project-local (optional but tidy):
export OPENMINION_HOME="$PWD"
export OPENMINION_DATA_ROOT="$PWD/.openminion"

# Credential-free smoke test (echo provider — exercises plumbing, no model):
openminion config init --provider echo

# …or configure a real model (one of):
openminion setup                       # interactive provider + model picker
#   export OPENAI_API_KEY=...          # hosted providers read keys from env
#   Cortensor Portal access also works if you have it (optional).
```

### Verified local recipe — Ollama, no account, no key (used for our runs)

```bash
ollama pull qwen2.5:3b-instruct
OLLAMA_CONTEXT_LENGTH=8192 ollama serve &   # listens on 127.0.0.1:11434
```

Then in `.openminion/agents.json` set: agent `provider` → `ollama`;
`providers.ollama.model` → `qwen2.5:3b-instruct`;
`providers.ollama.tool_call_strategy` → `hybrid`;
`providers.ollama.timeout_seconds` → `600`; and the runtime
`brain_turn_timeout_seconds` / `chat_turn_timeout_seconds` → `1800`
(the defaults are calibrated for hosted APIs; local CPU inference of a
multi-step tool loop is much slower — a 3-source brief took ~20 min on
a ~1.5 vCPU VM, seconds-to-minutes on a typical laptop).

Two environment notes from our test host (yours may differ):
if `*_proxy` / `no_proxy` variables are set, strip them for the
BriefSmith process — httpx 0.28.1 misparses some `no_proxy` lists and
fails even localhost calls with `InvalidURL: Invalid port: ':1]'`;
and if your Ollama runs as a system service without proxy env, its
model pulls may fail — start `ollama serve` from a shell that carries
the proxy variables instead.

## Run

```bash
python briefsmith.py "OpenMinion building blocks" --sources sample_sources
```

Output: the brief is printed to stdout and saved to
`briefs/openminion-building-blocks-brief.md`. Options: `--out FILE`,
`--session ID`, `--config PATH` (custom `agents.json`).

The bundled `sample_sources/` notes (about OpenMinion and this hackathon)
make the demo self-contained; point `--sources` at any folder of your own
`.md`/`.txt` notes to brief a different topic.

## Demo

Demo video (2:58, replay of the verified real-model run):
[demo/briefsmith-demo.mp4](demo/briefsmith-demo.mp4) — also embedded in the
repo file view. It walks through the sources, the run's tool calls
(`list_sources` ×1, `read_source` ×3, from the SDK telemetry store), the
generated brief, and one honest limitation (citation format with a 3B
local model). The run itself was verified locally with Ollama +
qwen2.5:3b-instruct — see NOTES.md, "Real-model verification".

## Building Blocks Tested / What We Learned

See [NOTES.md](NOTES.md) — kept there in draft form for the submission PR.

## License / dependencies

Project code: MIT (proposed). Sole runtime dependency: `openminion`
(Apache-2.0), installed from PyPI. No secrets are stored in this repo;
provider keys stay in environment variables.
