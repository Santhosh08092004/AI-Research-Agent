from dataclasses import dataclass, field
from typing import List, Optional

@dataclass(slots=True, frozen=True)
class SearchItem:
    """
    Clean, lightweight domain model for a single research search result.
    Slots enabled for memory minimization.
    """
    title: str
    snippet: str
    url: Optional[str] = None

@dataclass(slots=True, frozen=True)
class SearchResult:
    """
    Clean domain result model.
    """
    query: str
    source: str
    items: List[SearchItem] = field(default_factory=list)
