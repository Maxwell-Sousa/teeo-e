from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base import Base


class ClientPasswordReset(Base):
    """Modelo para armazenar códigos de reset de senha de clientes."""
    __tablename__ = "client_password_resets"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(6), nullable=False, unique=True)  # Código de 6 caracteres
    email = Column(String(255), nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)  # created_at + 3 minutos
    used = Column(Boolean, default=False, nullable=False)  # False = não usado, True = usado
    
    # Relacionamento com o Cliente
    client_id = Column(Integer, ForeignKey("clients.id"), nullable=False)
    client = relationship("Client")

