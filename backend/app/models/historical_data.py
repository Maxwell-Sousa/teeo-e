from sqlalchemy import Column, Integer, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base import Base

class HistoricalData(Base):
    __tablename__ = "historical_data"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Dados dos sensores
    wind_speed_ms = Column(Float, nullable=True)  # Velocidade do Vento (m/s)
    temperature_c = Column(Float, nullable=True) # Temperatura (Celsius)

    # Dados de energia
    power_generated_kw = Column(Float, nullable=True) # Energia Gerada (kW)
    power_injected_kw = Column(Float, nullable=True)  # Energia Injetada na rede (kW)
    power_stored_kw = Column(Float, nullable=True)   # Energia para armazenamento (kW)
    power_consumed_kw = Column(Float, nullable=True)  # Energia para consumo direto (kW)

    # Relacionamento com a Turbina
    turbine_id = Column(Integer, ForeignKey("turbines.id"), nullable=False)
    turbine = relationship("Turbine")