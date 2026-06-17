from datetime import datetime
import ipaddress

from fastapi import FastAPI, HTTPException

from api.schemas import AgentMetricsPayload

from app_core.database import (
    init_db,
    get_or_create_device,
    log_event,
)

from backend.monitoring_service import process_device_metrics


app = FastAPI(
    title="Network Fault Detector API",
    description="API для приема метрик от агентов мониторинга устройств ЛВС",
    version="1.0.0",
)


def get_current_time():
    return datetime.now().strftime("%d.%m.%Y %H:%M:%S")


@app.on_event("startup")
def startup():
    init_db()


@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "message": "API работает",
    }


@app.post("/agent/metrics")
def agent_metrics(data: dict):
    ip = data["ip"]

    device = get_or_create_device(
        ip_address=ip,
        device_name=f"AUTO-{ip}",
        device_type="Server",
    )

    device_id = device[0]
    ip_address_value = device[1]
    device_name_value = device[2]

    metrics = {
        "cpu": {"value": data["cpu"], "unit": "%"},
        "ram": {"value": data["ram"], "unit": "%"},
        "response_time": {"value": data.get("response_time", 0), "unit": "ms"}
    }

    result = process_device_metrics(
        device_id=device_id,
        ip_address=ip_address_value,
        device_name=device_name_value,
        metrics=metrics,
        collected_at=get_current_time(),
    )

    log_event(
        event_type="Агент",
        message=f"Агент {device_name_value} ({ip_address_value}) отправил метрики",
        level="info",
    )

    return {
        "status": "accepted",
        "result": result,
    }

def receive_agent_metrics(payload: AgentMetricsPayload):
    try:
        ipaddress.ip_address(payload.ip_address)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Некорректный IP-адрес устройства.",
        )

    device = get_or_create_device(
        ip_address=payload.ip_address,
        device_name=payload.device_name,
        device_type=payload.device_type,
    )

    device_id = device[0]
    ip_address_value = device[1]
    device_name_value = device[2]

    metrics = {
        metric_name: {
            "value": metric.value,
            "unit": metric.unit,
        }
        for metric_name, metric in payload.metrics.items()
    }

    collected_at = payload.collected_at or get_current_time()

    result = process_device_metrics(
        device_id=device_id,
        ip_address=ip_address_value,
        device_name=device_name_value,
        metrics=metrics,
        collected_at=collected_at,
    )

    log_event(
        event_type="Агент",
        message=f"Получены и обработаны метрики от агента {device_name_value} ({ip_address_value}).",
        level="info",
    )

    return {
        "status": "accepted",
        "result": result,
    }