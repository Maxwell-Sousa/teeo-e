# app/schemas/client.py
from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional
import re
from app.models.client import ClientStatus # Importamos nosso Enum

# Campos que o Admin envia para criar um cliente
class ClientCreate(BaseModel):
    email: EmailStr
    full_name: str
    phone: Optional[str] = None
    address: Optional[str] = None

# Campos que a API retorna ao mostrar um cliente
class ClientRead(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    phone: Optional[str] = None
    address: Optional[str] = None
    status: ClientStatus

    class Config:
        from_attributes = True

class ClientUpdate(BaseModel):
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    status: Optional[ClientStatus] = None

class ClientSetPassword(BaseModel):
    token: str
    new_password: str

    @field_validator('new_password')
    @classmethod
    def validate_password(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError('A senha deve conter no mínimo 8 caracteres')
        if not re.search(r'[a-zA-Z]', v):
            raise ValueError('A senha deve incluir pelo menos uma letra')
        if not re.search(r'\d', v):
            raise ValueError('A senha deve incluir pelo menos um número')
        if not re.search(r'[!@#$%^&*()_+\-=\[\]{};\'":\\|,.<>\/?~`]', v):
            raise ValueError('A senha deve incluir pelo menos um caractere especial')
        return v

class EmailVerificationResponse(BaseModel):
    message: str
    set_password_token: str
    client_data: ClientRead

class ForgotPasswordRequest(BaseModel):
    email: EmailStr

class VerifyResetCodeRequest(BaseModel):
    code: str  # Código de 6 caracteres

class ResetPasswordWithCodeRequest(BaseModel):
    code: str  # Código de 6 caracteres
    new_password: str

    @field_validator('new_password')
    @classmethod
    def validate_password(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError('A senha deve conter no mínimo 8 caracteres')
        if not re.search(r'[a-zA-Z]', v):
            raise ValueError('A senha deve incluir pelo menos uma letra')
        if not re.search(r'\d', v):
            raise ValueError('A senha deve incluir pelo menos um número')
        if not re.search(r'[!@#$%^&*()_+\-=\[\]{};\'":\\|,.<>\/?~`]', v):
            raise ValueError('A senha deve incluir pelo menos um caractere especial')
        return v