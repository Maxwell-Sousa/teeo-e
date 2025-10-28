from datetime import datetime, timedelta
from typing import Any, Union

from jose import jwt, JWTError
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordBearer

import hashlib
import bcrypt

from app.core.config import settings

# --- Constantes ---
ALGORITHM = settings.ALGORITHM
SECRET_KEY = settings.SECRET_KEY

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token/admin", auto_error=False)

def hash_password(password: str) -> str:
    """Aplica hash a uma senha usando um processo de duas etapas (SHA-256 -> bcrypt).

    Args:
        password: A senha em texto puro a ser hasheada.

    Returns:
        A string contendo o hash da senha, pronto para ser salvo no banco.
    """
    # Primeiro, hash com SHA-256 para garantir tamanho fixo e evitar o limite de 72 bytes do bcrypt
    sha_hash = hashlib.sha256(password.encode('utf-8')).hexdigest()
    # Converte para bytes e hasheia com bcrypt
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(sha_hash.encode('utf-8'), salt)
    return hashed.decode('utf-8')


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifica se uma senha em texto puro corresponde a um hash existente.

    Args:
        plain_password: A senha em texto puro fornecida pelo usuário.
        hashed_password: O hash da senha salvo no banco de dados.

    Returns:
        True se a senha corresponder ao hash, False caso contrário.
    """
    # Aplica o mesmo processo de hash de duas etapas na senha fornecida
    sha_hash = hashlib.sha256(plain_password.encode('utf-8')).hexdigest()
    # Compara o resultado com o hash salvo usando a função segura do bcrypt
    return bcrypt.checkpw(sha_hash.encode('utf-8'), hashed_password.encode('utf-8'))


def create_access_token(subject: Union[str, Any], expires_delta: timedelta = None) -> str:
    """Cria um novo token de acesso JWT.

    Args:
        subject: O assunto (identificador) do token, geralmente o e-mail ou ID do usuário.
        expires_delta: O tempo de vida opcional para o token. Se não for fornecido,
                     usa o padrão definido nas configurações.

    Returns:
        O token de acesso JWT como uma string codificada.
    """
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode = {"exp": expire, "sub": str(subject)}
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def generate_verification_token(email: str) -> str:
    """Cria um token de verificação de e-mail JWT.

    Args:
        email: O e-mail do usuário para ser incluído no token.

    Returns:
        O token JWT codificado para verificação de e-mail.
    """
    expires_delta = timedelta(minutes=30)  # Token válido por 30 minutos
    expire = datetime.utcnow() + expires_delta
    to_encode = {"exp": expire, "sub": email, "scope": "email_verification"}
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token_and_get_email(token: str, expected_scope: str) -> str | None:
    """
    Verifica um token JWT para um escopo específico e retorna o e-mail.

    Args:
        token: O token JWT a ser verificado.
        expected_scope: O 'scope' (propósito) esperado para o token.

    Returns:
        O e-mail do usuário se o token for válido e o scope corresponder.
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("scope") == expected_scope:
            email: str | None = payload.get("sub")
            return email
        return None
    except JWTError:
        return None

def generate_set_password_token(email: str) -> str:
    """Gera um token para a definição de senha.

    Args:
        email: O e-mail do cliente para ser incluído no token.

    Returns:
        O token JWT codificado, válido para um curto período.
    """
    expires_delta = timedelta(minutes=15)  # Token válido por 15 minutos
    expire = datetime.utcnow() + expires_delta
    to_encode = {"exp": expire, "sub": email, "scope": "set_password"}
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def generate_password_reset_token(email: str) -> str:
    """Gera um token para a redefinição de senha.

    Args:
        email: O e-mail do cliente para ser inclído no token.

    Returns:
        O token JWT codificado, válido por um curto período.
    """
    expires_delta = timedelta(minutes=15)  # Token válido por 15 minutos
    expire = datetime.utcnow() + expires_delta
    to_encode = {"exp": expire, "sub": email, "scope": "password_reset"}
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt