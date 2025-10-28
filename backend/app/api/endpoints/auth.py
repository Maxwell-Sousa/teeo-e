from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.api import dependencies
from app.core import security
from app.services import administrator_service, client_service
from app.services import rate_limit_service
from app.schemas.token import Token

router = APIRouter()

@router.post("/token", response_model=Token, summary="Autentica um usuário (admin ou cliente)")
def login_for_access_token(
    db: Session = Depends(dependencies.get_db),
    form_data: OAuth2PasswordRequestForm = Depends(),
):
    """Autentica um usuário (tenta primeiro como admin, depois como cliente) e retorna um token de acesso JWT."""
    email = form_data.username
    
    # Verificar rate limiting
    is_allowed, rate_limit_message = rate_limit_service.check_rate_limit(email)
    if not is_allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=rate_limit_message,
        )
    
    # Primeiro, tenta autenticar como admin
    admin = administrator_service.authenticate_admin(
        db, email=email, password=form_data.password
    )
    if admin:
        # Login bem-sucedido, resetar rate limit
        rate_limit_service.reset_rate_limit(email)
        access_token = security.create_access_token(subject=admin.email)
        return {
            "access_token": access_token, 
            "token_type": "bearer",
            "first_access": admin.first_access,
            "user_type": "admin"
        }
    
    # Se não for admin, tenta como cliente
    client = client_service.authenticate_client(
        db, email=email, password=form_data.password
    )
    if client:
        # Login bem-sucedido, resetar rate limit
        rate_limit_service.reset_rate_limit(email)
        access_token = security.create_access_token(subject=client.email)
        
        return {
            "access_token": access_token, 
            "token_type": "bearer",
            "first_access": client.first_access,
            "user_type": "client"
        }
    
    # Login falhou (não encontrou nem admin nem cliente)
    # O rate limit foi incrementado no check_rate_limit acima
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="E-mail ou senha incorretos",
        headers={"WWW-Authenticate": "Bearer"},
    )

@router.post("/token/admin", response_model=Token, summary="Autentica um administrador")
def login_admin_for_access_token(
    db: Session = Depends(dependencies.get_db),
    form_data: OAuth2PasswordRequestForm = Depends(),
):
    """Autentica um administrador e retorna um token de acesso JWT."""
    admin = administrator_service.authenticate_admin(
        db, email=form_data.username, password=form_data.password
    )
    if not admin:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="E-mail ou senha incorretos",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = security.create_access_token(subject=admin.email)
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "first_access": admin.first_access
    }

@router.post("/token/client", response_model=Token, summary="Autentica um cliente")
def login_client_for_access_token(
    db: Session = Depends(dependencies.get_db),
    form_data: OAuth2PasswordRequestForm = Depends(),
):
    """Autentica um cliente e retorna um token de acesso JWT."""
    client = client_service.authenticate_client(
        db, email=form_data.username, password=form_data.password
    )
    if not client:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="E-mail ou senha incorretos",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = security.create_access_token(subject=client.email)
    return {
        "access_token": access_token, 
        "token_type": "bearer",
        "first_access": client.first_access
    }