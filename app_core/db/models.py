from sqlalchemy import Column, Float, ForeignKey, Integer, String

from app_core.db.session import Base


class Device(Base):
    __tablename__ = "devices"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ip_address = Column(String, unique=True, nullable=False)
    device_name = Column(String, nullable=False)
    device_type = Column(String, nullable=False)
    status = Column(String, default="Не проверено")
    last_check = Column(String, nullable=True)


class Metric(Base):
    __tablename__ = "metrics"

    id = Column(Integer, primary_key=True, autoincrement=True)
    device_id = Column(Integer, ForeignKey("devices.id"), nullable=False)
    metric_name = Column(String, nullable=False)
    metric_value = Column(Float, nullable=True)
    metric_unit = Column(String, nullable=True)
    collected_at = Column(String, nullable=False)


class Incident(Base):
    __tablename__ = "incidents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    device_id = Column(Integer, ForeignKey("devices.id"), nullable=False)
    description = Column(String, nullable=False)
    status = Column(String, default="Открыт")
    detected_at = Column(String, nullable=False)
    resolved_at = Column(String, nullable=True)

    level = Column(String, default="warning")
    metric_name = Column(String, nullable=True)
    incident_code = Column(String, nullable=True)
    recommendation = Column(String, nullable=True)


class ThresholdSetting(Base):
    __tablename__ = "threshold_settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    metric_name = Column(String, unique=True, nullable=False)
    warning_value = Column(Float, nullable=False)
    critical_value = Column(Float, nullable=False)
    unit = Column(String, nullable=True)
    title = Column(String, nullable=False)
    recommendation = Column(String, nullable=True)


class EventLog(Base):
    __tablename__ = "event_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    event_type = Column(String, nullable=False)
    level = Column(String, default="info")
    message = Column(String, nullable=False)
    created_at = Column(String, nullable=False)