from datetime import date, timedelta
from sqlalchemy.orm import Session, joinedload
import logging  # <- Adicione esta linha

from app.core.celery_app import celery_app
from app.db.session import SessionLocal
from app.models.park import Park
from app.models.turbine import Turbine
from app.models.alert import Alert, AlertType, AlertSeverity

# Configure o logger
logger = logging.getLogger(__name__)  # <- Adicione esta linha


@celery_app.task(name="app.tasks.maintenance_tasks.check_maintenance_alerts")
def check_maintenance_alerts():
    """
    Tarefa Celery periódica para verificar a necessidade de manutenção ou limpeza das turbinas.

    Esta tarefa:
    - Busca todas as turbinas ativas no banco de dados
    - Compara a data da última manutenção/limpeza com os intervalos configurados
    - Cria alertas automáticos quando os intervalos são excedidos
    - Evita duplicação de alertas verificando alertas não reconhecidos

    Alertas criados:
    - CLEANING (INFO): Limpeza de nacele ou pás vencida
    - PREVENTIVE_MAINTENANCE (WARNING): Manutenção preventiva vencida

    Execução: A cada 60 segundos (configurado no Celery Beat)

    Returns:
        str: Mensagem com o número de alertas criados

    Raises:
        SQLAlchemyError: Em caso de erro no banco de dados
    """
    logger.info("Iniciando verificação de alertas de manutenção...")

    db: Session = SessionLocal()
    try:
        turbines = (
            db.query(Turbine)
            .options(joinedload(Turbine.park))
            .filter(Turbine.is_active == True)
            .all()
        )

        logger.info(f"Encontradas {len(turbines)} turbinas ativas para verificar")

        today = date.today()
        alerts_to_add = []

        for turbine in turbines:
            # --- Lógica para limpeza da Nacele ---
            if turbine.last_nacelle_cleaning_date:
                interval_days = turbine.park.nacelle_cleaning_interval_months * 30
                if (today - turbine.last_nacelle_cleaning_date).days > interval_days:
                    existing_alert = db.query(Alert).filter_by(
                        turbine_id=turbine.id,
                        alert_type=AlertType.CLEANING,
                        is_acknowledged=False
                    ).first()
                    if not existing_alert:
                        logger.warning(f"⚠ Nacele da turbina '{turbine.name}' precisa de limpeza")
                        alerts_to_add.append(Alert(
                            message=f"Limpeza da nacele recomendada para a turbina '{turbine.name}'.",
                            alert_type=AlertType.CLEANING,
                            severity=AlertSeverity.INFO,
                            turbine_id=turbine.id
                        ))

            # --- Lógica para limpeza das Pás ---
            if turbine.last_blades_cleaning_date:
                interval_days = turbine.park.blades_cleaning_interval_months * 30
                if (today - turbine.last_blades_cleaning_date).days > interval_days:
                    existing_alert = db.query(Alert).filter_by(
                        turbine_id=turbine.id,
                        alert_type=AlertType.CLEANING,
                        is_acknowledged=False
                    ).first()
                    if not existing_alert:
                        logger.warning(f"⚠ Pás da turbina '{turbine.name}' precisam de limpeza")
                        alerts_to_add.append(Alert(
                            message=f"Limpeza das pás recomendada para a turbina '{turbine.name}'.",
                            alert_type=AlertType.CLEANING,
                            severity=AlertSeverity.INFO,
                            turbine_id=turbine.id
                        ))

            # --- Lógica para Manutenção Preventiva ---
            if turbine.last_preventive_maintenance_date:
                interval_days = turbine.park.preventive_maintenance_interval_months * 30
                if (today - turbine.last_preventive_maintenance_date).days > interval_days:
                    existing_alert = db.query(Alert).filter_by(
                        turbine_id=turbine.id,
                        alert_type=AlertType.PREVENTIVE_MAINTENANCE,
                        is_acknowledged=False
                    ).first()
                    if not existing_alert:
                        logger.warning(f"⚠ Turbina '{turbine.name}' precisa de manutenção preventiva")
                        alerts_to_add.append(Alert(
                            message=f"Manutenção preventiva recomendada para a turbina '{turbine.name}'.",
                            alert_type=AlertType.PREVENTIVE_MAINTENANCE,
                            severity=AlertSeverity.WARNING,
                            turbine_id=turbine.id
                        ))

        if alerts_to_add:
            db.add_all(alerts_to_add)
            db.commit()
            logger.info(f"✅ {len(alerts_to_add)} novos alertas criados com sucesso!")
        else:
            logger.info("✅ Nenhum novo alerta necessário")

        return f"Verificação de manutenção concluída. {len(alerts_to_add)} novos alertas criados."

    except Exception as e:
        logger.error(f"❌ Erro ao verificar alertas de manutenção: {str(e)}", exc_info=True)
        db.rollback()
        raise
    finally:
        db.close()