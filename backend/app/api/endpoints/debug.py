from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timezone

from app.api import dependencies
from app.services import alert_service

# A importação do schema está correta (vem de turbine.py)
from app.schemas.turbine import TurbineTelemetryData
from app.models.alert import Alert
from app.schemas.alert import AlertRead
from app.models.administrator import Administrator
from app.models.historical_data import HistoricalData

router = APIRouter()


@router.post(
    "/simulate-data/{turbine_id}",
    response_model=List[AlertRead],
    summary="Simula o envio de dados de telemetria para uma turbina",
)
def simulate_turbine_data(
    turbine_id: int,
    *,
    db: Session = Depends(dependencies.get_db),
    data_in: TurbineTelemetryData,  # <-- Agora usa o schema corrigido
    current_admin: Administrator = Depends(dependencies.get_current_admin),
):
    """
    Endpoint de desenvolvimento para injetar dados de telemetria mockados,
    testar a geração de alertas E SALVAR DADOS HISTÓRICOS.
    (Requer autenticação de Admin).
    """

    # 1. Processa os alertas (código que já existia)
    alerts = alert_service.process_telemetry_data(
        db=db, turbine_id=turbine_id, data_in=data_in
    )

    try:
        db_historical_data = HistoricalData(
            turbine_id=turbine_id,
            timestamp=datetime.now(timezone.utc),
            # Agora os nomes correspondem ao schema TurbineTelemetryData!
            wind_speed_ms=data_in.wind_speed_ms,
            temperature_c=data_in.temperature_c,
            power_generated_kw=data_in.power_generated_kw,
        )
        db.add(db_historical_data)
        db.commit()
    except Exception as e:
        db.rollback()
        print(f"Erro ao salvar dados históricos: {e}")
    # --- FIM DO NOVO CÓDIGO ---

    return alerts


@router.post(
    "/check-maintenance",
    response_model=List[AlertRead],  # Retorna a lista de alertas criados
    status_code=status.HTTP_201_CREATED,
    summary="Verifica manualmente o estado da manutenção e cria alertas",
)
def trigger_maintenance_check(
    db: Session = Depends(dependencies.get_db),
    # Opcional: Proteger este endpoint apenas para admins no futuro?
    # current_admin: Administrator = Depends(dependencies.get_current_admin)
):
    """
    Executa a verificação de manutenção para todas as turbinas ativas.
    Cria alertas do tipo MAINTENANCE se alguma manutenção estiver vencida.
    Retorna a lista de alertas que foram criados nesta execução.
    """
    alerts_created = alert_service.check_maintenance_status_for_turbines(db=db)

    # Opcional: Logar quantos alertas foram criados
    print(
        f"Verificação de manutenção concluída. {len(alerts_created)} alertas criados."
    )

    return alerts_created
