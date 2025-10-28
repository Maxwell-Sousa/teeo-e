from sqlalchemy import Column, Integer, String, Float, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from app.db.base import Base

class Park(Base):
    __tablename__ = "parks"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), index=True, nullable=False)

    # Relacionamento com Cliente
    client_id = Column(Integer, ForeignKey("clients.id"), nullable=False)
    client = relationship("Client")

    # Dados do Parque
    investment_value = Column(Float, nullable=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    is_active = Column(Boolean, default=True)

    # Atributos de Configuração de Alertas
    temp_limit_std = Column(Float, default=80.0)
    temp_limit_crit = Column(Float, default=95.0)
    wind_speed_limit_std = Column(Float, default=20.0)
    wind_speed_limit_crit = Column(Float, default=25.0)
    nacelle_cleaning_interval_months = Column(Integer, default=12)
    blades_cleaning_interval_months = Column(Integer, default=12)
    preventive_maintenance_interval_months = Column(Integer, default=12)
    kwh_value = Column(Float, nullable=True)

    turbines = relationship("Turbine", back_populates="park")