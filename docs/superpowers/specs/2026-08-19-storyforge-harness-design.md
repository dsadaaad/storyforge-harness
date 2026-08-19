# StoryForge Harness Design

## Product

StoryForge Harness is a Windows-first local web studio and CLI. It supports three inputs—an idea, an existing manuscript, or a screenplay—and normalizes them into one story model before producing novels, scripts, storyboards, animation/live-action assets, audio and final video.

## Architecture

The repository is a Python/TypeScript monorepo. FastAPI serves a versioned API and the built React application. SQLite stores durable workflow state and structured story memory. Large artifacts live in a content-addressed local store. YAML workflow specifications invoke typed Python nodes and provider plugins.

The execution engine is idempotent and resumable. Nodes transition through `PENDING`, `READY`, `RUNNING`, `AWAITING_APPROVAL`, `SUCCEEDED`, `FAILED` and `CANCELLED`. Story, visual and rough-cut approvals are mandatory. Budget usage warns at 80% and pauses at 100% until an explicit override is recorded.

## Media strategy

Anime and live-action templates share screenplay, scene, shot, artifact and provenance contracts. Anime favors key frames, limited animation and selected generated-video shots. Live action favors realistic references, higher-value video shots and optional lip sync. Both render through reproducible timelines and FFmpeg.

## Security and licensing

Secrets live in the operating-system keyring. Works, media and provider responses are ignored by Git. Rights records travel with imported and generated artifacts. GPL/AGPL projects stay behind independent process, CLI or HTTP boundaries.

## Acceptance

Mock providers must produce resumable 5–15 minute 1080p outputs for both visual templates without paid credentials. Real-provider smoke tests are manual and run only after the user supplies credentials and approves cost.
