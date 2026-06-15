from pydantic import BaseModel, Field


class MetricValue(BaseModel):
    value: float | int | None = Field(default=None)
    unit: str | None = Field(default=None)


class AgentMetricsPayload(BaseModel):
    ip_address: str
    device_name: str = "Устройство агента"
    device_type: str = "Рабочая станция"
    collected_at: str | None = None
    metrics: dict[str, MetricValue]