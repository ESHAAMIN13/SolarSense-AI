from datetime import date

from pydantic import BaseModel


class HourlyPoint(BaseModel):
    hour_local: str
    ghi_w_m2: float
    ac_power_kw: float


class EstimateInputs(BaseModel):
    cloud_cover_pct: float
    temp_air_c: float
    wind_ms: float
    soiling_loss_pct: float
    system_losses_pct: float


class EstimateResponse(BaseModel):
    system_id: str
    date: date
    model_version: str
    is_estimate: bool = True
    measured: bool = False
    calibrated: bool = False
    inputs: EstimateInputs
    daily_energy_kwh: float
    peak_power_kw: float
    energy_if_clean_kwh: float
    estimated_dust_loss_kwh: float
    hourly: list[HourlyPoint]
    assumptions: list[str]
    limitations: list[str]
