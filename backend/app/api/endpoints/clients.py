from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel, field_validator
import re

from app.api import dependencies
from app.services import client_service, administrator_service
from app.schemas.client import ClientCreate, ClientRead, ClientUpdate, ClientSetPassword, EmailVerificationResponse, ForgotPasswordRequest, VerifyResetCodeRequest, ResetPasswordWithCodeRequest
from app.models.administrator import Administrator
from app.models.client import Client
from app.core import security

router = APIRouter()
public_router = APIRouter()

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

@router.post("/", response_model=ClientRead, status_code=201, summary="Cria um novo Cliente")
def create_new_client(
    *,
    db: Session = Depends(dependencies.get_db),
    client_in: ClientCreate,
    current_admin: Administrator = Depends(dependencies.get_current_admin)
):
    """Cria um novo cliente no sistema (requer autenticação de Admin)."""
    return client_service.create_client(db=db, client=client_in)

# --- Rota pública de verificação
@public_router.get("/verify-email", response_model=EmailVerificationResponse, summary="Verifica o e-mail de um novo Cliente")
def verify_client_email(
        token: str,
        db: Session = Depends(dependencies.get_db)
):
    """
    Recebe um token de verificação, ativa a conta e retorna um token
    para a definição da senha inicial.
    """
    # Ativa o cliente como antes
    client = client_service.activate_client(db=db, token=token)

    # Gera o novo token para definir a senha
    set_password_token = security.generate_set_password_token(email=client.email)

    # Retorna a nova resposta estruturada
    return {
        "message": "E-mail verificado com sucesso. Use o token para definir sua senha.",
        "set_password_token": set_password_token,
        "client_data": client
    }

@public_router.post("/set-password/", response_model=ClientRead, summary="Define a senha inicial do Cliente")
def set_client_password(
    *,
    db: Session = Depends(dependencies.get_db),
    password_in: ClientSetPassword
):
    """
    Recebe um token de 'set_password' e uma nova senha para
    finalizar o registro do cliente.
    """
    return client_service.set_initial_password(db=db, password_data=password_in)

@public_router.post("/forgot-password/", status_code=200, summary="Inicia o fluxo de 'Esqueci minha senha'")
def forgot_client_password(
    *,
    db: Session = Depends(dependencies.get_db),
    request_body: ForgotPasswordRequest
):
    """
    Recebe um e-mail e verifica se existe como cliente.
    Se existir como cliente, envia código de reset de senha.
    Se for admin ou não existir, retorna erro.
    """
    email = request_body.email
    
    # Verificar se o email é de admin
    admin = administrator_service.get_admin_by_email(db, email)
    if admin:
        raise HTTPException(
            status_code=404,
            detail="E-mail não cadastrado no sistema."
        )
    
    # Verificar se é cliente
    client = client_service.get_client_by_email(db, email)
    if not client:
        raise HTTPException(
            status_code=404,
            detail="E-mail não cadastrado no sistema."
        )
    
    # Se é cliente, enviar código de reset
    client_service.request_password_reset(db=db, email=email)
    return {"message": "Código de redefinição de senha enviado para seu e-mail."}

@public_router.post("/reset-password/", response_model=ClientRead, summary="Redefine a senha do Cliente")
def reset_client_password(
    *,
    db: Session = Depends(dependencies.get_db),
    password_in: ClientSetPassword
):
    """
    Recebe um token de 'password_reset' e uma nova senha para
    redefinir a senha do cliente.
    """
    client = client_service.reset_password(
        db=db, token=password_in.token, new_password=password_in.new_password
    )
    return client

@public_router.post("/verify-reset-code/", status_code=200, summary="Verifica o código de reset de senha")
def verify_reset_code(
    *,
    db: Session = Depends(dependencies.get_db),
    request_body: VerifyResetCodeRequest
):
    """
    Verifica se o código de 6 caracteres é válido.
    Retorna email do cliente se válido.
    """
    from app.services import password_reset_service
    
    try:
        email = password_reset_service.verify_reset_code(db, request_body.code)
        return {"valid": True, "email": email}
    except HTTPException as e:
        return {"valid": False, "error": e.detail}

@public_router.post("/reset-password-with-code/", response_model=ClientRead, summary="Redefine senha usando código de 6 dígitos")
def reset_password_with_code(
    *,
    db: Session = Depends(dependencies.get_db),
    request_body: ResetPasswordWithCodeRequest
):
    """
    Redefine a senha usando o código de 6 caracteres.
    """
    from app.services import password_reset_service
    from app.models.client import Client
    
    # Verificar código
    email = password_reset_service.verify_reset_code(db, request_body.code)
    
    # Buscar cliente
    client = client_service.get_client_by_email(db, email)
    if not client:
        raise HTTPException(status_code=404, detail="Cliente não encontrado.")
    
    # Atualizar senha
    client.hashed_password = security.hash_password(request_body.new_password)
    db.commit()
    db.refresh(client)
    
    # Marcar código como usado
    password_reset_service.mark_code_as_used(db, request_body.code)
    
    return client

@router.get(
    "/me",
    response_model=ClientRead,
    summary="Obtém os dados do cliente logado"
)
def read_current_client(
    current_client: Client = Depends(dependencies.get_current_client)
):
    """
    Retorna os dados do cliente atualmente autenticado.
    (Requer autenticação de Cliente).
    """
    return current_client

@router.put(
    "/change-password",
    response_model=ClientRead,
    summary="Altera a senha do cliente autenticado"
)
def change_client_password(
    password_data: ChangePasswordRequest,
    current_client: Client = Depends(dependencies.get_current_client),
    db: Session = Depends(dependencies.get_db)
):
    """
    Altera a senha do cliente autenticado.
    Após alterar a senha, marca first_access como False.
    """
    # Atualiza a senha
    current_client.hashed_password = security.hash_password(password_data.new_password)
    # Marca que já não é mais primeiro acesso
    current_client.first_access = False
    
    db.commit()
    db.refresh(current_client)
    
    return current_client

@router.get("/", response_model=List[ClientRead], summary="Lista todos os Clientes")
def read_clients(
    db: Session = Depends(dependencies.get_db),
    skip: int = 0,
    limit: int = 100,
    current_admin: Administrator = Depends(dependencies.get_current_admin)
):
    """Retorna uma lista de clientes (requer autenticação de Admin)."""
    return client_service.get_clients(db, skip=skip, limit=limit)

@router.get("/{client_id}", response_model=ClientRead, summary="Obtém um Cliente por ID")
def read_client_by_id(
    client_id: int,
    db: Session = Depends(dependencies.get_db),
    current_admin: Administrator = Depends(dependencies.get_current_admin)
):
    """Obtém os detalhes de um cliente específico (requer autenticação de Admin)."""
    db_client = client_service.get_client_by_id(db, client_id=client_id)
    if not db_client:
        raise HTTPException(status_code=404, detail="Cliente não encontrado.")
    return db_client

@router.put("/{client_id}", response_model=ClientRead, summary="Atualiza um Cliente")
def update_existing_client(
    client_id: int,
    *,
    db: Session = Depends(dependencies.get_db),
    client_in: ClientUpdate,
    current_admin: Administrator = Depends(dependencies.get_current_admin)
):
    """Atualiza os dados de um cliente (requer autenticação de Admin)."""
    db_client = client_service.get_client_by_id(db, client_id=client_id)
    if not db_client:
        raise HTTPException(status_code=404, detail="Cliente não encontrado.")
    return client_service.update_client(db=db, db_client=db_client, client_in=client_in)

@router.delete("/{client_id}", response_model=ClientRead, summary="Deleta um Cliente")
def delete_existing_client(
    client_id: int,
    *,
    db: Session = Depends(dependencies.get_db),
    current_admin: Administrator = Depends(dependencies.get_current_admin)
):
    """Deleta um cliente do sistema (requer autenticação de Admin)."""
    return client_service.delete_client(db=db, client_id=client_id)