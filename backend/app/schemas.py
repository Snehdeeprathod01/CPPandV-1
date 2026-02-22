"""Pydantic schemas for request/response validation."""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class CrimeCategory(str, Enum):
    THEFT = "theft"
    ASSAULT = "assault"
    BURGLARY = "burglary"
    VANDALISM = "vandalism"
    ROBBERY = "robbery"
    FRAUD = "fraud"
    DRUG_OFFENSE = "drug_offense"
    HOMICIDE = "homicide"
    OTHER = "other"


class CrimeStatus(str, Enum):
    REPORTED = "reported"
    INVESTIGATING = "investigating"
    RESOLVED = "resolved"


class GeoPoint(BaseModel):
    type: str = "Point"
    coordinates: List[float] = Field(
        ..., description="[longitude, latitude]", min_length=2, max_length=2
    )


class GeoPolygon(BaseModel):
    type: str = "Polygon"
    coordinates: List[List[List[float]]]


class WeatherConditions(BaseModel):
    temperature: Optional[float] = None
    humidity: Optional[float] = None
    precipitation: Optional[float] = None


# ─── Crime Schemas ───────────────────────────────────────────────────

class CrimeCreate(BaseModel):
    category: CrimeCategory
    description: Optional[str] = ""
    longitude: float = Field(..., ge=-180, le=180)
    latitude: float = Field(..., ge=-90, le=90)
    address: Optional[str] = ""
    sector: str = "Sector-1"
    severity: int = Field(default=3, ge=1, le=5)
    timestamp: Optional[datetime] = None


class CrimeResponse(BaseModel):
    id: str
    crime_id: str
    category: str
    description: str
    location: GeoPoint
    address: str
    sector: str
    timestamp: datetime
    hour_of_day: int
    day_of_week: int
    severity: int
    status: str


class CrimeFilter(BaseModel):
    category: Optional[CrimeCategory] = None
    sector: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    severity_min: Optional[int] = None
    severity_max: Optional[int] = None
    # Geo query params
    longitude: Optional[float] = None
    latitude: Optional[float] = None
    radius_km: Optional[float] = 5.0


# ─── Prediction Schemas ─────────────────────────────────────────────

class PredictionRequest(BaseModel):
    hours_ahead: int = Field(default=24, ge=1, le=72)
    grid_resolution: float = Field(
        default=0.01,
        description="Grid cell size in degrees (~1.1km at equator)",
    )


class PredictionResponse(BaseModel):
    grid_id: str
    center: GeoPoint
    boundary: GeoPolygon
    risk_score: float
    predicted_category: str
    crime_count_predicted: int
    confidence: float
    valid_from: datetime
    valid_until: datetime


# ─── Analytics Schemas ───────────────────────────────────────────────

class TrendDataPoint(BaseModel):
    date: str
    count: int


class CategoryCount(BaseModel):
    category: str
    count: int


class HourlyCount(BaseModel):
    hour: int
    count: int


class SectorStats(BaseModel):
    sector: str
    total_crimes: int
    avg_severity: float
    top_category: str


class AnalyticsResponse(BaseModel):
    total_crimes: int
    crimes_last_24h: int
    crimes_last_7d: int
    avg_severity: float
    trend_data: List[TrendDataPoint]
    category_distribution: List[CategoryCount]
    hourly_distribution: List[HourlyCount]
    sector_stats: List[SectorStats]
    high_risk_sectors: List[str]


# ─── Chatbot Schemas ────────────────────────────────────────────────

class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    message: str
    conversation_history: Optional[List[ChatMessage]] = []


class ChatResponse(BaseModel):
    reply: str
    context_used: Optional[dict] = None
    suggestions: Optional[List[str]] = None


# ─── Stats Overview ─────────────────────────────────────────────────

class DashboardStats(BaseModel):
    total_crimes: int
    active_predictions: int
    high_risk_zones: int
    avg_risk_score: float
    top_crime_type: str
    trend_direction: str  # "up", "down", "stable"
    trend_percentage: float
