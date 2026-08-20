# 供应商适配状态

所有供应商共享 `healthcheck / estimate / submit / poll / cancel` 协议，运行节点保存稳定幂等键。
密钥由系统 keyring（Windows Credential Manager）保存，不写入 SQLite、日志、Git 或导出包。

## v0.1.0

- `mock`：文本、图像、视频、语音、音乐的确定性离线实现，用于 CI 和完整流程演练。
- `dashscope`：按官方异步任务机制实现提交、`task_id` 轮询、取消与临时结果 URL 提取。
- `fal`：按 queue API 实现模型路由、`request_id` 状态/结果轮询、取消与重启 URL 重建。
- OpenAI-compatible、Anthropic、Gemini、Ollama、可灵、Runway、ComfyUI、CosyVoice、
  ElevenLabs、OpenAI TTS、Whisper 和 ACE-Step：已有版本化能力清单与安全凭据边界；具体模型、
  价格和区域参数必须在启用前配置并执行手动真实服务冒烟测试。

DashScope 参考其官方的异步图像/视频接口说明：
<https://help.aliyun.com/en/model-studio/first-call-to-image-and-video-api>。
fal 视频队列参考：<https://fal.ai/docs/examples/video-generation/generate-videos-from-image>。

价格不硬编码为“永远正确”的常量。实际启用时应把供应商价格快照写入运行记录，并在提交前
调用 `estimate`；达到预算 80% 时提醒，预计达到 100% 时硬暂停，只有人工批准可继续。
