from __future__ import annotations

import math
from collections import Counter
from datetime import datetime, timezone

from app.config import Settings
from app.exceptions import AnalysisError
from app.models import AnalysisResult, AnalysisSummary, RawNote, ScoredNote, TagSummary
from app.schemas import HotNotesRequest
from app.utils.logging import get_logger


class NoteAnalyzerService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.logger = get_logger(__name__)

    def analyze(self, request: HotNotesRequest, notes: list[RawNote]) -> AnalysisResult:
        if not notes:
            raise AnalysisError("No notes available for analysis")

        score_weights = request.score_weights or self.settings.score_weights
        apply_time_decay = (
            request.apply_time_decay
            if request.apply_time_decay is not None
            else self.settings.enable_time_decay
        )

        scored_notes = [
            self._score_note(
                note=note,
                score_weights=score_weights,
                apply_time_decay=apply_time_decay,
            )
            for note in notes
        ]
        scored_notes.sort(
            key=lambda item: (
                item.hot_score,
                item.collect_count,
                item.comment_count,
                item.like_count,
            ),
            reverse=True,
        )
        top_notes = scored_notes[: min(request.top_n, len(scored_notes))]
        tag_counter = Counter(tag for note in top_notes for tag in note.tags)
        tag_stats = [
            TagSummary(tag=tag, count=count)
            for tag, count in tag_counter.most_common()
        ]
        average_hot_score = sum(note.hot_score for note in scored_notes) / len(scored_notes)
        summary = AnalysisSummary(
            keyword=request.keyword,
            collected_count=len(notes),
            analyzed_count=len(scored_notes),
            top_n=len(top_notes),
            average_hot_score=round(average_hot_score, 2),
            score_weights=score_weights.copy(),
            time_decay_enabled=apply_time_decay,
            time_decay_half_life_hours=self.settings.time_decay_half_life_hours,
        )
        self.logger.info(
            "Analyzed %s notes and selected top %s",
            len(scored_notes),
            len(top_notes),
        )
        return AnalysisResult(summary=summary, top_notes=top_notes, tag_stats=tag_stats)

    def _score_note(
        self,
        note: RawNote,
        score_weights: dict[str, float],
        apply_time_decay: bool,
    ) -> ScoredNote:
        like_count = self._normalize_metric(note.like_count)
        collect_count = self._normalize_metric(note.collect_count)
        comment_count = self._normalize_metric(note.comment_count)
        share_count = self._normalize_metric(note.share_count)
        base_score = (
            like_count * score_weights["like_count"]
            + collect_count * score_weights["collect_count"]
            + comment_count * score_weights["comment_count"]
            + share_count * score_weights["share_count"]
        )
        decay_factor = 1.0
        if apply_time_decay and note.published_at is not None:
            decay_factor = self._calculate_decay_factor(note.published_at)
        hot_score = round(base_score * decay_factor, 2)
        return ScoredNote(
            note_id=note.note_id,
            title=note.title.strip(),
            author=note.author.strip(),
            url=note.url.strip(),
            published_at=note.published_at,
            like_count=like_count,
            collect_count=collect_count,
            comment_count=comment_count,
            share_count=share_count,
            tags=self._normalize_tags(note.tags),
            summary=note.summary.strip(),
            source=note.source,
            base_score=round(base_score, 2),
            decay_factor=round(decay_factor, 4),
            hot_score=hot_score,
        )

    def _normalize_metric(self, value: int | None) -> int:
        if value is None:
            return 0
        try:
            return max(0, int(value))
        except (TypeError, ValueError) as exc:
            raise AnalysisError(f"Invalid metric value: {value}") from exc

    def _normalize_tags(self, tags: list[str]) -> list[str]:
        normalized = []
        for tag in tags:
            cleaned = tag.strip().lstrip("#")
            if cleaned and cleaned not in normalized:
                normalized.append(cleaned)
        return normalized

    def _calculate_decay_factor(self, published_at: datetime) -> float:
        timestamp = published_at.astimezone(timezone.utc)
        now = datetime.now(timezone.utc)
        age_hours = max(0.0, (now - timestamp).total_seconds() / 3600)
        return math.pow(0.5, age_hours / self.settings.time_decay_half_life_hours)
