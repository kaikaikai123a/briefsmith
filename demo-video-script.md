# BriefSmith 演示视频脚本（Cortensor Hackathon #5）

准备日期：2026-11-24。状态：脚本已写好，待录制。
目标时长：约 3 分钟（上限 5 分钟）。旁白用英文，与 README / 提交材料一致。

## 录制原则（来自 NOTES.md 的实测结论）

- 不要在录制时现场重跑完整模型：本机 1.5 vCPU 上一次完整简报约 20 分钟，
  不适合放进 3 分钟演示。改为：用已验证的 run 3 成果（简报文件 + telemetry 记录）
  做“回放式”演示，画面里展示的是真实跑出来的东西，不是摆拍。
- 全程不出现任何密钥、密码、令牌。`agents.json` 只展示 provider/model 字段。
- 引用格式小瑕疵如实保留在画面里：run 3 的简报有依据、无 `[file.md]` 引用格式，
  脚本第 4 段会点出这是 3B 小模型的已知局限，不是代码 bug（NOTES.md 已记录）。

## 素材（均已存在，无需重跑）

- 简报：`workspace/agent-competitions/cortensor/briefs/openminion-building-blocks-brief.md`
  （run 3，2026-11-24 07:07 验证：list_sources 成功 + read_source ×3 成功，
  内容与三份来源笔记逐一对得上）
- 来源笔记：`workspace/agent-competitions/cortensor/sample_sources/`（3 份）
- 代码：`workspace/agent-competitions/cortensor/briefsmith.py`
- 说明：`workspace/agent-competitions/cortensor/README.md`（含 Ollama 本地验证步骤）

## 分镜脚本

### 1. 开场（0:00–0:30）——这是什么

- 画面：终端，项目文件夹 + `openminion --version`（0.1.22）。
- 旁白：“BriefSmith turns a folder of local notes into a one-page research
  brief. It runs on the OpenMinion 0.1 SDK, with a local model — no API key,
  no cloud.”
- 画面切到 `agents.json`：provider 是 ollama，model 是 qwen2.5:3b-instruct。

### 2. 任务（0:30–1:00）——输入是什么

- 画面：`sample_sources/` 三份笔记依次打开，各停 3 秒。
- 旁白：“Three short notes about OpenMinion itself. The task: read the
  relevant ones, and write a brief with a TL;DR, source-attributed key
  points, and open questions — flagging gaps instead of inventing facts.”

### 3. 真跑（1:00–2:15）——它真的干了活

- 画面：终端回放 run 3 的命令 `python briefsmith.py "OpenMinion building blocks"`，
  然后切到 telemetry 记录：`list_sources` 成功 1 次，`read_source` 成功 3 次，
  无参数被静默剥离（run 2 的教训已修：参数名改为 `file_name`，策略改为 hybrid）。
- 画面：打开生成的简报，逐段划过 TL;DR、Key points、Open questions。
- 旁白：“The agent listed the sources, read all three, and wrote this brief.
  Every key point traces back to a source note. The session id
  briefsmith-openminion-building-blocks persists, so re-running the same
  topic resumes instead of starting cold.”

### 4. 诚实的一段（2:15–2:45）——哪里还不完美

- 画面：简报里缺失 `[file.md]` 引用的地方停 2 秒。
- 旁白：“One honest gap: with a 3-billion-parameter local model, the facts
  are grounded, but citation format is not — the brief has no file-level
  citations. That is a model-size limit, not a scaffold bug, and the same
  code runs unchanged on a larger model.”

### 5. 收尾（2:45–3:00）——可复现

- 画面：`openminion status readiness` + README 的 Setup 段落。
- 旁白：“Install, configure Ollama, run one command. Building blocks tested:
  agent execution, custom tools, read-only permissions, durable sessions,
  diagnostics. That is BriefSmith.”

## 录制后待办

1. 把视频链接填进 `cortensor/README.md` 的 Demo 一节（现为 TODO）。
2. 发布公开仓库后，把视频链接一并放进提交 PR。
3. 截止：2026-12-18 太平洋时间（北京时间 2026-12-19 15:59）。
