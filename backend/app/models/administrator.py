from sqlalchemy import Column, String, Integer, Boolean
from app.db.base import Base

class Administrator(Base):
    __tablename__ = 'administrators'

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    first_access = Column(Boolean, default=True)  # Indica se é o primeiro acesso e precisa trocar senha