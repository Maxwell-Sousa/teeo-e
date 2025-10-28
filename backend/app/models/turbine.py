from sqlalchemy import Column, Integer, String, Float, ForeignKey, Boolean, Enum, Date
from sqlalchemy.orm import relationship
from app.db.base import Base
from datetime import date
import enum


class SystemType(str, enum.Enum):
    ONGRID = "ongrid"
    OFFGRID = "offgrid"
    HYBRID = "hibrido"


class Turbine(Base):
    __tablename__ = "turbines"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    identifier = Column(String(255), unique=True, index=True, nullable=False)
    model = Column(String(255), nullable=True)
    nominal_power_kw = Column(Float, nullable=True)
    system_type = Column(Enum(SystemType), nullable=False)
    is_active = Column(Boolean, default=True)

    # --- Campos de Manutenção ---
    last_nacelle_cleaning_date = Column(Date, nullable=True)
    last_blades_cleaning_date = Column(Date, nullable=True)
    last_preventive_maintenance_date = Column(Date, nullable=True)

    # Relacionamento com Parque Eólico
    park_id = Column(Integer, ForeignKey("parks.id"))
    park = relationship("Park", back_populates="turbines")
