from sqlalchemy.exc import IntegrityError

from app_core.db.models import Device, Incident, Metric, ThresholdSetting, EventLog
from app_core.db.session import SessionLocal
from datetime import datetime, timedelta

from config.thresholds import THRESHOLDS


def get_devices():
    session = SessionLocal()
    try:
        devices = session.query(Device).order_by(Device.id.asc()).all()

        return [
            (
                device.id,
                device.ip_address,
                device.device_name,
                device.device_type,
                device.status,
                device.last_check,
            )
            for device in devices
        ]

    finally:
        session.close()


def add_device(ip_address: str, device_name: str, device_type: str):
    session = SessionLocal()
    try:
        existing_device = (
            session.query(Device)
            .filter(Device.ip_address == ip_address)
            .first()
        )

        if existing_device is not None:
            return False, "Устройство с таким IP-адресом уже добавлено в систему."

        device = Device(
            ip_address=ip_address,
            device_name=device_name,
            device_type=device_type,
            status="Не проверено",
            last_check=None,
        )

        session.add(device)
        session.commit()

        return True, "Устройство успешно добавлено."

    except IntegrityError:
        session.rollback()
        return False, "Устройство с таким IP-адресом уже существует."

    except Exception as error:
        session.rollback()
        return False, f"Ошибка при добавлении устройства: {error}"

    finally:
        session.close()


def update_device(device_id: int, device_name: str, device_type: str):
    session = SessionLocal()
    try:
        device = session.query(Device).filter(Device.id == device_id).first()

        if device is None:
            return False, "Устройство не найдено."

        device.device_name = device_name
        device.device_type = device_type

        session.commit()
        return True, "Данные устройства обновлены."

    except Exception as error:
        session.rollback()
        return False, f"Ошибка при обновлении устройства: {error}"

    finally:
        session.close()


def delete_device(device_id: int):
    session = SessionLocal()
    try:
        device = session.query(Device).filter(Device.id == device_id).first()

        if device is None:
            return False, "Устройство не найдено."

        session.query(Metric).filter(Metric.device_id == device_id).delete()
        session.query(Incident).filter(Incident.device_id == device_id).delete()

        session.delete(device)
        session.commit()

        return True, "Устройство удалено вместе с его метриками и инцидентами."

    except Exception as error:
        session.rollback()
        return False, f"Ошибка при удалении устройства: {error}"

    finally:
        session.close()


def update_device_status(device_id: int, status: str, last_check: str):
    session = SessionLocal()
    try:
        device = session.query(Device).filter(Device.id == device_id).first()

        if device is None:
            return

        device.status = status
        device.last_check = last_check

        session.commit()

    except Exception:
        session.rollback()
        raise

    finally:
        session.close()


def save_device_metrics(device_id: int, metrics: dict, collected_at: str):
    session = SessionLocal()
    try:
        for metric_name, metric_data in metrics.items():
            metric = Metric(
                device_id=device_id,
                metric_name=metric_name,
                metric_value=metric_data.get("value"),
                metric_unit=metric_data.get("unit"),
                collected_at=collected_at,
            )

            session.add(metric)

        session.commit()

    except Exception:
        session.rollback()
        raise

    finally:
        session.close()


def get_latest_metrics():
    session = SessionLocal()
    try:
        records = (
            session.query(Metric, Device)
            .join(Device, Metric.device_id == Device.id)
            .order_by(Metric.id.desc())
            .all()
        )

        latest = {}

        for metric, device in records:
            key = (device.id, metric.metric_name)

            if key not in latest:
                latest[key] = (
                    device.device_name,
                    device.ip_address,
                    metric.metric_name,
                    metric.metric_value,
                    metric.metric_unit,
                    metric.collected_at,
                )

        return list(latest.values())

    finally:
        session.close()


def get_metric_history(metric_name: str, device_id: int | None = None, limit: int = 100):
    session = SessionLocal()
    try:
        query = (
            session.query(Metric, Device)
            .join(Device, Metric.device_id == Device.id)
            .filter(Metric.metric_name == metric_name)
        )

        if device_id is not None:
            query = query.filter(Metric.device_id == device_id)

        records = (
            query
            .order_by(Metric.id.desc())
            .limit(limit)
            .all()
        )

        result = []

        for metric, device in reversed(records):
            result.append(
                (
                    device.device_name,
                    device.ip_address,
                    metric.metric_name,
                    metric.metric_value,
                    metric.metric_unit,
                    metric.collected_at,
                )
            )

        return result

    finally:
        session.close()


def create_incident_if_not_open(
    device_id: int,
    description: str,
    detected_at: str,
    level: str = "warning",
    metric_name: str | None = None,
    incident_code: str | None = None,
    recommendation: str | None = None,
):
    session = SessionLocal()
    try:
        query = (
            session.query(Incident)
            .filter(
                Incident.device_id == device_id,
                Incident.status == "Открыт",
            )
        )

        if incident_code is not None:
            query = query.filter(Incident.incident_code == incident_code)
        else:
            query = query.filter(Incident.description == description)

        opened_incident = query.first()

        if opened_incident is not None:
            opened_incident.description = description
            opened_incident.level = level
            opened_incident.metric_name = metric_name
            opened_incident.recommendation = recommendation
            session.commit()
            return

        incident = Incident(
            device_id=device_id,
            description=description,
            status="Открыт",
            detected_at=detected_at,
            resolved_at=None,
            level=level,
            metric_name=metric_name,
            incident_code=incident_code,
            recommendation=recommendation,
        )

        session.add(incident)
        session.commit()

    except Exception:
        session.rollback()
        raise

    finally:
        session.close()


def get_open_incidents():
    session = SessionLocal()
    try:
        records = (
            session.query(Incident, Device)
            .join(Device, Incident.device_id == Device.id)
            .filter(Incident.status == "Открыт")
            .order_by(Incident.id.desc())
            .all()
        )

        return [
            (
                incident.id,
                device.device_name,
                device.ip_address,
                incident.level or "warning",
                incident.description,
                incident.recommendation or "-",
                incident.detected_at,
                incident.status,
            )
            for incident, device in records
        ]

    finally:
        session.close()

    
def close_incident(incident_id: int, resolved_at: str):
    session = SessionLocal()
    try:
        incident = session.query(Incident).filter(Incident.id == incident_id).first()

        if incident is None:
            return False, "Инцидент не найден."

        incident.status = "Решен"
        incident.resolved_at = resolved_at

        session.commit()
        return True, "Инцидент закрыт."

    except Exception as error:
        session.rollback()
        return False, f"Ошибка при закрытии инцидента: {error}"

    finally:
        session.close()


def close_resolved_incidents(device_id: int, active_incident_codes: list[str], resolved_at: str):
    """
    Автоматически закрывает инциденты устройства, если соответствующее отклонение
    больше не обнаружено при очередном опросе.
    """
    session = SessionLocal()
    try:
        query = (
            session.query(Incident)
            .filter(
                Incident.device_id == device_id,
                Incident.status == "Открыт",
                Incident.incident_code.isnot(None),
            )
        )

        if active_incident_codes:
            query = query.filter(Incident.incident_code.notin_(active_incident_codes))

        incidents = query.all()

        for incident in incidents:
            incident.status = "Решен"
            incident.resolved_at = resolved_at

        session.commit()

    except Exception:
        session.rollback()
        raise

    finally:
        session.close()

def get_all_metrics():
    session = SessionLocal()
    try:
        records = (
            session.query(Metric, Device)
            .join(Device, Metric.device_id == Device.id)
            .order_by(Metric.id.desc())
            .all()
        )

        return [
            (
                metric.id,
                device.device_name,
                device.ip_address,
                metric.metric_name,
                metric.metric_value,
                metric.metric_unit,
                metric.collected_at,
            )
            for metric, device in records
        ]

    finally:
        session.close()


def get_all_incidents():
    session = SessionLocal()
    try:
        records = (
            session.query(Incident, Device)
            .join(Device, Incident.device_id == Device.id)
            .order_by(Incident.id.desc())
            .all()
        )

        return [
            (
                incident.id,
                device.device_name,
                device.ip_address,
                incident.level or "warning",
                incident.description,
                incident.recommendation or "-",
                incident.detected_at,
                incident.resolved_at or "-",
                incident.status,
            )
            for incident, device in records
        ]

    finally:
        session.close()


def get_current_time():
    return datetime.now().strftime("%d.%m.%Y %H:%M:%S")


def log_event(event_type: str, message: str, level: str = "info"):
    session = SessionLocal()
    try:
        event = EventLog(
            event_type=event_type,
            level=level,
            message=message,
            created_at=get_current_time(),
        )

        session.add(event)
        session.commit()

    except Exception:
        session.rollback()

    finally:
        session.close()


def get_event_logs(limit: int = 200):
    session = SessionLocal()
    try:
        records = (
            session.query(EventLog)
            .order_by(EventLog.id.desc())
            .limit(limit)
            .all()
        )

        return [
            (
                event.id,
                event.event_type,
                event.level,
                event.message,
                event.created_at,
            )
            for event in records
        ]

    finally:
        session.close()


def seed_default_thresholds():
    session = SessionLocal()
    try:
        for metric_name, rule in THRESHOLDS.items():
            existing_threshold = (
                session.query(ThresholdSetting)
                .filter(ThresholdSetting.metric_name == metric_name)
                .first()
            )

            if existing_threshold is not None:
                continue

            threshold = ThresholdSetting(
                metric_name=metric_name,
                warning_value=rule["warning"],
                critical_value=rule["critical"],
                unit=rule.get("unit"),
                title=rule["title"],
                recommendation=rule.get("recommendation"),
            )

            session.add(threshold)

        session.commit()

    except Exception:
        session.rollback()
        raise

    finally:
        session.close()


def get_threshold_settings():
    session = SessionLocal()
    try:
        records = (
            session.query(ThresholdSetting)
            .order_by(ThresholdSetting.id.asc())
            .all()
        )

        return [
            (
                threshold.metric_name,
                threshold.title,
                threshold.warning_value,
                threshold.critical_value,
                threshold.unit,
                threshold.recommendation,
            )
            for threshold in records
        ]

    finally:
        session.close()


def get_thresholds_dict():
    session = SessionLocal()
    try:
        records = session.query(ThresholdSetting).all()

        return {
            threshold.metric_name: {
                "warning": threshold.warning_value,
                "critical": threshold.critical_value,
                "unit": threshold.unit,
                "title": threshold.title,
                "recommendation": threshold.recommendation,
            }
            for threshold in records
        }

    finally:
        session.close()


def update_threshold_setting(
    metric_name: str,
    warning_value: float,
    critical_value: float,
    recommendation: str,
):
    session = SessionLocal()
    try:
        threshold = (
            session.query(ThresholdSetting)
            .filter(ThresholdSetting.metric_name == metric_name)
            .first()
        )

        if threshold is None:
            return False, "Пороговое значение не найдено."

        threshold.warning_value = warning_value
        threshold.critical_value = critical_value
        threshold.recommendation = recommendation

        session.commit()

        log_event(
            event_type="Настройки",
            message=f"Изменены пороги для метрики {metric_name}.",
            level="info",
        )

        return True, "Пороговые значения обновлены."

    except Exception as error:
        session.rollback()
        return False, f"Ошибка при обновлении порогов: {error}"

    finally:
        session.close()


def cleanup_old_metrics(days: int):
    session = SessionLocal()
    try:
        cutoff_date = datetime.now() - timedelta(days=days)

        metrics = session.query(Metric).all()
        deleted_count = 0

        for metric in metrics:
            try:
                collected_at = datetime.strptime(
                    metric.collected_at,
                    "%d.%m.%Y %H:%M:%S"
                )
            except ValueError:
                continue

            if collected_at < cutoff_date:
                session.delete(metric)
                deleted_count += 1

        session.commit()

        log_event(
            event_type="Очистка",
            message=f"Удалены старые метрики: {deleted_count} записей старше {days} дн.",
            level="info",
        )

        return True, f"Удалено записей метрик: {deleted_count}."

    except Exception as error:
        session.rollback()
        return False, f"Ошибка при очистке метрик: {error}"

    finally:
        session.close()

def get_or_create_device(ip_address: str, device_name: str, device_type: str):
    session = SessionLocal()
    try:
        device = (
            session.query(Device)
            .filter(Device.ip_address == ip_address)
            .first()
        )

        if device is not None:
            return (
                device.id,
                device.ip_address,
                device.device_name,
                device.device_type,
                device.status,
                device.last_check,
            )

        device = Device(
            ip_address=ip_address,
            device_name=device_name,
            device_type=device_type,
            status="Не проверено",
            last_check=None,
        )

        session.add(device)
        session.commit()
        session.refresh(device)

        log_event(
            event_type="Агент",
            message=f"Автоматически добавлено устройство от агента: {device_name} ({ip_address}).",
            level="info",
        )

        return (
            device.id,
            device.ip_address,
            device.device_name,
            device.device_type,
            device.status,
            device.last_check,
        )

    except Exception:
        session.rollback()
        raise

    finally:
        session.close()

def get_recent_metric_values(device_id: int, metric_name: str, limit: int = 20):
    session = SessionLocal()
    try:
        records = (
            session.query(Metric)
            .filter(
                Metric.device_id == device_id,
                Metric.metric_name == metric_name,
                Metric.metric_value.isnot(None),
            )
            .order_by(Metric.id.desc())
            .limit(limit)
            .all()
        )

        values = []

        for metric in reversed(records):
            try:
                values.append(float(metric.metric_value))
            except (TypeError, ValueError):
                continue

        return values

    finally:
        session.close()