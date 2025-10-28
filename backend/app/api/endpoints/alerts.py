from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel

from app.api import dependencies
from app.services import alert_service
from app.schemas.alert import AlertRead
from app.models.client import Client

# Este roteador será para endpoints acessíveis pelo cliente logado
router = APIRouter()

class AlertCountResponse(BaseModel):
    total_count: int


@router.get(
    "/me",
    response_model=List[AlertRead],
    summary="Lista todos os alertas do cliente logado"
)
def read_alerts_for_current_client(
    *,
    db: Session = Depends(dependencies.get_db),
    current_client: Client = Depends(dependencies.get_current_client),
    skip: int = 0,
    limit: int = 100
):
    """
    Retorna uma lista paginada de todos os alertas gerados para as
    turbinas do cliente atualmente autenticado.
    (Requer autenticação de Cliente).
    """
    alerts = alert_service.get_alerts_by_client(
        db=db, client=current_client, skip=skip, limit=limit
    )
    return alerts

@router.get(
    "/me/count",
    response_model=AlertCountResponse,
    summary="Obtém a contagem total de alertas do cliente logado"
)
def get_alert_count_for_current_client(
    *,
    db: Session = Depends(dependencies.get_db),
    current_client: Client = Depends(dependencies.get_current_client)
):
    """
Retorna a contagem total de alertas para o cliente autenticado.
(Requer autenticação de Cliente).
    """
    count = alert_service.get_alert_count_by_client(db=db, client=current_client)
    return {"total_count": count}