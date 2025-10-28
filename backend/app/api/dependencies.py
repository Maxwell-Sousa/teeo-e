from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.core.security import ALGORITHM, SECRET_KEY
from app.services import administrator_service, client_service
from app.models.administrator import Administrator
from app.models.client import Client

oauth2_scheme_admin = OAuth2PasswordBearer(
    tokenUrl="/auth/token/admin",
    scheme_name="Admin_OAuth2"
)
oauth2_scheme_client = OAuth2PasswordBearer(
    tokenUrl="/auth/token/client",
    scheme_name="Client_OAuth2"
)


def get_db() -> Session:
    """
    Dependência do FastAPI para obter uma sessão do banco de dados.

    Garante que a sessão do banco de dados seja sempre fechada após a requisição,
    liberando a conexão de volta para o pool.

    Yields:
        A sessão do banco de dados SQLAlchemy.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


async def get_current_admin(
        token: str | None = Depends(oauth2_scheme_admin),
        db: Session = Depends(get_db)
) -> Administrator:
    """
    Dependência do FastAPI para obter o administrador atual a partir de um token JWT.

    Decodifica e valida o token JWT do cabeçalho de autorização, busca o
    administrador correspondente no banco de dados e o retorna.

    Args:
        token: O token JWT extraído do cabeçalho de autorização.
        db: A sessão do banco de dados.

    Raises:
        HTTPException: Erro 401 se o token for inválido, expirado, ou se o
                     usuário não for encontrado.

    Returns:
        O objeto do modelo Administrator autenticado.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Não foi possível validar as credenciais",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if token is None:
        raise credentials_exception

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str | None = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    admin = administrator_service.get_admin_by_email(db, email=email)
    if admin is None:
        raise credentials_exception

    return admin


async def get_current_client(
        token: str | None = Depends(oauth2_scheme_client),
        db: Session = Depends(get_db)
) -> Client:
    """
    Dependência do FastAPI para obter o cliente atual a partir de um token JWT.

    Decodifica e valida o token JWT fornecido, busca o cliente correspondente
    no banco de dados e o retorna. Usado para proteger rotas que só podem
    ser acessadas por clientes logados.

    Args:
        token: O token JWT extraído do cabeçalho de autorização.
        db: A sessão do banco de dados.

    Raises:
        HTTPException: Erro 401 se o token for inválido, expirado, ou se o
                     usuário não for encontrado.

    Returns:
        O objeto do modelo Client autenticado.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Credenciais inválidas. Faça o login para continuar.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if token is None:
        raise credentials_exception

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str | None = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    client = client_service.get_client_by_email(db, email=email)
    if client is None:
        raise credentials_exception

    return client