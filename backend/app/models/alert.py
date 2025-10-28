import enum
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base import Base


class AlertType(str, enum.Enum):
    CLEANING = "limpeza"
    PREVENTIVE_MAINTENANCE = "manutencao_preventiva"
    HIGH_WIND_SPEED = "alta_velocidade_vento"
    HIGH_TEMPERATURE = "alta_temperatura"
    BRAKING = "frenagem"


class AlertSeverity(str, enum.Enum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    message = Column(String(255), nullable=False)
    alert_type = Column(Enum(AlertType), nullable=False)
    severity = Column(Enum(AlertSeverity), nullable=False, default=AlertSeverity.INFO)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    is_acknowledged = Column(Boolean, default=False)

    turbine_id = Column(Integer, ForeignKey("turbines.id"), nullable=False)
    turbine = relationship("Turbine")
