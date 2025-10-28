from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, field_validator
import re

from app.api import dependencies
from app.api.dependencies import get_db, get_current_admin
from app.models.administrator import Administrator
from app.schemas.administrator import AdminCreate, AdminRead
from app.services import administrator_service
from app.core import security

router = APIRouter()

class ChangePasswordRequest(BaseModel):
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

@router.post(
    "/",
    response_model=AdminRead,
    status_code=status.HTTP_201_CREATED,
    summary="Cria um novo administrador",
    dependencies=[Depends(dependencies.get_current_admin)] # Protege a rota
)
def create_admin(
        admin_in: AdminCreate,
        db: Session = Depends(get_db)
):
    """
Cria um novo administrador no sistema.

**Acesso:** Requer autenticação de um administrador já existente.
    """
    db_admin = administrator_service.get_admin_by_email(db, email=admin_in.email)
    if db_admin:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Um administrador com este e-mail já existe."
        )

    return administrator_service.create_administrator(db=db, admin=admin_in)

@router.put(
    "/change-password",
    response_model=AdminRead,
    summary="Altera a senha do administrador autenticado"
)
def change_password(
    password_data: ChangePasswordRequest,
    current_admin: Administrator = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Altera a senha do administrador autenticado.
    Após alterar a senha, marca first_access como False.
    """
    # Atualiza a senha
    current_admin.hashed_password = security.hash_password(password_data.new_password)
    # Marca que já não é mais primeiro acesso
    current_admin.first_access = False
    
    db.commit()
    db.refresh(current_admin)
    
    return current_admin