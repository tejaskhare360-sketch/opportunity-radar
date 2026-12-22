"""HTTP response and request models."""
from pydantic import BaseModel, ConfigDict


class OpportunityResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    organizer: str
    link: str
    source: str
    date_found: str
    saved: bool
    opportunity_type: str | None
    attendance_mode: str | None
    location: str | None
    deadline: str | None


class SavedUpdate(BaseModel):
    saved: bool


class JobResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    status: str
    sources: list[str]
    created_at: str
    started_at: str | None
    finished_at: str | None
    error: str | None
    found_count: int
    new_count: int
