from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from app.exceptions import ConfigurationError


DEFAULT_SCORE_WEIGHTS = {
    "like_count": 1.0,
    "collect_count": 1.5,
    "comment_count": 1.2,
    "share_count": 1.0,
}


def _parse_bool(value: str | None, default: bool) -> bool:
    if value is None:
        return default
    normalized = value.strip().lower()
    if normalized in {"1", "true", "yes", "on"}:
        return True
    if normalized in {"0", "false", "no", "off"}:
        return False
    raise ConfigurationError(f"Invalid boolean value: {value}")


def _parse_int(value: str | None, default: int) -> int:
    if value is None or value == "":
        return default
    try:
        return int(value)
    except ValueError as exc:
        raise ConfigurationError(f"Invalid integer value: {value}") from exc


def _parse_float(value: str | None, default: float) -> float:
    if value is None or value == "":
        return default
    try:
        return float(value)
    except ValueError as exc:
        raise ConfigurationError(f"Invalid float value: {value}") from exc


@dataclass(slots=True)
class Settings:
    adapter_name: str = "mock"
    output_dir: Path = Path("output")
    default_limit: int = 20
    default_top_n: int = 5
    score_weights: dict[str, float] = field(
        default_factory=lambda: DEFAULT_SCORE_WEIGHTS.copy()
    )
    enable_time_decay: bool = False
    time_decay_half_life_hours: float = 72.0
    min_request_interval_seconds: float = 0.0
    mediacrawler_project_dir: str | None = None
    mediacrawler_entrypoint: str | None = None

    def __post_init__(self) -> None:
        self.output_dir = Path(self.output_dir)
        if self.default_limit <= 0:
            raise ConfigurationError("default_limit must be positive")
        if self.default_top_n <= 0:
            raise ConfigurationError("default_top_n must be positive")
        if self.time_decay_half_life_hours <= 0:
            raise ConfigurationError("time_decay_half_life_hours must be positive")
        missing_keys = set(DEFAULT_SCORE_WEIGHTS) - set(self.score_weights)
        if missing_keys:
            raise ConfigurationError(
                f"score_weights missing required keys: {sorted(missing_keys)}"
            )

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            adapter_name=os.getenv("XHS_ADAPTER", "mock").strip().lower(),
            output_dir=Path(os.getenv("XHS_OUTPUT_DIR", "output")),
            default_limit=_parse_int(os.getenv("XHS_DEFAULT_LIMIT"), 20),
            default_top_n=_parse_int(os.getenv("XHS_DEFAULT_TOP_N"), 5),
            score_weights={
                "like_count": _parse_float(os.getenv("XHS_WEIGHT_LIKE"), 1.0),
                "collect_count": _parse_float(
                    os.getenv("XHS_WEIGHT_COLLECT"), 1.5
                ),
                "comment_count": _parse_float(os.getenv("XHS_WEIGHT_COMMENT"), 1.2),
                "share_count": _parse_float(os.getenv("XHS_WEIGHT_SHARE"), 1.0),
            },
            enable_time_decay=_parse_bool(
                os.getenv("XHS_ENABLE_TIME_DECAY"), default=False
            ),
            time_decay_half_life_hours=_parse_float(
                os.getenv("XHS_TIME_DECAY_HALF_LIFE_HOURS"), 72.0
            ),
            min_request_interval_seconds=_parse_float(
                os.getenv("XHS_MIN_REQUEST_INTERVAL_SECONDS"), 0.0
            ),
            mediacrawler_project_dir=os.getenv("MEDIACRAWLER_PROJECT_DIR") or None,
            mediacrawler_entrypoint=os.getenv("MEDIACRAWLER_ENTRYPOINT") or None,
        )


def load_settings() -> Settings:
    return Settings.from_env()
