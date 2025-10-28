from pydantic import BaseModel
from datetime import datetime
from app.models.alert import AlertType, AlertSeverity

class AlertBase(BaseModel):
    message: str
    alert_type: AlertType
    severity: AlertSeverity
    turbine_id: int

class AlertRead(AlertBase):
    id: int
    created_at: datetime
    is_acknowledged: bool

    class Config:
        from_attributes = True