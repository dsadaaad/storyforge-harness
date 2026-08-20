# StoryForge Harness

StoryForge Harness 是一个 Windows 本地优先、可恢复、可审计的 AI 叙事制作工作室。它把灵感、长篇小说、剧本、分镜、动漫/真人镜头、配音、音乐、字幕和成片组织成同一条版本化工作流。

> 当前状态：`v0.1.0` 开发中。开发仓库应保持私有，完成许可证、密钥和素材权利审计后再决定是否公开。

## 核心原则

- 本地优先：项目、正文、资产和运行记录默认保存在用户机器。
- 可恢复：每个工作流节点都有持久状态、幂等键和产物血缘。
- 人在回路：故事剧本、视觉分镜、粗剪成片必须分别审批。
- 模型可替换：文本、图像、视频、语音和音乐使用统一供应商协议。
- 预算可控：80% 提醒，100% 暂停，超额需要人工批准。
- 权利清晰：每份外部素材都记录来源、许可证和允许用途。

## 当前可用

Windows 11（无需 Docker）：

```powershell
.\bootstrap.ps1
.\start.ps1
```

浏览器打开 `http://127.0.0.1:8765`。开发模式可分别运行 `storyforge serve` 与
`pnpm web:dev`；无云密钥时三个内置 Mock 工作流也能走通全部人工闸门。

CLI：

```text
storyforge doctor
storyforge init
storyforge serve
storyforge run
storyforge resume
storyforge approve
storyforge export
```

HTTP API 固定在 `/api/v1`，OpenAPI 文档位于 `/docs`，运行进度通过 SSE 暴露。
详细架构与 GitHub 参考项目映射见
[docs/reference-architecture.md](docs/reference-architecture.md)，供应商状态见
[docs/providers.md](docs/providers.md)。从安装到完整单集制作的操作步骤见
[中文使用手册](docs/USAGE.zh-CN.md)。

## v0.1.0 已实现边界

- SQLite 持久运行、节点状态机、稳定幂等键、崩溃恢复、80% 预算提醒与 100% 审批暂停。
- SHA-256 内容寻址资产库、版本化工作流、三个人工闸门和动漫/真人双时间线。
- TXT/Markdown/DOCX 导入、中文章节识别、Story Bible 数据类型、FTS5 记忆、连续性检查，
  以及 Markdown/DOCX/EPUB/权利清单导出。
- FFmpeg 1080p H.264/AAC 合成、SRT/VTT 与媒体检查；Web 六区工作台由 FastAPI 托管。
- DashScope 与 fal.ai 异步任务适配器完成离线契约测试；其余供应商以版本化清单和隔离边界
  注册，启用真实调用前仍需填入对应服务参数并执行手动冒烟测试。

## 安全提示

不要把 API 密钥、GitHub 令牌、未公开小说或生成媒体提交到 Git。密钥将保存在操作系统 keyring 中，作品资产位于被 Git 忽略的本地工作区。

English summary: [README.en.md](README.en.md)

## 许可证

核心代码采用 [Apache License 2.0](LICENSE)。GPL/AGPL 项目只能通过独立进程、CLI 或 HTTP 边界连接，不能复制进核心代码。
