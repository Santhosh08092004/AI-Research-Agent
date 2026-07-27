from pydantic import BaseModel, Field

class WikipediaSearchRequest(BaseModel):
    query: str = Field(..., description="Topic or key term to look up on Wikipedia.")
    limit: int = Field(default=3, ge=1, le=10, description="Max article summaries to return.")

class DuckDuckGoSearchRequest(BaseModel):
    query: str = Field(..., description="Search query string for live web research.")
    count: int = Field(default=5, ge=1, le=20, description="Number of results to retrieve.")
