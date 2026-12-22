from datetime import date

from fastapi import APIRouter, HTTPException, Query, Request

from backend.app.schemas import OpportunityResponse, SavedUpdate

router = APIRouter(prefix="/api/opportunities", tags=["opportunities"])


@router.get("", response_model=list[OpportunityResponse])
def list_opportunities(request: Request, source: str | None = None, saved: bool | None = None,
                       search: str | None = None, opportunity_type: str | None = None,
                       attendance_mode: str | None = None, location: str | None = None,
                       deadline_from: date | None = None, deadline_to: date | None = None,
                       limit: int = Query(50, ge=1, le=200),
                       offset: int = Query(0, ge=0)):
    if deadline_from and deadline_to and deadline_from > deadline_to:
        raise HTTPException(422, "deadline_from must be on or before deadline_to")
    return request.app.state.storage.list_opportunities(
        source=source, saved=saved, search=search, opportunity_type=opportunity_type,
        attendance_mode=attendance_mode, location=location, deadline_from=deadline_from,
        deadline_to=deadline_to, limit=limit, offset=offset
    )


@router.get("/{opportunity_id}", response_model=OpportunityResponse)
def get_opportunity(opportunity_id: str, request: Request):
    item = request.app.state.storage.get_opportunity(opportunity_id)
    if item is None:
        raise HTTPException(404, "Opportunity not found")
    return item


@router.patch("/{opportunity_id}", response_model=OpportunityResponse)
def update_saved(opportunity_id: str, body: SavedUpdate, request: Request):
    item = request.app.state.storage.set_saved(opportunity_id, body.saved)
    if item is None:
        raise HTTPException(404, "Opportunity not found")
    return item
