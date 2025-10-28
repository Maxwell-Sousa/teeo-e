"""
Service para gerenciar códigos de reset de senha.
Gera códigos de 6 caracteres alfanuméricos (letras maiúsculas e números).
"""
import secrets
from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from app.models.client_password_reset import ClientPasswordReset
from app.models.client import Client
from fastapi import HTTPException


def generate_reset_code() -> str:
    """
    Gera um código alfanumérico de 6 caracteres.
    Usa letras maiúsculas (A-Z) e números (0-9).
    """
    # Caracteres permitidos: A-Z e 0-9
    alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
    return ''.join(secrets.choice(alphabet) for _ in range(6))


def create_password_reset_code(db: Session, email: str) -> str:
    """
    Cria um código de reset de senha para o cliente.
    
    Args:
        db: Sessão do banco de dados
        email: Email do cliente
        
    Returns:
        O código gerado (string de 6 caracteres)
        
    Raises:
        HTTPException: Se o cliente não for encontrado
    """
    # Buscar o cliente
    client = db.query(Client).filter(Client.email == email).first()
    if not client:
        # Por segurança, sempre retornamos sucesso mesmo se não existir
        return None
    
    # Invalidar códigos anteriores não usados
    db.query(ClientPasswordReset).filter(
        ClientPasswordReset.email == email,
        ClientPasswordReset.used == False
    ).update({"used": True})
    db.commit()
    
    # Gerar novo código
    code = generate_reset_code()
    
    # Criar registro no banco
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=3)
    
    reset_record = ClientPasswordReset(
        code=code,
        email=email,
        expires_at=expires_at,
        client_id=client.id
    )
    
    db.add(reset_record)
    db.commit()
    db.refresh(reset_record)
    
    return code


def verify_reset_code(db: Session, code: str) -> str:
    """
    Verifica se um código de reset é válido e retorna o email associado.
    
    Args:
        db: Sessão do banco de dados
        code: Código a ser verificado
        
    Returns:
        Email do cliente se o código for válido
        
    Raises:
        HTTPException: Se o código for inválido, expirado ou já foi usado
    """
    # Buscar o registro do código
    reset_record = db.query(ClientPasswordReset).filter(
        ClientPasswordReset.code == code
    ).first()
    
    if not reset_record:
        raise HTTPException(
            status_code=400,
            detail="Código de verificação inválido."
        )
    
    # Verificar se já foi usado
    if reset_record.used == True:
        raise HTTPException(
            status_code=400,
            detail="Este código já foi utilizado. Solicite um novo código."
        )
    
    # Verificar se expirou - garantir que ambos os datetime tenham timezone
    current_time = datetime.now(timezone.utc)
    # Se expires_at não tem timezone, adicionar timezone UTC
    if reset_record.expires_at.tzinfo is None:
        expires_at_aware = reset_record.expires_at.replace(tzinfo=timezone.utc)
    else:
        expires_at_aware = reset_record.expires_at
    
    if current_time > expires_at_aware:
        raise HTTPException(
            status_code=400,
            detail="Código expirou. Solicite um novo código."
        )
    
    return reset_record.email


def mark_code_as_used(db: Session, code: str) -> None:
    """
    Marca um código como usado.
    
    Args:
        db: Sessão do banco de dados
        code: Código a ser marcado como usado
    """
    reset_record = db.query(ClientPasswordReset).filter(
        ClientPasswordReset.code == code
    ).first()
    
    if reset_record:
        reset_record.used = True
        db.commit()

