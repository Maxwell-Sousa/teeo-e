# backend/app/services/alert_service.py

from datetime import date, timedelta, datetime  # Importações adicionadas
from typing import List, Optional
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import desc, and_  # Importação 'and_' adicionada
from fastapi import HTTPException
from dateutil.relativedelta import relativedelta  # Importação adicionada

# Importe seus modelos
from app.models.alert import Alert, AlertType, AlertSeverity
from app.models.client import Client

# from app.models.historical_data import HistoricalData # Não usado diretamente aqui
from app.models.park import Park
from app.models.turbine import Turbine
from app.schemas.turbine import TurbineTelemetryData
# from app.schemas.alert import AlertCreate # Não usado explicitamente, modelo Alert usado diretamente


def process_telemetry_data(
    db: Session, *, turbine_id: int, data_in: TurbineTelemetryData
) -> list[Alert]:
    """Processa dados de telemetria para uma turbina e gera alertas se necessário."""
    db_turbine = (
        db.query(Turbine)
        .options(joinedload(Turbine.park))
        .filter(Turbine.id == turbine_id)
        .first()
    )
    if not db_turbine:
        raise HTTPException(status_code=404, detail="Turbina não encontrada.")

    alerts_to_add = []
    park_settings = (
        db_turbine.park
    )  # Assumindo que a relação park sempre existe ou é tratada

    # --- Lógica de Alerta de Temperatura ---
    if data_in.temperature_c is not None:
        if data_in.temperature_c >= park_settings.temp_limit_crit:
            alerts_to_add.append(
                Alert(
                    message=f"Temperatura CRÍTICA ({data_in.temperature_c}°C) detectada na turbina '{db_turbine.name}'.",
                    alert_type=AlertType.HIGH_TEMPERATURE,
                    severity=AlertSeverity.CRITICAL,
                    turbine_id=turbine_id,
                )
            )
        elif data_in.temperature_c >= park_settings.temp_limit_std:
            alerts_to_add.append(
                Alert(
                    message=f"Temperatura elevada ({data_in.temperature_c}°C) detectada na turbina '{db_turbine.name}'.",
                    alert_type=AlertType.HIGH_TEMPERATURE,
                    severity=AlertSeverity.WARNING,
                    turbine_id=turbine_id,
                )
            )

    # --- Lógica de Alerta de Velocidade do Vento ---
    if data_in.wind_speed_ms is not None:
        if data_in.wind_speed_ms >= park_settings.wind_speed_limit_crit:
            alerts_to_add.append(
                Alert(
                    message=f"Velocidade do vento CRÍTICA ({data_in.wind_speed_ms} m/s) detectada na turbina '{db_turbine.name}'.",
                    alert_type=AlertType.HIGH_WIND_SPEED,
                    severity=AlertSeverity.CRITICAL,
                    turbine_id=turbine_id,
                )
            )
        elif data_in.wind_speed_ms >= park_settings.wind_speed_limit_std:
            alerts_to_add.append(
                Alert(
                    message=f"Velocidade do vento elevada ({data_in.wind_speed_ms} m/s) detectada na turbina '{db_turbine.name}'.",
                    alert_type=AlertType.HIGH_WIND_SPEED,
                    severity=AlertSeverity.WARNING,
                    turbine_id=turbine_id,
                )
            )

    # --- Adicione outras lógicas de alerta baseadas em telemetria aqui (ex: BRAKE_APPLIED) ---

    if alerts_to_add:
        db.add_all(alerts_to_add)
        db.commit()  # Faz commit dos alertas de telemetria imediatamente

    return alerts_to_add


def get_alerts_by_client(
    db: Session, *, client: Client, skip: int = 0, limit: int = 100
) -> list[Alert]:
    """Busca os alertas mais recentes associados a um cliente específico."""
    alerts = (
        db.query(Alert)
        .join(Turbine)
        .join(Park)
        .filter(Park.client_id == client.id)
        .order_by(Alert.created_at.desc())  # Ordena pelos mais recentes primeiro
        .offset(skip)
        .limit(limit)
        .all()
    )
    return alerts


def get_alert_count_by_client(db: Session, *, client: Client) -> int:
    """Conta todos os alertas associados a um cliente específico."""
    count = (
        db.query(Alert.id)
        .join(Turbine)
        .join(Park)
        .filter(Park.client_id == client.id)
        .count()
    )
    return count


def check_maintenance_status_for_turbines(db: Session) -> List[Alert]:
    """
    Verifica todas as turbinas ativas quanto à manutenção vencida com base
    nos intervalos de seus parques. Cria alertas de MANUTENÇÃO ou LIMPEZA se necessário.

    Retorna a lista de alertas criados nesta verificação.
    """
    today = date.today()
    turbines_to_check = (
        db.query(Turbine)
        .options(joinedload(Turbine.park))
        .filter(Turbine.is_active == True)
        .all()
    )

    alerts_created = []
    recent_threshold = datetime.utcnow() - timedelta(
        days=1
    )  # Limite para evitar duplicatas

    for turbine in turbines_to_check:
        park = turbine.park
        if not park:
            continue

        # Lista de verificações: (last_date, interval, description, alert_type_to_use)
        maintenance_checks = [
            (
                turbine.last_nacelle_cleaning_date,
                park.nacelle_cleaning_interval_months,
                "Limpeza da Nacele",
                AlertType.CLEANING,
            ),  # <-- USA CLEANING
            (
                turbine.last_blades_cleaning_date,
                park.blades_cleaning_interval_months,
                "Limpeza das Pás",
                AlertType.CLEANING,
            ),  # <-- USA CLEANING
            (
                turbine.last_preventive_maintenance_date,
                park.preventive_maintenance_interval_months,
                "Manutenção Preventiva Geral",
                AlertType.PREVENTIVE_MAINTENANCE,
            ),  # <-- USA PREVENTIVE_MAINTENANCE
        ]

        for (
            last_date,
            interval_months,
            maintenance_type,
            alert_type_to_use,
        ) in maintenance_checks:
            if last_date is None or interval_months is None or interval_months <= 0:
                continue

            due_date = last_date + relativedelta(months=interval_months)

            if today > due_date:
                days_overdue = (today - due_date).days

                # Verifica duplicidade usando o TIPO CORRETO de alerta
                existing_alert = (
                    db.query(Alert)
                    .filter(
                        and_(
                            Alert.turbine_id == turbine.id,
                            Alert.alert_type
                            == alert_type_to_use,  # <-- USA O TIPO CORRETO AQUI
                            Alert.message.like(
                                f"%{maintenance_type}%"
                            ),  # Mantém verificação pela descrição na msg
                            Alert.created_at >= recent_threshold,
                        )
                    )
                    .first()
                )

                if not existing_alert:
                    message = (
                        f"Manutenção Atrasada para Turbina '{turbine.name}': "
                        f"{maintenance_type} está {days_overdue} dia(s) atrasada "
                        f"(Última: {last_date.strftime('%d/%m/%Y')}, Próxima deveria ser até: {due_date.strftime('%d/%m/%Y')})."
                    )
                    new_alert = Alert(
                        message=message,
                        alert_type=alert_type_to_use,  # <-- USA O TIPO CORRETO AQUI
                        severity=AlertSeverity.WARNING,  # Mantém como Warning por enquanto
                        turbine_id=turbine.id,
                    )
                    alerts_created.append(new_alert)

    if alerts_created:
        db.add_all(alerts_created)
        db.commit()
        # for alert in alerts_created:
        #    db.refresh(alert)

    return alerts_created
