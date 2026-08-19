# StoryForge Harness

StoryForge Harness 是一个 Windows 本地优先、可恢复、可审计的 AI 叙事制作工作室。它把灵感、长篇小说、剧本、分镜、动漫/真人镜头、配音、音乐、字幕和成片组织成同一条版本化工作流。

> 当前状态：`v0.1.0` 开发中。开发仓库保持私有，完成许可证、密钥和素材权利审计后再决定是否公开。

## 核心原则

- 本地优先：项目、正文、资产和运行记录默认保存在用户机器。
- 可恢复：每个工作流节点都有持久状态、幂等键和产物血缘。
- 人在回路：故事剧本、视觉分镜、粗剪成片必须分别审批。
- 模型可替换：文本、图像、视频、语音和音乐使用统一供应商协议。
- 预算可控：80% 提醒，100% 暂停，超额需要人工批准。
- 权利清晰：每份外部素材都记录来源、许可证和允许用途。

## 计划中的命令

```text
storyforge doctor
storyforge init
storyforge serve
storyforge run
storyforge resume
storyforge approve
storyforge export
```

## 安全提示

不要把 API 密钥、GitHub 令牌、未公开小说或生成媒体提交到 Git。密钥将保存在操作系统 keyring 中，作品资产位于被 Git 忽略的本地工作区。

English summary: [README.en.md](README.en.md)

## 许可证

核心代码计划采用 [Apache License 2.0](LICENSE)。GPL/AGPL 项目只能通过独立进程、CLI 或 HTTP 边界连接，不能复制进核心代码。
