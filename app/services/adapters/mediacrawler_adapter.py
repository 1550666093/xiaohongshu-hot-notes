from __future__ import annotations

from app.config import Settings
from app.exceptions import AdapterUnavailableError
from app.models import RawNote
from app.services.adapters.base import BaseAdapter


class MediaCrawlerAdapter(BaseAdapter):
    name = "mediacrawler"

    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def search_notes(self, keyword: str, limit: int) -> list[RawNote]:
        # TODO: integrate with MediaCrawler
        # TODO: map MediaCrawler output to RawNote
        raise AdapterUnavailableError(
            "MediaCrawlerAdapter is only a placeholder in this project. "
            "Configure a real MediaCrawler integration in this adapter before using it."
        )
