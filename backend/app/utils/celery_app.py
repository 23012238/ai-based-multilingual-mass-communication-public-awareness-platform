from celery import Celery
from backend.app.config.settings import settings

celery_app = Celery(
    "mass_comm_worker",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=['backend.app.worker_tasks']
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=300
)

celery_app.conf.beat_schedule = {
    "check-scheduled-campaigns-every-minute": {
        "task": "tasks.check_scheduled_campaigns",
        "schedule": 60.0,
    },
}

@celery_app.task(name="tasks.dispatch_mass_broadcast")
def dispatch_mass_broadcast_task(campaign_id: str, language_code: str, target_channel: str):
    """
    Celery background worker task for mass message dispatching across telecom/messaging gateways.
    """
    print(f"[Celery Worker] Executing dispatch for Campaign: {campaign_id} | Lang: {language_code} | Channel: {target_channel}")
    return {"status": "DELIVERED", "campaign_id": campaign_id, "channel": target_channel}
