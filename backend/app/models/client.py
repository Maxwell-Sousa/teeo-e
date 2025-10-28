from sqlalchemy import Column, String, Integer, Enum, Boolean
from app.db.base import Base
from enum import Enum as PyEnum

class ClientStatus(str, PyEnum):
    PENDING = "Pending"
    ACTIVE = "Ativo"
    INACTIVE = "Inativo"

class Client(Base):
    __tablename__ = "clients"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=True)  # Pode ser nulo até o cliente definir
    phone = Column(String(50), nullable=True)
    address = Column(String(255), nullable=True)
    status = Column(Enum(ClientStatus), default=ClientStatus.PENDING)
    first_access = Column(Boolean, default=True)  # Indica se é o primeiro acesso e precisa trocar senha