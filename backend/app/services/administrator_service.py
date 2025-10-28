from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.models.administrator import Administrator
from app.schemas.administrator import AdminCreate
from app.core import security


def get_admin_by_email(db: Session, email: str) -> Administrator | None:
    """Busca um administrador no banco de dados pelo seu e-mail.

    Args:
        db: A sessão do banco de dados SQLAlchemy.
        email: O e-mail a ser pesquisado.

    Returns:
        O objeto do modelo Administrator se encontrado, caso contrário None.
    """
    return db.query(Administrator).filter(Administrator.email == email).first()


def create_administrator(db: Session, admin: AdminCreate) -> Administrator:
    """Cria um novo administrador no banco de dados.

    Verifica se um administrador com o mesmo e-mail já existe. Se não,
    cria um novo registro com a senha hasheada.

    Args:
        db: A sessão do banco de dados SQLAlchemy.
        admin: Um objeto AdminCreate com os dados do novo administrador.

    Raises:
        HTTPException: Se o e-mail já estiver em uso (status code 400).

    Returns:
        O objeto do modelo Administrator recém-criado.
    """
    db_admin = get_admin_by_email(db, email=admin.email)
    if db_admin:
        raise HTTPException(status_code=400, detail="E-mail já cadastrado.")

    hashed_password = security.hash_password(admin.password)
    new_admin = Administrator(
        email=admin.email,
        full_name=admin.full_name,
        hashed_password=hashed_password,
    )
    db.add(new_admin)
    db.commit()
    db.refresh(new_admin)
    return new_admin


def authenticate_admin(db: Session, email: str, password: str) -> Administrator | None:
    """Autentica um administrador.

    Busca o administrador pelo e-mail e verifica se a senha fornecida
    corresponde ao hash salvo.

    Args:
        db: A sessão do banco de dados SQLAlchemy.
        email: O e-mail do administrador.
        password: A senha em texto puro.

    Returns:
        O objeto do modelo Administrator se a autenticação for bem-sucedida,
        caso contrário None.
    """
    admin = get_admin_by_email(db, email=email)
    if not admin:
        return None
    if not security.verify_password(password, admin.hashed_password):
        return None
    return admin