# Provider and permission notes

OpenMinion talks to models through a provider abstraction. Built-in setup
providers include OpenAI, Anthropic, OpenRouter, Cerebras, Groq, xAI,
Mistral, Together, a custom OpenAI- or Anthropic-compatible endpoint, and
Cortensor Portal (hosted Cortensor-backed inference, OpenAI-compatible).
Most hosted providers take their credential from an environment variable,
e.g. `OPENAI_API_KEY` or `ANTHROPIC_API_KEY`.

Two paths need no hosted credential. The `echo` provider
(`openminion config init --provider echo`) exercises configuration,
storage, sessions, and CLI plumbing without calling a model; readiness
reports label this state `demo`, not `ready`. Ollama is a local provider
(endpoint http://127.0.0.1:11434, no credential required) for running a
local model such as llama3.1.

Permissions are policy-gated. In the interactive CLI, `/permissions`
switches between Read only, Ask, Workspace auto, and Full access.
Structured file tools stay confined to the workspace and explicitly added
directories; host commands are disabled unless a sandbox is configured or
the operator explicitly opts in with `--allow-unsandboxed-exec`.

Portal is optional for Hackathon #5 qualification: participants without
Portal or Gemma4 access are not penalized.
