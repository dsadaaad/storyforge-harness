# StoryForge Harness v0.1.0 中文使用手册

本文说明如何在 Windows 11 上从零启动 StoryForge、创建小说项目、运行三个人工审批闸门、
规划动漫或真人单集、导出 1080p 成片，以及如何处理预算暂停、断点恢复和常见故障。

## 1. 使用范围与当前边界

StoryForge v0.1.0 是本地优先的单人创作 Harness。它适合把灵感或已有小说组织为：

```text
灵感/原稿
  → Story Bible 与连续性账本
  → 长篇章节
  → 单集剧本
  → 镜头表与时间线
  → 动漫或真人视觉方案
  → 配音、音乐、字幕
  → 1080p H.264/AAC 成片
```

当前版本已经提供可恢复工作流、三个人工闸门、Mock 供应商、小说导入导出、双视觉时间线、
FastAPI、CLI、中文 Web 工作台和 FFmpeg 输出。DashScope 与 fal.ai 的异步协议已经过离线
契约测试；其他真实供应商需要配置具体模型、价格和区域参数后再进行手动冒烟测试。

不要把本版本直接当作多用户 SaaS、自动发布平台或无需复核的全自动电影工厂。真实云模型的
质量、价格、内容政策和 API 均可能变化，最终镜头和权利状态必须由创作者确认。

## 2. 安全与版权准备

开始前请确认：

1. 撤销任何曾出现在聊天、截图、日志或提交记录中的 GitHub/API 令牌。
2. 只导入你拥有版权、获得明确授权或属于公版的文本与素材。
3. 为每份外部文本和素材保存来源、许可证、允许用途和授权证明。
4. 开发仓库设置为 GitHub Private；`workspace/`、`media/`、`exports/` 和 `.env` 默认不进 Git。
5. 云密钥存入 Windows Credential Manager/keyring，不写进 YAML、SQLite、README 或前端代码。

`RightsRecord` 是强制导入边界。没有权利记录时，小说导入器会拒绝继续。

## 3. 系统要求

- Windows 11 64 位。
- Python 3.12 或更高版本。
- Node.js 20 或更高版本。
- pnpm 10。
- 至少 5 GB 可用磁盘空间；真实视频项目建议预留更多空间。
- 不需要 Docker、Redis 或云服务器。

RTX 3050 4GB 可以承担轻量本地任务和合成；高质量长视频镜头通常仍建议使用云 API。

## 4. 安装

在 PowerShell 中进入仓库：

```powershell
cd "C:\Users\166\Documents\创作\storyforge-harness"
Set-ExecutionPolicy -Scope Process Bypass
.\bootstrap.ps1
```

脚本会完成以下工作：

- 创建仓库内的 `.venv`；
- 安装 StoryForge 与开发依赖；
- 安装前端依赖并构建 React 工作台；
- 通过 `imageio-ffmpeg` 准备 FFmpeg；
- 执行 `storyforge doctor`。

只查看步骤而不修改文件：

```powershell
.\bootstrap.ps1 -DryRun
```

手动安装方式：

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
pnpm install --frozen-lockfile
pnpm web:build
.\.venv\Scripts\storyforge.exe doctor
```

健康检查应显示 Python、FFmpeg、SQLite FTS5 三项 `[OK]`。

## 5. 启动中文工作台

```powershell
.\start.ps1
```

默认地址：<http://127.0.0.1:8765>。

也可以指定端口：

```powershell
.\start.ps1 -Port 9000
```

或直接使用 CLI：

```powershell
.\.venv\Scripts\storyforge.exe serve --workspace workspace --host 127.0.0.1 --port 8765
```

API 文档位于 <http://127.0.0.1:8765/docs>。Web 工作台包含六个区域：项目总览、小说编辑器、
剧本与分镜、角色与场景资产、制作运行台、成本与设置。

## 6. 创建第一个项目

```powershell
.\.venv\Scripts\storyforge.exe init "归航者" --workspace workspace
```

命令会输出项目名称与 `project_id`。后续命令需要使用这个 ID。元数据保存在
`workspace/storyforge.db`，大型资产应放在内容寻址资产目录中，而不是提交到 Git。

## 7. 可用工作流

仓库提供三个版本化 YAML 工作流：

| 工作流 ID | 用途 | 人工闸门 |
| --- | --- | --- |
| `novel-production` | 灵感、Story Bible、章节草稿 | Gate A：故事包 |
| `episode-anime` | 动漫单集剧本、分镜、配音、粗剪与导出 | Gate A/B/C |
| `episode-live-action` | 真人短剧单集、写实分镜、配音、粗剪与导出 | Gate A/B/C |

YAML 位于 `workflows/`。节点 `kind` 的前缀决定供应商，例如 `mock.text` 解析到内置 Mock
供应商。修改工作流前应保持 DAG 无环、节点 ID 唯一，并让依赖节点先于下游执行。

## 8. 完整运行动漫单集

假设项目 ID 为 `$ProjectId`：

```powershell
$ProjectId = "替换为项目 ID"
.\.venv\Scripts\storyforge.exe run $ProjectId `
  --workflow episode-anime `
  --budget 1000 `
  --workspace workspace
```

第一次运行会在 Gate A 暂停，并输出 `run_id`。保存该 ID：

```powershell
$RunId = "替换为运行 ID"
```

### Gate A：故事与单集剧本

检查故事目标、角色动机、场景、对白、预计片长和改编范围。确认后：

```powershell
.\.venv\Scripts\storyforge.exe approve $RunId gate-a `
  --actor creator --workspace workspace
.\.venv\Scripts\storyforge.exe resume $RunId --workspace workspace
```

### Gate B：视觉分镜与预算

检查角色造型、场景参考、动画板、镜头清单、视觉连续性和预计云费用。确认后：

```powershell
.\.venv\Scripts\storyforge.exe approve $RunId gate-b `
  --actor creator --workspace workspace
.\.venv\Scripts\storyforge.exe resume $RunId --workspace workspace
```

### Gate C：粗剪、字幕和声音

检查粗剪节奏、字幕、配音、音乐、音量和最终导出设置。确认后：

```powershell
.\.venv\Scripts\storyforge.exe approve $RunId gate-c `
  --actor creator --workspace workspace
.\.venv\Scripts\storyforge.exe resume $RunId --workspace workspace
```

最终状态应为 `SUCCEEDED`。真人模板只需把工作流换成 `episode-live-action`，审批步骤相同。

## 9. 预算控制

`--budget` 使用人民币额度。默认策略：

- 预计总额达到 80%：产生提醒；
- 预计达到或超过 100%：在供应商调用前硬暂停；
- 未获人工批准时不会继续产生超额调用。

确认接受超额预算：

```powershell
.\.venv\Scripts\storyforge.exe approve $RunId budget `
  --actor creator --workspace workspace
.\.venv\Scripts\storyforge.exe resume $RunId --workspace workspace
```

在真实供应商价格未配置或无法可靠估算时，不要把估算结果当作最终账单。

## 10. 断点恢复与幂等重试

每个节点都有持久状态和稳定幂等键。若进程崩溃、关机或网络中断：

```powershell
.\.venv\Scripts\storyforge.exe resume $RunId --workspace workspace
```

执行器会把上次中断的 `RUNNING` 节点恢复到可重试状态。已经成功且被接受的节点不会覆盖；
供应商重试沿用原幂等键，避免同一次逻辑请求重复扣费。仍应在真实服务控制台核对异常订单。

## 11. 导入小说与权利记录

当前 CLI 重点覆盖 Harness 运行；小说导入导出可通过 Python API 使用。示例：

```python
from pathlib import Path

from storyforge.domain.story import RightsRecord, RightsScope
from storyforge.novel.importer import ManuscriptImporter

rights = RightsRecord(
    source_title="《我的小说》",
    source_uri=None,
    license="all-rights-reserved",
    scope=RightsScope.OWNED,
    declaration="作者本人原创，允许用于本项目小说、动漫和真人短片制作",
)

manuscript = ManuscriptImporter().import_file(
    Path("我的小说.docx"),
    rights=rights,
)

print(manuscript.title)
print(len(manuscript.chapters))
```

支持 TXT、Markdown 和 DOCX。章节标题支持“第一章”“第十二回”“第3卷”等中文形式。

## 12. Story Bible、记忆与连续性

`StoryBible` 可记录角色、时间线事件、剧情线、关系、知识边界、道具和伏笔。默认记忆后端是
SQLite FTS5 trigram 索引，适合中文子串检索；Cognee 只作为未来可选适配器。

建立检索库：

```python
from pathlib import Path
from storyforge.novel.memory import StoryMemory

memory = StoryMemory(Path("workspace/story-memory.db"))
memory.remember_many([
    ("character", "林澈", "主角，不知道顾南的真实身份", None),
    ("chapter", "第一章 雨夜", "林澈得到月影剑", 1),
])
print(memory.recall("月影剑"))
memory.close()
```

章节契约可配置必须出现和禁止出现的术语，再用 `ContinuityChecker` 做确定性检查。模型审稿不能
替代这些结构化约束。

## 13. 导出小说生产包

```python
from pathlib import Path
from storyforge.novel.exporter import NovelExporter

outputs = NovelExporter().export_bundle(
    manuscript.title,
    manuscript.chapters,
    manuscript.rights,
    Path("exports/novel"),
)
print(outputs)
```

输出包括：

- `manuscript.md`
- `manuscript.docx`
- `manuscript.epub`
- `rights.json`

对外发布前还应执行相似度检查、引用核对和素材来源完整性审查。

## 14. 从章节生成剧本和双视觉时间线

```python
from storyforge.domain.media import VisualMode
from storyforge.media.planner import ScreenplayAdapter, TimelinePlanner

screenplay = ScreenplayAdapter().from_chapters(
    manuscript.title,
    manuscript.chapters[:2],
)

anime = TimelinePlanner().plan(
    screenplay,
    VisualMode.ANIME,
    target_duration_seconds=300,
)

live_action = TimelinePlanner().plan(
    screenplay,
    VisualMode.LIVE_ACTION,
    target_duration_seconds=300,
)
```

动漫模板以关键帧运镜和有限动画为主，精选镜头使用生成视频；真人模板以生成视频为主，部分
镜头可回退到图像运镜。两个时间线默认都是 1920×1080、24 fps。

## 15. 字幕

```python
from pathlib import Path
from storyforge.domain.media import SubtitleCue
from storyforge.media.subtitles import write_srt, write_vtt

cues = [
    SubtitleCue(start_seconds=0, end_seconds=2.5, text="我们终于回来了。"),
]
write_srt(cues, Path("exports/episode.srt"))
write_vtt(cues, Path("exports/episode.vtt"))
```

真实项目可使用 Whisper 做对白识别和字幕校对，但应人工检查人名、专有名词、时间轴和安全区。

## 16. 生成 1080p 验收成片

内置命令生成带音频的 H.264/AAC 测试片，用于验证本机 FFmpeg，不会调用云 API：

```powershell
.\.venv\Scripts\storyforge.exe export `
  exports\acceptance-1080p.mp4 `
  --duration 300
```

`--duration` 范围为 1–900 秒。命令结束后会输出时长和音视频流检查结果。

## 17. HTTP API 示例

启动服务后，在 PowerShell 中创建项目：

```powershell
$Project = Invoke-RestMethod `
  -Method Post `
  -Uri http://127.0.0.1:8765/api/v1/projects `
  -ContentType "application/json" `
  -Body '{"title":"归航者"}'
```

创建运行：

```powershell
$Body = @{
  project_id = $Project.id
  workflow_id = "episode-anime"
  budget_limit = "1000"
} | ConvertTo-Json

$Run = Invoke-RestMethod `
  -Method Post `
  -Uri http://127.0.0.1:8765/api/v1/runs `
  -ContentType "application/json" `
  -Body $Body
```

执行、查询和审批：

```powershell
Invoke-RestMethod -Method Post `
  -Uri "http://127.0.0.1:8765/api/v1/runs/$($Run.id)/execute"

Invoke-RestMethod `
  -Uri "http://127.0.0.1:8765/api/v1/runs/$($Run.id)"

$Approval = @{ node_id = "gate-a"; actor = "creator" } | ConvertTo-Json
Invoke-RestMethod -Method Post `
  -Uri "http://127.0.0.1:8765/api/v1/runs/$($Run.id)/approve" `
  -ContentType "application/json" `
  -Body $Approval
```

SSE 快照端点：

```text
GET /api/v1/runs/{run_id}/events
```

## 18. 供应商配置原则

版本化清单位于 `storyforge.providers.presets`。当前列出 OpenAI-compatible、Anthropic、Gemini、
Ollama、DashScope、fal.ai、可灵、Runway、ComfyUI、CosyVoice、ElevenLabs、OpenAI TTS、
Whisper 和 ACE-Step。

安全规则：

- 通过 `CredentialStore` 写入系统 keyring；
- 不在前端输入框长期保存明文密钥；
- 不把密钥写入 `.env.example`；
- CI 只使用固定响应和故障注入，不调用真实付费服务；
- 临时下载 URL 返回后应立即归档到内容寻址资产库。

DashScope 与 fal 的实现和限制见 [providers.md](providers.md)。

## 19. 内容寻址资产库

```python
from pathlib import Path
from storyforge.artifacts.store import ArtifactStore
from storyforge.domain.models import ArtifactKind

store = ArtifactStore(Path("workspace/assets"))
manifest = store.put_bytes(
    Path("reference.png").read_bytes(),
    ArtifactKind.IMAGE,
    "image/png",
)
print(manifest.sha256, store.resolve(manifest))
```

相同内容只保存一次。`parent_ids` 用于记录上游产物，`GenerationProvenance` 记录供应商、模型、
提示词哈希、参数和输入资产，但不记录凭据。

## 20. 数据库迁移

新环境可执行：

```powershell
$env:STORYFORGE_DATABASE_URL = "sqlite:///workspace/storyforge.db"
.\.venv\Scripts\python.exe -m alembic upgrade head
```

升级前请备份 `workspace/storyforge.db`。不要手工编辑正在运行的 SQLite 文件。

## 21. 开发与测试

```powershell
.\.venv\Scripts\ruff.exe check src tests migrations
.\.venv\Scripts\ruff.exe format --check src tests migrations
.\.venv\Scripts\mypy.exe src/storyforge
.\.venv\Scripts\python.exe -m pytest -q
pnpm web:test
pnpm web:lint
pnpm web:build
```

CI 在 Windows 与 Ubuntu 上运行 Python 和前端验证，并使用 gitleaks 扫描提交历史。

## 22. 常见问题

### `storyforge doctor` 找不到 FFmpeg

重新执行 `bootstrap.ps1`，确认虚拟环境中的 `imageio-ffmpeg` 已安装，并检查安全软件是否隔离了
FFmpeg 二进制文件。

### PowerShell 不允许执行脚本

只为当前窗口临时允许：

```powershell
Set-ExecutionPolicy -Scope Process Bypass
```

不要为了运行本项目永久降低整台机器的安全策略。

### 工作流一直停在 `AWAITING_APPROVAL`

查询运行详情，确认等待的是 `gate-a`、`gate-b`、`gate-c` 还是 `budget`，审批对应节点后再
执行 `resume`。

### 端口 8765 被占用

```powershell
.\start.ps1 -Port 9000
```

### 中文 CLI 显示乱码

先执行：

```powershell
chcp 65001
$env:PYTHONUTF8 = "1"
```

### 能否直接公开仓库

不建议。公开前至少完成：gitleaks、依赖漏洞、许可证、模型权重条款、素材权利、生成来源和
相似度审计，并再次由仓库所有者确认。

## 23. 推荐的首个真实项目验收

1. 准备一段你拥有权利的短篇或两个章节。
2. 配置至少一个文本、图像、视频和语音服务。
3. 动漫与真人模板各生成至少三个真实视频镜头。
4. 其余镜头使用关键帧运镜或有限动画控制预算。
5. 把单集控制在 5–15 分钟、总云预算 ¥300–1000。
6. 完成 Gate A、Gate B、Gate C，不跳过任何一次人工检查。
7. 验证中文字幕、配音、音乐、镜头替换、断点恢复、成本报表与权利清单。
8. 最终导出 1920×1080 H.264/AAC 主片与 SRT/VTT。

完成上述步骤后，再评估是否增加真实供应商模型、9:16 宣传版、口型动画或 Cognee 记忆后端。
