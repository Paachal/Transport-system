from fastapi import APIRouter, HTTPException, Query
from app.models.route import RouteRequest, RouteResponse, Preference, TransportMode
from app.services.maps_service import fetch_routes
from app.services.ai_service import score_and_rank_routes

router = APIRouter(prefix="/routes", tags=["routes"])


@router.post("", response_model=RouteResponse, summary="Get ranked transit routes")
async def get_routes(request: RouteRequest):
    """
    Fetch up to 3 routes and return them AI-ranked by preference:

    - **fastest** — minimizes total travel time (70% weight)
    - **least_transfers** — minimizes connections (70% weight)
    - **least_walking** — minimizes walking distance (70% weight)
    - **balanced** — equal weight across all three factors
    """
    try:
        routes = await fetch_routes(
            origin=request.origin,
            destination=request.destination,
            mode=request.mode.value,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Failed to fetch routes: {str(e)}")

    if not routes:
        raise HTTPException(
            status_code=404,
            detail="No routes found between the given origin and destination."
        )

    ranked = score_and_rank_routes(routes, request.preference.value)

    return RouteResponse(
        origin=request.origin,
        destination=request.destination,
        preference=request.preference.value,
        routes=ranked,
        total_routes=len(ranked),
    )


@router.get("/test", summary="Quick browser test")
async def test_routes(
    origin: str = Query(default="London Bridge, London"),
    destination: str = Query(default="Trafalgar Square, London"),
    preference: Preference = Query(default=Preference.fastest),
):
    """GET endpoint for quick browser/Swagger testing."""
    request = RouteRequest(
        origin=origin,
        destination=destination,
        mode=TransportMode.transit,
        preference=preference,
    )
    return await get_routes(request)