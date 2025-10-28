from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from typing import List

from app.models.client import Client
from app.models.park import Park

from app.api import dependencies
from app.services import park_service
from app.schemas.park import ParkCreate, ParkRead, ParkUpdate, ParkReadWithTurbines
from app.models.administrator import Administrator

router = APIRouter()

@router.get(
    "/my-parks",  # Este é o endpoint que o seu DashboardView está chamando!
    response_model=List[ParkReadWithTurbines],
    summary="Obtém os parques e turbinas do cliente logado"
)
def get_my_parks(
        db: Session = Depends(dependencies.get_db),
        # Esta é a dependência correta para o cliente logado
        current_client: Client = Depends(dependencies.get_current_client),
):
    """
Retorna uma lista de parques pertencentes ao cliente autenticado,
incluindo uma lista aninhada de suas turbinas.
    """
    parks = (
        db.query(Park)
        .filter(Park.client_id == current_client.id)
        # joinedload() é a mágica que carrega as turbinas de forma eficiente
        .options(joinedload(Park.turbines))
        .all()
    )
    return parks

@router.post("/", response_model=ParkRead, status_code=201, summary="Cria um novo Parque Eólico")
def create_new_park(
    *,
    db: Session = Depends(dependencies.get_db),
    park_in: ParkCreate,
    current_admin: Administrator = Depends(dependencies.get_current_admin)
):
    """
    Cria um novo Parque Eólico associado a um cliente.
    (Requer autenticação de Admin).
    """
    return park_service.create_park_for_client(db=db, park_in=park_in)

@router.get("/", response_model=List[ParkRead], summary="Lista Parques Eólicos de um Cliente")
def read_parks_for_client(
    client_id: int,
    db: Session = Depends(dependencies.get_db),
    skip: int = 0,
    limit: int = 100,
    current_admin: Administrator = Depends(dependencies.get_current_admin)
):
    """
    Retorna uma lista de parques eólicos para um cliente específico.
    (Requer autenticação de Admin).
    """
    return park_service.get_parks_by_client_id(db, client_id=client_id, skip=skip, limit=limit)

@router.get("/{park_id}", response_model=ParkRead, summary="Obtém um Parque Eólico por ID")
def read_park_by_id(
    park_id: int,
    db: Session = Depends(dependencies.get_db),
    current_admin: Administrator = Depends(dependencies.get_current_admin)
):
    """
    Obtém os detalhes de um parque eólico específico.
    (Requer autenticação de Admin).
    """
    db_park = park_service.get_park_by_id(db, park_id=park_id)
    if not db_park:
        raise HTTPException(status_code=404, detail="Parque Eólico não encontrado.")
    return db_park

@router.put("/{park_id}", response_model=ParkRead, summary="Atualiza um Parque Eólico")
def update_existing_park(
    park_id: int,
    *,
    db: Session = Depends(dependencies.get_db),
    park_in: ParkUpdate,
    current_admin: Administrator = Depends(dependencies.get_current_admin)
):
    """
    Atualiza os dados de um parque eólico.
    (Requer autenticação de Admin).
    """
    db_park = park_service.get_park_by_id(db, park_id=park_id)
    if not db_park:
        raise HTTPException(status_code=404, detail="Parque Eólico não encontrado.")
    return park_service.update_park(db=db, db_park=db_park, park_in=park_in)

@router.delete("/{park_id}", response_model=ParkRead, summary="Deleta um Parque Eólico")
def delete_existing_park(
    park_id: int,
    *,
    db: Session = Depends(dependencies.get_db),
    current_admin: Administrator = Depends(dependencies.get_current_admin)
):
    """
    Deleta um parque eólico do sistema.
    (Requer autenticação de Admin).
    """
    return park_service.delete_park(db=db, park_id=park_id)