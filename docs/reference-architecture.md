# GitHub 参考项目与实现映射

StoryForge 的设计明确结合了用户收藏与补充调研的 GitHub 项目，但核心代码为独立实现。
许可证不兼容的项目只能处在进程、CLI 或 HTTP 边界之外。

| 参考项目 | StoryForge 中采用的思想 | 实现位置 | 边界 |
| --- | --- | --- | --- |
| harnessNovel / webnovel-writer | 长篇分层规划、章节上下文和连续性记忆 | `storyforge.domain.story`、`storyforge.novel` | GPL-3.0，仅参考/外部导入 |
| OpenMontage | 前期、制作、后期分阶段和人工检查点 | `workflows/*.yaml`、`workflow.executor` | AGPL-3.0，仅外部集成 |
| ViMax / Pixelle-Video / MoneyPrinterTurbo | 镜头任务拆分、供应商替换和批量媒体流水线 | `storyforge.media`、`storyforge.providers` | 不复制代码，逐文件审计后才可复用 |
| Hyperframes | 程序化时间线与动态图形渲染思路 | `ProductionTimeline` 与后期接口 | Apache-2.0，可选 Node 渲染器；首版 FFmpeg 为确定性基线 |
| video-use / Open-Generative-AI | 外部工具调用与多模型工作台 | Provider/CLI 边界 | 可选外部适配器 |
| Cognee | 图记忆增强 | `StoryMemory` 后端接口规划 | 可选；默认 SQLite FTS5 |
| ComfyUI | 本地图像/视频工作流服务器 | `comfyui` ProviderManifest | GPL-3.0，严格 HTTP 隔离 |
| Whisper / CosyVoice / ACE-Step | 字幕、中文配音、音乐能力 | ProviderManifest 与供应商统一协议 | 独立服务或进程 |
| LivePortrait / SadTalker | 可选肖像与口型动画 | 未来外部媒体节点 | 上线及商业使用前复核权重条款 |
| novel-studio / xnovelist | Story Bible 和编辑器信息架构 | 版本化故事数据类型、Web 六区 | 设计参考 |
| story2video / ai-cinema-studio-engine | 故事到镜头、审批与恢复 | 三个 Gate、NodeRun 状态机 | 设计参考 |

所有导入文本和资产必须带 `RightsRecord`。导出生产包包含来源与许可范围清单，开发期仓库
保持私有；任何公开发布都需要重新执行许可证、密钥、依赖和素材权利审计。
