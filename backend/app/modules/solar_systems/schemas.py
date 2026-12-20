from datetime import datetime
from zoneinfo import ZoneInfo

from pydantic import BaseModel, ConfigDict, Field, field_validator


def _check_timezone(v: str) -> str:
    try:
        ZoneInfo(v)
    except Exception:
        raise ValueError("Unknown timezone, use an IANA name such as Asia/Karachi")
    return v


class SolarSystemCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")          # unknown fields (e.g. user_id) are rejected

    name: str = Field(min_length=1, max_length=100)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    altitude_m: float | None = Field(default=None, ge=-500, le=9000)
    timezone: str = Field(max_length=64)
    dc_capacity_kw: float = Field(gt=0, le=10000)
    tilt_deg: float = Field(ge=0, le=90)
    azimuth_deg: float = Field(ge=0, le=360)           # 180 = facing south
    panel_count: int | None = Field(default=None, ge=1, le=100000)

    _tz = field_validator("timezone")(_check_timezone)


class SolarSystemUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(default=None, min_length=1, max_length=100)
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    altitude_m: float | None = Field(default=None, ge=-500, le=9000)
    timezone: str | None = Field(default=None, max_length=64)
    dc_capacity_kw: float | None = Field(default=None, gt=0, le=10000)
    tilt_deg: float | None = Field(default=None, ge=0, le=90)
    azimuth_deg: float | None = Field(default=None, ge=0, le=360)
    panel_count: int | None = Field(default=None, ge=1, le=100000)

    @field_validator("timezone")
    @classmethod
    def _tz(cls, v):
        return v if v is None else _check_timezone(v)


class SolarSystemPublic(BaseModel):
    id: str
    name: str
    latitude: float
    longitude: float
    altitude_m: float | None = None
    timezone: str
    dc_capacity_kw: float
    tilt_deg: float
    azimuth_deg: float
    panel_count: int | None = None
    created_at: datetime
    updated_at: datetime


def to_public(doc: dict) -> SolarSystemPublic:
    return SolarSystemPublic(id=str(doc["_id"]), **{k: doc.get(k) for k in (
        "name", "latitude", "longitude", "altitude_m", "timezone", "dc_capacity_kw",
        "tilt_deg", "azimuth_deg", "panel_count", "created_at", "updated_at")})
