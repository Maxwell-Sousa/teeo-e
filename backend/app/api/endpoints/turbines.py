from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timedelta, timezone

from app.api import dependencies
from app.models.client import Client
from app.models.turbine import Turbine
from app.models.park import Park
from app.models.historical_data import HistoricalData
from app.schemas.historical_data import HistoricalDataRead
from app.services import turbine_service
from app.schemas.turbine import (
    TurbineCreate,
    TurbineRead,
    TurbineUpdate,
    TurbineForecastData,
)
from app.models.administrator import Administrator

router = APIRouter()


@router.post(
    "/", response_model=TurbineRead, status_code=201, summary="Cria uma nova Turbina"
)
def create_new_turbine(
    *,
    db: Session = Depends(dependencies.get_db),
    turbine_in: TurbineCreate,
    current_admin: Administrator = Depends(dependencies.get_current_admin),
):
    """
    Cria uma nova Turbina associada a um parque (Requer Admin).
    """
    # Futuramente, podemos adicionar uma verificação para garantir que o parque existe.
    return turbine_service.create_turbine_for_park(db=db, turbine_in=turbine_in)


@router.get(
    "/", response_model=List[TurbineRead], summary="Lista Turbinas de um Parque"
)
def read_turbines_for_park(
    park_id: int,
    db: Session = Depends(dependencies.get_db),
    skip: int = 0,
    limit: int = 100,
    current_admin: Administrator = Depends(dependencies.get_current_admin),
):
    """
    Retorna uma lista de turbinas para um parque específico (Requer Admin).
    """
    return turbine_service.get_turbines_by_park_id(
        db, park_id=park_id, skip=skip, limit=limit
    )


@router.get(
    "/{turbine_id}", response_model=TurbineRead, summary="Obtém uma Turbina por ID"
)
def read_turbine_by_id(
    turbine_id: int,
    db: Session = Depends(dependencies.get_db),
    current_admin: Administrator = Depends(dependencies.get_current_admin),
):
    """
    Obtém os detalhes de uma turbina específica (Requer Admin).
    """
    db_turbine = turbine_service.get_turbine_by_id(db, turbine_id=turbine_id)
    if not db_turbine:
        raise HTTPException(status_code=404, detail="Turbina não encontrada.")
    return db_turbine


@router.put("/{turbine_id}", response_model=TurbineRead, summary="Atualiza uma Turbina")
def update_existing_turbine(
    turbine_id: int,
    *,
    db: Session = Depends(dependencies.get_db),
    turbine_in: TurbineUpdate,
    current_admin: Administrator = Depends(dependencies.get_current_admin),
):
    """
    Atualiza os dados de uma turbina (Requer Admin).
    """
    db_turbine = turbine_service.get_turbine_by_id(db, turbine_id=turbine_id)
    if not db_turbine:
        raise HTTPException(status_code=404, detail="Turbina não encontrada.")
    return turbine_service.update_turbine(
        db=db, db_turbine=db_turbine, turbine_in=turbine_in
    )


@router.delete(
    "/{turbine_id}", response_model=TurbineRead, summary="Deleta uma Turbina"
)
def delete_existing_turbine(
    turbine_id: int,
    *,
    db: Session = Depends(dependencies.get_db),
    current_admin: Administrator = Depends(dependencies.get_current_admin),
):
    """
    Deleta uma turbina do sistema (Requer Admin).
    """
    return turbine_service.delete_turbine(db=db, turbine_id=turbine_id)


@router.get(
    "/{turbine_id}/forecast",
    response_model=List[TurbineForecastData],
    summary="Obtém a previsão de geração de energia para uma turbina (SIMULADO)",
)
def read_turbine_forecast(
    *,
    db: Session = Depends(dependencies.get_db),
    turbine_id: int,
    current_client: Client = Depends(dependencies.get_current_client),  # Protege a rota
):
    """
    Retorna uma previsão simulada de geração de energia para as próximas 24 horas.

    NOTA: Esta é uma simulação. No futuro, consumirá a API da equipe de IA.
    """
    # (Descomente a linha 'current_client' acima para proteger a rota)
    forecast = turbine_service.get_turbine_forecast(db=db, turbine_id=turbine_id)
    return forecast


@router.get(
    "/{turbine_id}/historical-data",
    response_model=List[HistoricalDataRead],
    summary="Obtém dados históricos de uma turbina específica",
)
def get_turbine_historical_data(
    turbine_id: int,
    db: Session = Depends(dependencies.get_db),
    current_client: Client = Depends(dependencies.get_current_client),
    # Adicionamos filtros de data (Query Params)
    # Por padrão, retorna as últimas 24 horas
    start_date: datetime = Query(
        default_factory=lambda: datetime.now(timezone.utc) - timedelta(days=7)
    ),
    end_date: datetime = Query(default_factory=lambda: datetime.now(timezone.utc)),
):
    """
    Retorna os dados históricos (telemetria) de uma turbina específica
    que pertence ao cliente logado.
    """

    # --- 1. Verificação de Segurança ---
    # Primeiro, verificamos se a turbina existe e pertence ao cliente logado
    turbine_with_owner = (
        db.query(Turbine)
        .join(Park)
        .filter(Turbine.id == turbine_id, Park.client_id == current_client.id)
        .first()
    )

    if not turbine_with_owner:
        raise HTTPException(
            status_code=403,
            detail="Não autorizado: Esta turbina não pertence ao seu parque.",
        )

    # --- 2. Busca dos Dados ---
    # Se a segurança passou, buscamos os dados históricos
    historical_data = (
        db.query(HistoricalData)
        .filter(
            HistoricalData.turbine_id == turbine_id,
            HistoricalData.timestamp >= start_date,
            HistoricalData.timestamp <= end_date,
        )
        .order_by(HistoricalData.timestamp.asc())
        .all()
    )

    return historical_data
