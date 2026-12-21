from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Sky = Literal["sunny", "partly", "cloudy"]
PanelState = Literal["clean", "dusty", "unknown"]


class ReadingIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    actual_kwh: float = Field(ge=0, le=100000)
    sky: Sky
    panel_state: PanelState = "unknown"
    temp_air_c: float | None = Field(default=None, ge=-40, le=60)     # typical daytime air temperature, optional
    notes: str | None = Field(default=None, max_length=300)


class ReadingOut(BaseModel):
    date: str
    actual_kwh: float
    sky: Sky
    panel_state: PanelState
    temp_air_c: float | None = None
    notes: str | None = None
    created_at: datetime
    updated_at: datetime


def to_public(doc: dict) -> ReadingOut:
    return ReadingOut(**{k: doc.get(k) for k in (
        "date", "actual_kwh", "sky", "panel_state", "temp_air_c", "notes", "created_at", "updated_at")})


class CalibrationResponse(BaseModel):
    system_id: str
    status: Literal["not_enough_data", "low_confidence", "ok"]
    readings_total: int
    sunny_days_used: int
    min_sunny_days_required: int
    good_confidence_days: int
    factor: float | None = None                  # actual energy / ideal estimate on sunny days (1.0 = no losses at all)
    implied_system_loss_pct: float | None = None
    ratio_min: float | None = None
    ratio_max: float | None = None
    readings_vary_a_lot: bool = False
    clean_sunny_days: int
    dusty_sunny_days: int
    measured_dust_loss_pct: float | None = None
    assumptions: list[str]
    limitations: list[str]
