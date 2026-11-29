# BriefSmith — submission notes (draft)

Prepared 2026-11-24. Status: **local scaffold + real-model run verified
— not submitted.** The model path is a fully local Ollama install
(qwen2.5:3b-instruct): zero external accounts, zero spending.
Facts below marked ✅ were verified by actually running the SDK on this
machine (Python 3.12.3, openminion 0.1.22). Anything else is marked as
pending/blocked, with the reason.

## Idea

**BriefSmith**: a research-brief agent. Input = a topic + a folder of local
`.md`/`.txt` source notes. The agent lists the notes, reads the relevant
ones with custom tools, and produces a one-page Markdown brief (TL;DR,
key points attributed to source files, open questions for gaps).

Why this idea (3 lines):
1. "Research brief agent" is the first idea the hackathon page itself
   lists, and it maps 1:1 onto the judging weights — a useful, repeatable
   workflow (25%) with obvious SDK surface (20%).
2. It runs entirely on local files, so the demo needs no external APIs
   and fits in under 5 minutes: install → run → open the brief.
3. It exercises several building blocks at once — agent execution, custom
   tools, permissions (read-only tools), durable sessions, diagnostics —
   which feeds the 25%-weighted findings/feedback criterion.

## What the SDK expects (from official docs + generated config)

- Install: `pip install openminion` (PyPI, 0.1.x line, Python 3.11+);
  also `pipx install openminion` / `uv tool install openminion`, or an
  editable source install from github.com/OpenMinion/openminion.
- Python API: `from openminion import Agent, ProviderError, tool`.
  `Agent(instructions=..., tools=[...], session_id=..., config_path=...)`
  is a context manager; `agent.run(prompt)` returns a result with `.text`
  and `.session_id`. Custom tools are functions with
  `@tool(min_scope="READ_ONLY", idempotent=True)`; a bare `@tool` counts
  as a write and is confirmed first under the default action policy.
- Config: `agents.json` — `~/.openminion/agents.json` by default, or
  project-scoped `./.openminion/agents.json`. Setting `OPENMINION_HOME`
  and `OPENMINION_DATA_ROOT` keeps all state (SQLite DB, logs, telemetry)
  inside the project folder. ✅ verified.
- Models: a provider + model + credential are configured per agent
  profile. Hosted providers read keys from env vars (`OPENAI_API_KEY`,
  `ANTHROPIC_API_KEY`, `OPENROUTER_API_KEY`, `GROQ_API_KEY`, …).
  Credential-free paths: the `echo` provider (plumbing only, no model),
  Ollama at `http://127.0.0.1:11434` (local model, no key), and
  Cortensor Portal (hosted, access coordinated by the hackathon team;
  optional for qualification).
- Runtime detail that matters for tool authors: the generated config sets
  `runtime.agent_loop_tool_result_max_chars = 4000`, so `read_source`
  caps its output at 3,800 chars.

## Submission requirements checklist (official)

- [x] OpenMinion 0.1 SDK is a meaningful part of the runtime
      (the whole workflow runs through `Agent` + custom tools)
- [x] One useful, repeatable workflow (notes folder → brief)
- [x] Real model-backed run — ✅ local Ollama qwen2.5:3b-instruct;
      tool calls verified in telemetry, brief grounded in the sources
      (see "Verified by running" — runs 3/4; format polish still open)
- [x] Public repo + README with setup/run instructions
      (draft ready in this folder; repo creation blocked, see below)
- [ ] 1–5 minute demo video — **not yet recorded**; note a full run on
      this VM takes ~20 min of CPU inference, so record on a faster
      machine (or narrate over a pre-run brief + telemetry replay)
- [x] "Building Blocks Tested" note (draft below)
- [x] "What We Learned" note (draft below)
- [ ] PR to the Hackathon #5 submission repo — **blocked, see below**
- Deadline: **December 18, 2026, Pacific Time** (DoraHacks listing;
  the GitBook timeline table still shows TBD).

## Blocked on accounts / keys (nothing here was registered or submitted)

1. ~~**A model path**~~ — **RESOLVED 2026-11-24**: local Ollama +
   qwen2.5:3b-instruct, no account, no key, no cost. (Portal/Gemma4
   remains untested — it is the only path that needs the team's
   Discord coordination, and it is optional.)
2. **A GitHub account** — needed to fork/star the OpenMinion repo
   (participation step 1), host this project publicly, and open the
   submission PR. No account exists yet.
3. **The Hackathon #5 submission-repo URL** — the docs say it "will be
   added before kickoff"; it was not present in the docs as of
   2026-11-24. Confirm via DoraHacks / Discord at submission time.
4. Prize payout (if placed) is in $COR to a designated wallet, and
   Cortensor may require identity/eligibility checks — out of scope for
   this prep.

## Verified by running (2026-11-24)

- ✅ `pip install openminion` in a fresh venv → openminion **0.1.22**;
  `openminion --version` → 0.1.22; `import openminion` works.
- ✅ `openminion config init --provider echo` → project-local
  `.openminion/agents.json` + SQLite state created.
- ✅ `openminion run "hello"` → `openminion: hello` (echo round-trip).
- ✅ Official `examples/starter/quickstart.py` runs unmodified against
  the echo config; reply is the echo provider parroting the prompt.
- ✅ `python briefsmith.py "OpenMinion building blocks" --sources sample_sources`
  → Agent constructed with instructions/tools/session, the requested
  `session_id` (`briefsmith-openminion-building-blocks`) came back in
  `result.session_id`, and the brief file was written to `briefs/`.
- ✅ `openminion setup --list-providers` and `openminion status readiness`
  run; readiness reports policy `mode=auto, default_action=require_confirm`.
- ❌ **Not verified (echo era)**: a real model run. The echo provider
  never calls tools and never writes a real brief — the echo-run output
  file was just the prompt parroted back.

### Real-model verification — Ollama, 2026-11-24 (second session)

Setup that works on this VM (recorded because it was hard-won):

- Ollama **0.40.17**; the systemd service it installs has no proxy env
  on this host, so its registry pulls fail with a TLS error. Working
  recipe: stop the service and run `ollama serve` from a shell that
  carries the host's egress-proxy env, with `OLLAMA_CONTEXT_LENGTH=8192`,
  `OLLAMA_MAX_LOADED_MODELS=1`, `OLLAMA_NUM_PARALLEL=1`. After an
  environment reset wiped `/usr/local`, the binary was reinstalled
  under `~/ollama-dist/bin/` (home survives resets; the 1.9 GB model
  store in `~/.ollama` was untouched).
- Model: **qwen2.5:3b-instruct** (Q4, 1.9 GB on disk, ~2.4 GB resident,
  100% CPU). Direct API smoke test: native tool calling works — the
  model returned a well-formed `list_sources` tool call.
- Config changes in `.openminion/agents.json` vs the echo setup:
  agent provider `echo` → `ollama`; ollama model →
  `qwen2.5:3b-instruct`; `tool_call_strategy` `fallback` → `hybrid`;
  provider timeout 60s → 600s; brain/chat turn timeouts → 1800s
  (CPU inference is far slower than the defaults assume).
- **Environment trap**: with this host's proxy variables present,
  httpx 0.28.1 throws `InvalidURL: Invalid port: ':1]'` even for
  `http://127.0.0.1:11434` (its parsing chokes on the bracketed-IPv6
  entries in `no_proxy`). BriefSmith runs must strip ALL `*_proxy`
  variables, `no_proxy`/`NO_PROXY` included. Local calls need no proxy.

The four Ollama runs (topic "OpenMinion building blocks", 3 sources):

- **Run 1** (4m13s) — blocked before any tool use: the SDK's
  freshness classifier (an LLM pre-pass) misread "Research topic: …"
  as freshness-sensitive and the runtime answered with its canned
  live-data refusal. Fix: the run prompt now states up front that the
  task is offline over static local files; the gate did not fire again.
- **Run 2** (17m48s) — `list_sources` ✅, but every `read_source` call
  failed: telemetry shows the model passed the argument as `file_name`
  while the parameter was named `name`, and the SDK silently stripped
  the unknown key (`removed_keys: ["file_name"]`) instead of erroring.
  The model retried for ~18 minutes, then wrote an ungrounded brief
  from imagination while claiming it had read a file. Fixes: the
  parameter is now named `file_name`, and the strategy is `hybrid`.
- **Run 3** (20m06s) — ✅ **the verified good run.** Telemetry:
  `list_sources` success + `read_source` ×3, all success, no stripped
  keys. The brief (kept as `briefs/openminion-building-blocks-brief.md`)
  is genuinely grounded — its key points (local-first runtime, four
  surfaces, SQLite state, no walk-away-autonomy claim, provider/env-var
  model, echo/Ollama) all come from the three source notes. Defects:
  no `[file.md]` citations despite the instruction, and the TL;DR led
  with the hackathon instead of the topic.
- **Run 4** (21m59s) — tool calls again perfect (list + 3 reads, all
  success), and the facts stayed grounded, but format discipline
  regressed: still zero citations even with an exact format example in
  the instructions, TL;DR again about the hackathon, and two extra
  sections (Conclusion / Writing the Brief) despite "exactly these
  sections". Verdict: at 3B scale on CPU, content grounding is
  reliable; strict format compliance is not. Iterations stopped here —
  the remaining gap is a model-capability limit, not a scaffold bug,
  and the demo can use a larger model with the same code.

**Brief quality verdict**: real, source-grounded briefs — yes
(run 3 is a fair sample). Citation/format compliance — not achieved
with qwen2.5:3b-instruct in 2 targeted attempts; expect it to need a
bigger model. Wall-clock ~20 min per brief on this VM (≈1.5 shared
vCPU) makes this host a verification rig, not a demo rig.

## Demo video outline (target ≈ 3 minutes, limit 1–5)

1. (0:00–0:30) Terminal: project folder, `openminion --version`,
   the configured real provider in `agents.json` (key never on screen).
2. (0:30–1:00) Show `sample_sources/` — three short notes; state the task.
3. (1:00–2:30) Run `python briefsmith.py "OpenMinion building blocks"`;
   narrate the tool calls (list → read), show the session id, open the
   generated brief; point out the `[source.md]` attributions and an
   "Open questions" gap the agent honestly flagged.
4. (2:30–3:15) Inspectability: `openminion status readiness` /
   `openminion agent inspect`; re-run the same topic to show the durable
   session being reused.
5. (3:15–3:30) Close: building blocks tested + the roughest edge found.

## Building Blocks Tested (draft for the submission PR)

- **Agent execution (Python API)** — verified end-to-end twice over:
  plumbing level with echo, and real-model level with local Ollama
  (config → session → run → tool calls → grounded brief → file). ✅
- **Tools** — two custom `@tool` functions; model-initiated calls are
  now verified in telemetry across two consecutive runs
  (`list_sources` + 3× `read_source`, all success). `read_source`
  enforces workspace confinement and output capping. The hard lesson
  lives in run 2: argument-name mismatch (`file_name` vs `name`) is
  silently stripped by the SDK, not surfaced as an error. ✅
- **Permissions** — both tools declare `min_scope="READ_ONLY"`; under
  the generated action policy (`auto`, `allow_read_only_without_prompt:
  true`, default `require_confirm`) they ran unprompted in every real
  run — no confirmation was ever requested for reads. ✅
- **Sessions** — stable per-topic `session_id`s created and persisted
  in local SQLite across four Ollama runs; ids round-trip through
  `result.session_id`. ✅ (Cross-run memory effect not yet isolated
  as its own test.)
- **Models / providers** — provider catalog and config generation
  verified; the **Ollama provider is now verified end-to-end**
  (native + hybrid tool calling with qwen2.5:3b-instruct). Hosted and
  Portal providers remain untested (no keys by design). ✅ (Ollama)
- **Diagnostics** — `status readiness`, `agent ls`, config/state
  layout exercised; the **telemetry SQLite store turned out to be the
  ground truth** for what the agent actually did (tool calls, stripped
  argument keys, statuses) — far more trustworthy than the brief text
  itself, which in run 2 claimed a read that had failed. ✅
- **Not tested** (out of scope for this minimal entry): memory, skills,
  tasks/scheduling, delegation/multi-agent rooms, MCP, Portal/Gemma4.

## What We Learned (draft for the submission PR)

- The **echo provider is a genuinely useful smoke test**: the full
  config → session → run → output pipeline can be verified with zero
  credentials. But its output parrots the prompt, so a "successful" run
  can look deceptively complete; only the readiness label (`demo`, not
  `ready`) gives it away. A louder CLI warning would help.
- **Project-local state works as documented**: `OPENMINION_HOME` +
  `OPENMINION_DATA_ROOT` keep everything inside the project folder,
  which makes a hackathon repo self-contained and reproducible.
- The **generated `agents.json` is ~600 lines**; the three fields a new
  builder actually needs (agent → provider, provider → model,
  provider → api_key_env) are buried. A commented minimal template
  would shorten time-to-first-run.
- The **tool-result budget (4,000 chars)** is a runtime config value
  that tool authors must discover on their own; it belongs in the
  `@tool` documentation, since it silently shapes tool design.
- **Docs gap**: the hackathon page says the submission-repo URL "will
  be added before kickoff" and DoraHacks lists kickoff as Oct 16, 2026,
  but as of Nov 24, 2026 the URL is still absent from the docs page.
- The Python API itself is ergonomic: the README embed example plus
  `examples/starter/quickstart.py` were enough to build against without
  reading SDK source.
- **The freshness classifier can hard-block legitimate offline work.**
  A pre-pass LLM call judged "Research topic: …" freshness-sensitive,
  and the runtime refused with canned "missing live-data evidence"
  wording — no tools ran at all. Wording the task as explicitly
  offline/static fixed it, but a research-brief agent should not have
  to argue with a router about whether local files are "live".
- **Silent argument stripping is a debugging trap.** When the model
  called `read_source(file_name=…)`, the SDK dropped the unknown key
  and invoked the tool with no argument; the failure looked like a
  tool problem, and the model burned ~18 minutes retrying. An
  unknown-key error returned to the model (or naming tool parameters
  the way models naturally do — `file_name`, not `name`) fixes it.
  Telemetry (`removed_keys`) was the only place this was visible.
- **Never trust the agent's self-report; read the telemetry.** In
  run 2 the brief cheerfully claimed "I have read the file" while
  every read had failed. The telemetry DB is the ground truth and
  should be part of any serious OpenMinion debugging workflow.
- **Small local models ground content better than they follow format.**
  qwen2.5:3b-instruct reliably read all sources and produced grounded
  facts, but ignored citation format and section discipline across
  two targeted instruction iterations. Budget format compliance as a
  model-size requirement, not a prompt-engineering problem.
- **`tool_call_strategy` matters**: the generated Ollama config ships
  `fallback` (text-parsed calls); `hybrid` (native first) plus a
  schema-faithful parameter name made tool calls deterministic here.
- **CPU inference changes the timeout calculus**: defaults (60s
  provider / 300s turn) are calibrated for hosted APIs. A 3B model on
  ~1.5 vCPU needs 600s/1800s, and a 3-source brief takes ~20 minutes
  wall-clock — plan demos accordingly.

## Remaining steps to a submittable entry (in order)

1. Create a GitHub account; fork + star OpenMinion/openminion; publish
   this folder as a public repo (`.venv/` and `.openminion/` are
   gitignored; publish only the tracked source files).
2. ~~Unblock one model path~~ — done: local Ollama (see above). For
   the demo, optionally re-run with a larger model (local 7–8B on a
   faster machine, or a hosted key) to get citation/format compliance;
   the code and config shape do not change.
3. ~~Re-run BriefSmith on a real provider and confirm tool calls~~ —
   done and telemetry-verified (runs 3/4). Remaining quality item:
   `[file.md]` citations — a model-capability gap at 3B, documented
   above, not a code bug.
4. Record the 1–5 min demo video (outline above; mind the ~20 min
   runtime on this VM — record elsewhere or narrate over run 3's
   brief + telemetry); link it in README.md.
5. Move the two notes above into the PR body / repo as the submission
   repo requires; they already reflect real results.
6. Confirm the Hackathon #5 submission-repo URL and open the PR before
   **Dec 18, 2026 PT**.
