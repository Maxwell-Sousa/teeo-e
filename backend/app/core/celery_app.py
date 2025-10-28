"""
Módulo de configuração da instância principal do Celery.

Este arquivo é o ponto de entrada para o Celery, onde a aplicação é definida
e configurada. Ele especifica o message broker (Redis), o backend de resultados,
e os módulos onde as tarefas assíncronas estão localizadas.

O Celery Beat (agendador) também é configurado aqui.
"""
from celery import Celery
from celery.schedules import crontab
from app.core.config import settings

celery_app = Celery(
    "tasks",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_BROKER_URL
)

from app.tasks import maintenance_tasks

# --- CONFIGURAÇÃO DO AGENDADOR (CELERY BEAT) ---
celery_app.conf.beat_schedule = {
    'check-maintenance-every-minute': {
        'task': 'app.tasks.maintenance_tasks.check_maintenance_alerts',
        'schedule': 60.0,
    },
}

celery_app.conf.update(
    task_track_started=True,
)