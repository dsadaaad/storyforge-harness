from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, Field


class RightsScope(StrEnum):
    OWNED = "owned"
    LICENSED = "licensed"
    PUBLIC_DOMAIN = "public-domain"


class RightsRecord(BaseModel):
    schema_version: str = "1.0"
    source_title: str = Field(min_length=1)
    source_uri: str | None = None
    license: str = Field(min_length=1)
    scope: RightsScope
    declaration: str = Field(min_length=1)


class Character(BaseModel):
    id: str
    name: str
    role: str = ""
    description: str = ""
    knowledge: list[str] = Field(default_factory=list)


class TimelineEvent(BaseModel):
    id: str
    sequence: int = Field(ge=0)
    description: str
    participants: list[str] = Field(default_factory=list)


class PlotThread(BaseModel):
    id: str
    title: str
    status: str = "open"
    introduced_in_chapter: int = Field(ge=1)
    resolved_in_chapter: int | None = Field(default=None, ge=1)


class StoryBible(BaseModel):
    schema_version: str = "1.0"
    title: str
    premise: str
    world_rules: list[str] = Field(default_factory=list)
    characters: list[Character] = Field(default_factory=list)
    timeline: list[TimelineEvent] = Field(default_factory=list)
    plot_threads: list[PlotThread] = Field(default_factory=list)


class ChapterContract(BaseModel):
    schema_version: str = "1.0"
    chapter: int = Field(ge=1)
    title: str
    pov_character: str
    required_terms: list[str] = Field(default_factory=list)
    forbidden_terms: list[str] = Field(default_factory=list)


class ManuscriptChapter(BaseModel):
    schema_version: str = "1.0"
    ordinal: int = Field(ge=1)
    title: str
    content: str


class Manuscript(BaseModel):
    schema_version: str = "1.0"
    title: str
    chapters: list[ManuscriptChapter]
    rights: RightsRecord


class ContinuityIssue(BaseModel):
    code: str
    message: str
    term: str
    chapter: int
