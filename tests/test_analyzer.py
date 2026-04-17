from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from app.config import Settings
from app.models import RawNote
from app.schemas import HotNotesRequest
from app.services.analyzer import NoteAnalyzerService


def test_analyzer_calculates_score_and_sorts_notes() -> None:
    settings = Settings(enable_time_decay=False)
    analyzer = NoteAnalyzerService(settings)
    request = HotNotesRequest(keyword="防晒", limit=3, top_n=2)
    now = datetime.now(timezone.utc)
    notes = [
        RawNote(
            note_id="note-low",
            title="普通内容",
            author="A",
            url="https://example.com/1",
            published_at=now - timedelta(hours=5),
            like_count=100,
            collect_count=50,
            comment_count=10,
            share_count=5,
            tags=["防晒", "普通"],
        ),
        RawNote(
            note_id="note-high",
            title="高收藏爆款",
            author="B",
            url="https://example.com/2",
            published_at=now - timedelta(hours=3),
            like_count=80,
            collect_count=100,
            comment_count=20,
            share_count=0,
            tags=["防晒", "收藏高"],
        ),
        RawNote(
            note_id="note-missing",
            title="缺失字段内容",
            author="C",
            url="https://example.com/3",
            published_at=now - timedelta(hours=1),
            like_count=None,
            collect_count=None,
            comment_count=5,
            share_count=None,
            tags=["防晒"],
        ),
    ]

    result = analyzer.analyze(request=request, notes=notes)

    assert result.top_notes[0].note_id == "note-high"
    assert result.top_notes[0].hot_score == 254.0
    assert result.top_notes[1].note_id == "note-low"
    assert result.top_notes[-1].hot_score >= result.top_notes[-1].base_score
    missing_note = next(
        item for item in analyzer.analyze(request=HotNotesRequest(keyword="防晒", limit=3, top_n=3), notes=notes).top_notes if item.note_id == "note-missing"
    )
    assert missing_note.like_count == 0
    assert missing_note.collect_count == 0


def test_analyzer_applies_time_decay_when_enabled() -> None:
    settings = Settings(enable_time_decay=True, time_decay_half_life_hours=24)
    analyzer = NoteAnalyzerService(settings)
    request = HotNotesRequest(
        keyword="露营",
        limit=2,
        top_n=2,
        apply_time_decay=True,
    )
    now = datetime.now(timezone.utc)
    notes = [
        RawNote(
            note_id="recent",
            title="新内容",
            author="A",
            url="https://example.com/recent",
            published_at=now,
            like_count=100,
            collect_count=0,
            comment_count=0,
            share_count=0,
            tags=["露营"],
        ),
        RawNote(
            note_id="old",
            title="旧内容",
            author="B",
            url="https://example.com/old",
            published_at=now - timedelta(hours=48),
            like_count=100,
            collect_count=0,
            comment_count=0,
            share_count=0,
            tags=["露营"],
        ),
    ]

    result = analyzer.analyze(request=request, notes=notes)
    recent_note = next(item for item in result.top_notes if item.note_id == "recent")
    old_note = next(item for item in result.top_notes if item.note_id == "old")

    assert recent_note.hot_score > old_note.hot_score
    assert old_note.decay_factor == pytest.approx(0.25, rel=0.08)
