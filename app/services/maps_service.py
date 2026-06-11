import httpx
import re
from typing import List
from app.models.route import RouteOption, RouteStep
from app.config import get_settings

ORS_BASE_URL = "https://api.openrouteservice.org/v2/directions"


async def fetch_routes(
    origin: str,
    destination: str,
    mode: str = "transit",
) -> List[RouteOption]:
    """Fetch up to 3 alternative routes from OpenRouteService API."""
    settings = get_settings()
    api_key = settings.ors_api_key

    if not api_key:
        raise ValueError("ORS API key is not configured. Set ORS_API_KEY in .env")

    # ORS requires coordinates as [longitude, latitude]
    origin_coords = await geocode(origin, api_key)
    dest_coords = await geocode(destination, api_key)

    # ORS profile mapping
    profile = _map_mode(mode)

    url = f"{ORS_BASE_URL}/{profile}"

    headers = {
        "Authorization": api_key,
        "Content-Type": "application/json",
    }

    body = {
        "coordinates": [origin_coords, dest_coords],
        "alternative_routes": {
            "target_count": 3,
            "weight_factor": 1.6,
        },
        "instructions": True,
        "language": "en",
        "units": "m",
    }

    async with httpx.AsyncClient(timeout=20.0) as client:
        response = await client.post(url, json=body, headers=headers)
        if response.status_code != 200:
            error = response.json()
            msg = error.get("error", {})
            if isinstance(msg, dict):
                msg = msg.get("message", str(error))
            raise ValueError(f"ORS API error: {msg}")
        data = response.json()

    routes = data.get("routes", [])
    if not routes:
        return []

    parsed: List[RouteOption] = []

    for idx, route in enumerate(routes[:3]):
        summary = route.get("summary", {})
        segments = route.get("segments", [])

        # Duration and distance
        duration_seconds = summary.get("duration", 0)
        duration_minutes = round(duration_seconds / 60, 1)
        distance_meters = summary.get("distance", 0)

        # Steps from all segments
        route_steps: List[RouteStep] = []
        walking_meters = 0.0

        for segment in segments:
            for step in segment.get("steps", []):
                instruction = step.get("instruction", "")
                step_distance = step.get("distance", 0)
                step_duration = step.get("duration", 0)
                step_type = step.get("type", 0)

                # For walking/cycling all steps are walking
                walking_meters += step_distance

                route_steps.append(RouteStep(
                    instruction=instruction,
                    distance=_format_distance(step_distance),
                    duration=_format_duration(step_duration),
                    travel_mode="WALKING",
                ))

        # ORS public-transport doesn't have transfers in free tier
        # We estimate based on waypoints/segments
        transfers = max(0, len(segments) - 1)

        distance_text = _format_distance(distance_meters)
        walking_text = _format_distance(walking_meters)
        duration_text = _format_duration(duration_seconds)

        parsed.append(RouteOption(
            route_index=idx + 1,
            summary=f"Route {idx + 1} — {distance_text}",
            duration_minutes=duration_minutes,
            duration_text=duration_text,
            distance_text=distance_text,
            steps_count=len(route_steps),
            transfers_count=transfers,
            walking_distance_meters=walking_meters,
            walking_distance_text=walking_text,
            departure_time=None,
            arrival_time=None,
            polyline=route.get("geometry"),
            steps=route_steps,
        ))

    return parsed


async def geocode(place: str, api_key: str) -> List[float]:
    """Convert a place name or address to [lon, lat] coordinates."""
    url = "https://api.openrouteservice.org/geocode/search"
    params = {
        "api_key": api_key,
        "text": place,
        "size": 1,
    }
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(url, params=params)
        response.raise_for_status()
        data = response.json()

    features = data.get("features", [])
    if not features:
        raise ValueError(f"Could not geocode location: '{place}'. Try a more specific address.")

    coords = features[0]["geometry"]["coordinates"]  # [lon, lat]
    return coords


def _map_mode(mode: str) -> str:
    """Map transport mode to ORS profile."""
    mapping = {
        "transit": "foot-walking",   # ORS free tier doesn't have public transit
        "walking": "foot-walking",
        "driving": "driving-car",
        "bicycling": "cycling-regular",
    }
    return mapping.get(mode, "foot-walking")


def _format_distance(meters: float) -> str:
    if meters >= 1000:
        return f"{meters / 1000:.1f} km"
    return f"{int(meters)} m"


def _format_duration(seconds: float) -> str:
    minutes = int(seconds // 60)
    if minutes >= 60:
        hours = minutes // 60
        mins = minutes % 60
        return f"{hours}h {mins}min" if mins else f"{hours}h"
    return f"{minutes} min"


def _strip_html(text: str) -> str:
    clean = re.sub(r"<[^>]+>", " ", text)
    clean = re.sub(r"\s+", " ", clean).strip()
    return clean