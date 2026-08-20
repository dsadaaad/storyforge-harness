from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, Field, model_validator


class VisualMode(StrEnum):
    ANIME = "anime"
    LIVE_ACTION = "live-action"


class Shot(BaseModel):
    id: str
    sequence: int = Field(ge=1)
    prompt: str
    dialogue: str = ""
    duration_seconds: float = Field(default=6, gt=0)


class Scene(BaseModel):
    id: str
    sequence: int = Field(ge=1)
    title: str
    summary: str
    shots: list[Shot] = Field(min_length=1)


class Screenplay(BaseModel):
    schema_version: str = "1.0"
    title: str
    scenes: list[Scene] = Field(min_length=1)


class TimelineClip(BaseModel):
    id: str
    shot_id: str
    start_seconds: float = Field(ge=0)
    duration_seconds: float = Field(gt=0)
    treatment: str
    prompt: str


class ProductionTimeline(BaseModel):
    schema_version: str = "1.0"
    mode: VisualMode
    width: int = Field(default=1920, gt=0)
    height: int = Field(default=1080, gt=0)
    fps: int = Field(default=24, gt=0)
    clips: list[TimelineClip] = Field(min_length=1)


class SubtitleCue(BaseModel):
    start_seconds: float = Field(ge=0)
    end_seconds: float = Field(gt=0)
    text: str = Field(min_length=1)

    @model_validator(mode="after")
    def validate_range(self) -> SubtitleCue:
        if self.end_seconds <= self.start_seconds:
            raise ValueError("subtitle end must be after start")
        return self


class MediaInspection(BaseModel):
    duration_seconds: float = Field(ge=0)
    has_video: bool
    has_audio: bool
