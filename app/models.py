from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass(slots=True)
class RawNote:
    note_id: str
    title: str
    author: str
    url: str
    published_at: datetime | None = None
    like_count: int | None = None
    collect_count: int | None = None
    comment_count: int | None = None
    share_count: int | None = None
    tags: list[str] = field(default_factory=list)
    summary: str = ""
    source: str = "mock"
    raw_payload: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class ScoredNote:
    note_id: str
    title: str
    author: str
    url: str
    published_at: datetime | None
    like_count: int
    collect_count: int
    comment_count: int
    share_count: int
    tags: list[str]
    summary: str
    source: str
    base_score: float
    decay_factor: float
    hot_score: float


@dataclass(slots=True)
class TagSummary:
    tag: str
    count: int


@dataclass(slots=True)
class AnalysisSummary:
    keyword: str
    collected_count: int
    analyzed_count: int
    top_n: int
    average_hot_score: float
    score_weights: dict[str, float]
    time_decay_enabled: bool
    time_decay_half_life_hours: float


@dataclass(slots=True)
class AnalysisResult:
    summary: AnalysisSummary
    top_notes: list[ScoredNote]
    tag_stats: list[TagSummary]
