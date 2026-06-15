from datetime import datetime

from collector.device_checker import collect_device_metrics

from backend.deviation_detector import detect_deviations
from backend.analysis.time_series import analyze_time_series
from backend.analysis.fmea import enrich_deviations_with_fmea

from app_core.database import (
    get_devices,
    update_device_status,
    save_device_metrics,
    create_incident_if_not_open,
    close_resolved_incidents,
    get_thresholds_dict,
    get_recent_metric_values,
    log_event,
)


def get_current_time():
    return datetime.now().strftime("%d.%m.%Y %H:%M:%S")


def merge_deviations(deviations: list[dict]):
    merged = {}

    for deviation in deviations:
        code = deviation.get("code")

        if code not in merged:
            merged[code] = deviation

    return list(merged.values())


def build_metric_history(device_id: int, metrics: dict, thresholds: dict):
    history = {}

    for metric_name in thresholds.keys():
        if metric_name not in metrics:
            continue

        history[metric_name] = get_recent_metric_values(
            device_id=device_id,
            metric_name=metric_name,
            limit=20,
        )

    return history


def process_device_metrics(
    device_id: int,
    ip_address: str,
    device_name: str,
    metrics: dict,
    collected_at: str | None = None,
):
    if collected_at is None:
        collected_at = get_current_time()

    thresholds = get_thresholds_dict()

    is_available = metrics.get("availability", {}).get("value") == 1
    status = "Доступно" if is_available else "Недоступно"

    metric_history = build_metric_history(
        device_id=device_id,
        metrics=metrics,
        thresholds=thresholds,
    )

    expert_deviations = detect_deviations(
        metrics=metrics,
        thresholds=thresholds,
    )

    time_series_deviations = analyze_time_series(
        metrics=metrics,
        history_by_metric=metric_history,
        thresholds=thresholds,
    )

    deviations = merge_deviations(
        expert_deviations + time_series_deviations
    )

    deviations = enrich_deviations_with_fmea(deviations)

    update_device_status(device_id, status, collected_at)
    save_device_metrics(device_id, metrics, collected_at)

    active_incident_codes = [
        deviation["code"]
        for deviation in deviations
    ]

    close_resolved_incidents(
        device_id=device_id,
        active_incident_codes=active_incident_codes,
        resolved_at=collected_at,
    )

    for deviation in deviations:
        description = (
            f"{device_name} ({ip_address}): "
            f"{deviation['title']}. {deviation['description']}"
        )

        create_incident_if_not_open(
            device_id=device_id,
            description=description,
            detected_at=collected_at,
            level=deviation["level"],
            metric_name=deviation["metric_name"],
            incident_code=deviation["code"],
            recommendation=deviation["recommendation"],
        )

    return {
        "device_id": device_id,
        "device_name": device_name,
        "ip_address": ip_address,
        "status": status,
        "deviations_count": len(deviations),
        "checked_at": collected_at,
    }


def poll_all_devices() -> list[dict]:
    devices = get_devices()
    results = []

    for device in devices:
        device_id = device[0]
        ip_address = device[1]
        device_name = device[2]

        collected_at = get_current_time()

        metrics = collect_device_metrics(ip_address)

        result = process_device_metrics(
            device_id=device_id,
            ip_address=ip_address,
            device_name=device_name,
            metrics=metrics,
            collected_at=collected_at,
        )

        results.append(result)

    log_event(
        event_type="Мониторинг",
        message=f"Выполнен опрос устройств. Проверено устройств: {len(results)}.",
        level="info",
    )

    return results