from __future__ import annotations

from app.config import Settings
from app.exceptions import AdapterUnavailableError, CollectionError, ConfigurationError
from app.models import RawNote
from app.services.adapters.base import BaseAdapter
from app.services.adapters.mediacrawler_adapter import MediaCrawlerAdapter
from app.services.adapters.mock_adapter import MockAdapter
from app.utils.logging import get_logger
from app.utils.rate_limit import RateLimiter
from app.utils.retry import retry


class NoteCollectorService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.logger = get_logger(__name__)
        self.rate_limiter = RateLimiter(settings.min_request_interval_seconds)

    def _build_adapter(self, adapter_name: str | None = None) -> BaseAdapter:
        name = (adapter_name or self.settings.adapter_name).strip().lower()
        if name == "mock":
            return MockAdapter()
        if name == "mediacrawler":
            return MediaCrawlerAdapter(self.settings)
        raise ConfigurationError(f"Unsupported adapter: {name}")

    @retry((CollectionError,), max_attempts=2, delay_seconds=0.0)
    def _search(self, adapter: BaseAdapter, keyword: str, limit: int) -> list[RawNote]:
        try:
            return adapter.search_notes(keyword=keyword, limit=limit)
        except AdapterUnavailableError:
            raise
        except CollectionError:
            raise
        except Exception as exc:
            raise CollectionError(
                f"Failed to collect notes from adapter '{adapter.name}': {exc}"
            ) from exc

    def collect(self, keyword: str, limit: int, adapter_name: str | None = None) -> tuple[str, list[RawNote]]:
        adapter = self._build_adapter(adapter_name)
        self.logger.info("Collecting notes with adapter=%s keyword=%s limit=%s", adapter.name, keyword, limit)
        self.rate_limiter.acquire()
        notes = self._search(adapter=adapter, keyword=keyword, limit=limit)
        self.logger.info("Collected %s notes", len(notes))
        return adapter.name, notes
