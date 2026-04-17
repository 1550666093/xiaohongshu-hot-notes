from __future__ import annotations

from abc import ABC, abstractmethod

from app.models import RawNote


class BaseAdapter(ABC):
    name = "base"

    @abstractmethod
    def search_notes(self, keyword: str, limit: int) -> list[RawNote]:
        raise NotImplementedError
