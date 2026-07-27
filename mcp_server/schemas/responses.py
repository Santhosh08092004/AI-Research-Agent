from typing import Any, List, Optional, Dict
from pydantic import BaseModel, Field, model_serializer

class ToolItemPayload(BaseModel):
    title: str
    snippet: str
    url: Optional[str] = None

    @model_serializer
    def serialize_model(self) -> Dict[str, Any]:
        """Strip nulls and unneeded empty attributes to minimize JSON payload size."""
        d = {"title": self.title, "snippet": self.snippet}
        if self.url:
            d["url"] = self.url
        return d

class CompactToolResponse(BaseModel):
    ok: bool
    result: Optional[Any] = None
    error: Optional[str] = None

    @model_serializer
    def serialize_model(self) -> Dict[str, Any]:
        """Compact serialization adhering strictly to performance guidelines."""
        d: Dict[str, Any] = {"ok": self.ok}
        if self.ok and self.result is not None:
            d["result"] = self.result
        elif not self.ok and self.error:
            d["error"] = self.error
        return d
