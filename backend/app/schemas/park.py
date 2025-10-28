from pydantic import BaseModel
from typing import Optional, List
from .turbine import TurbineReadSimple

class ParkBase(BaseModel):
    name: str
    latitude: float
    longitude: float
    investment_value: Optional[float] = None
    kwh_value: Optional[float] = None
    nacelle_cleaning_interval_months: int = 12
    blades_cleaning_interval_months: int = 12
    preventive_maintenance_interval_months: int = 12

class ParkCreate(ParkBase):
    client_id: int

class ParkUpdate(BaseModel):
    name: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    is_active: Optional[bool] = None

class ParkRead(ParkBase):
    id: int
    client_id: int
    is_active: bool

    class Config:
        from_attributes = True

class ParkReadWithTurbines(ParkRead):
    turbines: List[TurbineReadSimple] = []