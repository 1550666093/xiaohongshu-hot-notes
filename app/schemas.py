from __future__ import annotations

from dataclasses import dataclass

from app.config import DEFAULT_SCORE_WEIGHTS
from app.exceptions import ConfigurationError


@dataclass(slots=True)
class HotNotesRequest:
    keyword: str
    limit: int = 20
    top_n: int = 5
    adapter: str | None = None
    score_weights: dict[str, float] | None = None
    apply_time_decay: bool | None = None

    def __post_init__(self) -> None:
        self.keyword = self.keyword.strip()
        if not self.keyword:
            raise ConfigurationError("keyword must not be empty")
        if self.limit <= 0:
            raise ConfigurationError("limit must be positive")
        if self.top_n <= 0:
            raise ConfigurationError("top_n must be positive")
        if self.score_weights is not None:
            missing_keys = set(DEFAULT_SCORE_WEIGHTS) - set(self.score_weights)
            if missing_keys:
                raise ConfigurationError(
                    f"score_weights missing required keys: {sorted(missing_keys)}"
                )


@dataclass(slots=True)
class HotNotesResponse:
    keyword: str
    adapter: str
    collected_count: int
    top_n: int
    json_path: str
    markdown_path: str
    json_payload: dict
    markdown_report: str
