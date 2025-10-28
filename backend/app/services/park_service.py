from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.models.park import Park
from app.schemas.park import ParkCreate, ParkUpdate


def get_park_by_id(db: Session, park_id: int) -> Park | None:
    """Busca um parque no banco de dados pelo seu ID.

    Args:
        db: A sessão do banco de dados SQLAlchemy.
        park_id: O ID do parque a ser pesquisado.

    Returns:
        O objeto do modelo Park se encontrado, caso contrário None.
    """
    return db.query(Park).filter(Park.id == park_id).first()


def get_parks_by_client_id(db: Session, *, client_id: int, skip: int = 0, limit: int = 100) -> list[Park]:
    """Retorna uma lista de parques associados a um cliente específico.

    Args:
        db: A sessão do banco de dados.
        client_id: O ID do cliente proprietário dos parques.
        skip: O número de registros a pular (para paginação).
        limit: O número máximo de registros a retornar.

    Returns:
        Uma lista de objetos do modelo Park.
    """
    return db.query(Park).filter(Park.client_id == client_id).offset(skip).limit(limit).all()


def create_park_for_client(db: Session, *, park_in: ParkCreate) -> Park:
    """Cria um novo parque eólico para um cliente.

    Args:
        db: A sessão do banco de dados.
        park_in: Um objeto ParkCreate com os dados do novo parque.

    Returns:
        O objeto Park recém-criado.
    """
    # Futuramente, podemos adicionar uma verificação para ver se o client_id existe
    new_park = Park(**park_in.model_dump())
    db.add(new_park)
    db.commit()
    db.refresh(new_park)
    return new_park


def update_park(db: Session, *, db_park: Park, park_in: ParkUpdate) -> Park:
    """Atualiza os dados de um parque eólico.

    Args:
        db: A sessão do banco de dados.
        db_park: O objeto Park existente a ser atualizado.
        park_in: Um objeto ParkUpdate com os dados a serem atualizados.

    Returns:
        O objeto Park atualizado.
    """
    update_data = park_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_park, field, value)

    db.add(db_park)
    db.commit()
    db.refresh(db_park)
    return db_park


def delete_park(db: Session, *, park_id: int) -> Park:
    """Deleta um parque eólico do banco de dados.

    Args:
        db: A sessão do banco de dados.
        park_id: O ID do parque a ser deletado.

    Raises:
        HTTPException: Erro 404 se o parque não for encontrado.

    Returns:
        O objeto Park que foi deletado.
    """
    db_park = get_park_by_id(db, park_id=park_id)
    if not db_park:
        raise HTTPException(status_code=404, detail="Parque Eólico não encontrado.")

    db.delete(db_park)
    db.commit()
    return db_park