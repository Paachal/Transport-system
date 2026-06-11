from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum


class TransportMode(str, Enum):
    transit = "transit"
    walking = "walking"
    driving = "driving"
    bicycling = "bicycling"


class Preference(str, Enum):
    fastest = "fastest"
    least_transfers = "least_transfers"
    least_walking = "least_walking"
    balanced = "balanced"


class RouteRequest(BaseModel):
    origin: str = Field(..., description="Starting location (address or lat,lng)")
    destination: str = Field(..., description="Destination (address or lat,lng)")
    mode: TransportMode = Field(default=TransportMode.transit)
    preference: Preference = Field(default=Preference.fastest)

    class Config:
        json_schema_extra = {
            "example": {
                "origin": "London Bridge, London",
                "destination": "Trafalgar Square, London",
                "mode": "transit",
                "preference": "fastest"
            }
        }


class RouteStep(BaseModel):
    instruction: str
    distance: str
    duration: str
    travel_mode: str


class RouteOption(BaseModel):
    route_index: int
    summary: str
    duration_minutes: float
    duration_text: str
    distance_text: str
    steps_count: int
    transfers_count: int
    walking_distance_meters: float
    walking_distance_text: str
    departure_time: Optional[str] = None
    arrival_time: Optional[str] = None
    polyline: Optional[str] = None
    steps: List[RouteStep] = []
    score: Optional[float] = None
    confidence: Optional[float] = None
    recommended: bool = False
    reason: Optional[str] = None


class RouteResponse(BaseModel):
    origin: str
    destination: str
    preference: str
    routes: List[RouteOption]
    total_routes: int