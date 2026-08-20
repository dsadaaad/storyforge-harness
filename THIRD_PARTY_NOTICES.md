# Third-party project boundaries

This file records design references and intended integration boundaries. It is not a declaration that every listed project is bundled.

| Project | License observed during planning | Intended boundary |
| --- | --- | --- |
| XTmingyue/harnessNovel | GPL-3.0 | Optional external CLI/import adapter |
| lingfengQAQ/webnovel-writer | GPL-3.0 | Design reference or external adapter |
| calesthio/OpenMontage | AGPL-3.0 | Design reference or external service |
| Comfy-Org/ComfyUI | GPL-3.0 | Optional HTTP service |
| HKUDS/ViMax | MIT | Design reference; code reuse only after file-level review |
| ATH-MaaS/Pixelle-Video | Apache-2.0 | Design reference; adapter patterns |
| harry0703/MoneyPrinterTurbo | MIT | Design reference; adapter patterns |
| heygen-com/hyperframes | Apache-2.0 | Optional renderer dependency |
| browser-use/video-use | MIT | Optional external CLI adapter |
| topoteretes/cognee | Apache-2.0 | Optional memory provider |
| openai/whisper | MIT | Optional transcription provider |
| QwenAudio/CosyVoice | Apache-2.0 | Optional speech provider |
| KlingAIResearch/LivePortrait | MIT observed during planning | Optional external portrait service; audit weights separately |
| OpenTalker/SadTalker | Apache-2.0 observed during planning | Optional external lip-sync service; audit models separately |
| Xiaoyangy/novel-studio | Reference only | Data-structure reference; no copied code |
| giapnguyen74/xnovelist | Reference only | Workflow reference; no copied code |
| approximatelylinear/story2video | Reference only | Story-to-shot design reference; no copied code |
| poptechstudio/ai-cinema-studio-engine | Reference only | Human-gate and recovery design reference; no copied code |

Before public release, regenerate this inventory from locked dependencies and review model-weight and hosted-service terms separately from source-code licenses.
