from abc import ABC, abstractmethod
from typing import Any

class BaseRepository(ABC):
    """
    Abstract base repository for async data fetching.
    """
    @abstractmethod
    async def fetch(self, query: str, **kwargs: Any) -> Any:
        """Fetch data asynchronously."""
        pass
