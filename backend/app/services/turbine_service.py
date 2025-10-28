import random
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.models.turbine import Turbine
from app.schemas.turbine import TurbineCreate, TurbineUpdate


def get_turbine_by_id(db: Session, turbine_id: int) -> Turbine | None:
    return db.query(Turbine).filter(Turbine.id == turbine_id).first()


def get_turbine_by_identifier(db: Session, identifier: str) -> Turbine | None:
    """Busca uma turbina no banco de dados pelo seu identificador único."""
    return db.query(Turbine).filter(Turbine.identifier == identifier).first()


def get_turbines_by_park_id(
    db: Session, *, park_id: int, skip: int = 0, limit: int = 100
) -> list[Turbine]:
    return (
        db.query(Turbine)
        .filter(Turbine.park_id == park_id)
        .offset(skip)
        .limit(limit)
        .all()
    )


def create_turbine_for_park(db: Session, *, turbine_in: TurbineCreate) -> Turbine:
    """Cria uma nova turbina, garantindo que o identificador é único."""
    db_turbine = get_turbine_by_identifier(db, identifier=turbine_in.identifier)
    if db_turbine:
        raise HTTPException(
            status_code=400,
            detail=f"Uma turbina com o identificador '{turbine_in.identifier}' já existe.",
        )

    new_turbine = Turbine(**turbine_in.model_dump())
    db.add(new_turbine)
    db.commit()
    db.refresh(new_turbine)
    return new_turbine


def update_turbine(
    db: Session, *, db_turbine: Turbine, turbine_in: TurbineUpdate
) -> Turbine:
    update_data = turbine_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_turbine, field, value)

    db.add(db_turbine)
    db.commit()
    db.refresh(db_turbine)
    return db_turbine


def delete_turbine(db: Session, *, turbine_id: int) -> Turbine:
    db_turbine = get_turbine_by_id(db, turbine_id=turbine_id)
    if not db_turbine:
        raise HTTPException(status_code=404, detail="Turbina não encontrada.")

    db.delete(db_turbine)
    db.commit()
    return db_turbine


def get_turbine_forecast(db: Session, *, turbine_id: int) -> list[dict]:
    """
    SIMULAÇÃO: Gera uma previsão de geração de energia para as próximas 24 horas.

    No futuro, esta função chamará a API da equipe de IA.
    """
    db_turbine = get_turbine_by_id(db, turbine_id=turbine_id)
    if not db_turbine:
        raise HTTPException(status_code=404, detail="Turbina não encontrada.")

    forecast_data = []
    now = datetime.utcnow()

    # Simula uma base de geração (ex: 70% da potência nominal, ou um valor fixo)
    base_power = (db_turbine.nominal_power_kw or 1500.0) * 0.7

    for i in range(24):  # Previsão para as próximas 24 horas
        # Simula uma flutuação (ex: -20% a +20% da base)
        fluctuation = base_power * random.uniform(-0.2, 0.2)
        predicted_power = base_power + fluctuation

        # Garante que a previsão não seja negativa
        if predicted_power < 0:
            predicted_power = 0

        # Garante que não exceda a potência nominal (se definida)
        if (
            db_turbine.nominal_power_kw
            and predicted_power > db_turbine.nominal_power_kw
        ):
            predicted_power = db_turbine.nominal_power_kw

        forecast_data.append(
            {
                "timestamp": now + timedelta(hours=i),
                "predicted_power_kw": round(predicted_power, 2),
            }
        )

    return forecast_data
