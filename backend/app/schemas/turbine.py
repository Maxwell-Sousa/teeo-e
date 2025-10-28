from pydantic import BaseModel
from typing import Optional
from datetime import date, datetime
from app.models.turbine import SystemType


class TurbineBase(BaseModel):
    name: str
    identifier: str
    model: Optional[str] = None
    nominal_power_kw: Optional[float] = None
    system_type: SystemType


class TurbineCreate(TurbineBase):
    park_id: int
    last_nacelle_cleaning_date: Optional[date] = None
    last_blades_cleaning_date: Optional[date] = None
    last_preventive_maintenance_date: Optional[date] = None


class TurbineUpdate(BaseModel):
    name: Optional[str] = None
    model: Optional[str] = None
    nominal_power_kw: Optional[float] = None
    is_active: Optional[bool] = None


class TurbineForecastData(BaseModel):
    timestamp: datetime
    predicted_power_kw: Optional[float] = None


class TurbineTelemetryData(BaseModel):
    temperature_c: Optional[float] = None
    wind_speed_ms: Optional[float] = None
    power_generated_kw: Optional[float] = None


class TurbineRead(TurbineBase):
    id: int
    park_id: int
    is_active: bool
    last_nacelle_cleaning_date: Optional[date] = None
    last_blades_cleaning_date: Optional[date] = None
    last_preventive_maintenance_date: Optional[date] = None

    class Config:
        from_attributes = True


class TurbineReadSimple(BaseModel):
    id: int
    name: str
    is_active: bool
    model: Optional[str] = None

    class Config:
        from_attributes = True
