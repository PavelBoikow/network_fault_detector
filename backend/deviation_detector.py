from config.thresholds import THRESHOLDS as DEFAULT_THRESHOLDS


def get_metric_value(metrics: dict, metric_name: str):
    metric = metrics.get(metric_name)

    if metric is None:
        return None

    return metric.get("value")


def make_deviation(
    code: str,
    level: str,
    metric_name: str,
    title: str,
    description: str,
    recommendation: str,
):
    return {
        "code": code,
        "level": level,
        "metric_name": metric_name,
        "title": title,
        "description": description,
        "recommendation": recommendation,
    }


def check_high_value_metric(metrics: dict, metric_name: str, thresholds: dict):
    value = get_metric_value(metrics, metric_name)

    if value is None:
        return None

    rule = thresholds.get(metric_name)

    if rule is None:
        return None

    warning_value = rule["warning"]
    critical_value = rule["critical"]
    unit = rule["unit"]

    if value >= critical_value:
        return make_deviation(
            code=f"{metric_name}_critical",
            level="critical",
            metric_name=metric_name,
            title=rule["title"],
            description=(
                f"Показатель достиг критического значения: "
                f"{value} {unit}. Допустимый критический порог: {critical_value} {unit}."
            ),
            recommendation=rule["recommendation"],
        )

    if value >= warning_value:
        return make_deviation(
            code=f"{metric_name}_warning",
            level="warning",
            metric_name=metric_name,
            title=rule["title"],
            description=(
                f"Показатель превысил предупреждающий порог: "
                f"{value} {unit}. Предупреждающий порог: {warning_value} {unit}."
            ),
            recommendation=rule["recommendation"],
        )

    return None


def check_low_value_metric(metrics: dict, metric_name: str, thresholds: dict):
    value = get_metric_value(metrics, metric_name)

    if value is None:
        return None

    rule = thresholds.get(metric_name)

    if rule is None:
        return None

    warning_value = rule["warning"]
    critical_value = rule["critical"]
    unit = rule["unit"]

    if value <= critical_value:
        return make_deviation(
            code=f"{metric_name}_critical",
            level="critical",
            metric_name=metric_name,
            title=rule["title"],
            description=(
                f"Показатель достиг критически низкого значения: "
                f"{value} {unit}. Критический порог: {critical_value} {unit}."
            ),
            recommendation=rule["recommendation"],
        )

    if value <= warning_value:
        return make_deviation(
            code=f"{metric_name}_warning",
            level="warning",
            metric_name=metric_name,
            title=rule["title"],
            description=(
                f"Показатель ниже предупреждающего порога: "
                f"{value} {unit}. Предупреждающий порог: {warning_value} {unit}."
            ),
            recommendation=rule["recommendation"],
        )

    return None


def check_availability(metrics: dict):
    availability = get_metric_value(metrics, "availability")

    if availability == 0:
        return make_deviation(
            code="device_unavailable",
            level="critical",
            metric_name="availability",
            title="Устройство недоступно",
            description="Устройство не отвечает на сетевой запрос.",
            recommendation="Проверить питание устройства, сетевое подключение, IP-адрес и доступность маршрута.",
        )

    return None


def detect_deviations(metrics: dict, thresholds: dict | None = None) -> list[dict]:
    """
    Анализирует набор метрик и возвращает список найденных отклонений.
    """
    if thresholds is None:
        thresholds = DEFAULT_THRESHOLDS

    deviations = []

    checks = [
        check_availability(metrics),

        check_high_value_metric(metrics, "response_time_ms", thresholds),
        check_high_value_metric(metrics, "packet_loss_percent", thresholds),

        check_high_value_metric(metrics, "cpu_percent", thresholds),
        check_high_value_metric(metrics, "memory_percent", thresholds),
        check_high_value_metric(metrics, "disk_percent", thresholds),

        check_low_value_metric(metrics, "disk_free_gb", thresholds),
    ]

    for deviation in checks:
        if deviation is not None:
            deviations.append(deviation)

    return deviations