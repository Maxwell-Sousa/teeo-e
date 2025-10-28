from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class HistoricalDataBase(BaseModel):
    wind_speed_ms: Optional[float] = None
    temperature_c: Optional[float] = None
    power_generated_kw: Optional[float] = None
    power_injected_kw: Optional[float] = None
    power_stored_kw: Optional[float] = None
    power_consumed_kw: Optional[float] = None

class HistoricalDataCreate(HistoricalDataBase):
    turbine_id: int

class HistoricalDataRead(HistoricalDataBase):
    id: int
    timestamp: datetime
    turbine_id: int

    class Config:
        from_attributes = True