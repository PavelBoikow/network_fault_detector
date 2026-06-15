from statistics import mean, pstdev


LOW_VALUE_METRICS = {
    "disk_free_gb",
}


def get_metric_value(metrics: dict, metric_name: str):
    metric = metrics.get(metric_name)

    if metric is None:
        return None

    value = metric.get("value")

    if value is None:
        return None

    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def double_exponential_forecast(values: list[float], alpha: float = 0.5, beta: float = 0.3):
    """
    DES — двойное экспоненциальное сглаживание.
    Прогнозирует следующее значение временного ряда.
    """
    if len(values) < 3:
        return None

    level = values[0]
    trend = values[1] - values[0]

    for value in values[1:]:
        previous_level = level
        level = alpha * value + (1 - alpha) * (level + trend)
        trend = beta * (level - previous_level) + (1 - beta) * trend

    return round(level + trend, 2)


def make_time_series_deviation(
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


def check_forecast_threshold(metric_name: str, forecast_value: float, thresholds: dict):
    rule = thresholds.get(metric_name)

    if rule is None:
        return None

    warning = float(rule["warning"])
    critical = float(rule["critical"])
    unit = rule.get("unit") or ""

    if metric_name in LOW_VALUE_METRICS:
        if forecast_value <= critical:
            level = "critical"
        elif forecast_value <= warning:
            level = "warning"
        else:
            return None
    else:
        if forecast_value >= critical:
            level = "critical"
        elif forecast_value >= warning:
            level = "warning"
        else:
            return None

    return make_time_series_deviation(
        code=f"{metric_name}_des_forecast_{level}",
        level=level,
        metric_name=metric_name,
        title=f"Прогноз возможного отклонения: {rule['title']}",
        description=(
            f"Метод DES прогнозирует, что следующее значение метрики может достигнуть "
            f"{forecast_value} {unit}."
        ),
        recommendation=(
            "Проверить динамику показателя и принять профилактические меры до возникновения сбоя. "
            + (rule.get("recommendation") or "")
        ),
    )


def analyze_des(metric_name: str, history_values: list[float], current_value: float, thresholds: dict):
    values = history_values + [current_value]
    forecast_value = double_exponential_forecast(values)

    if forecast_value is None:
        return None

    return check_forecast_threshold(metric_name, forecast_value, thresholds)


def analyze_window_change(
    metric_name: str,
    history_values: list[float],
    current_value: float,
    thresholds: dict,
):
    """
    WTC — метод временного окна.
    Сравнивает текущее значение с последними значениями метрики.
    """
    if len(history_values) < 5:
        return None

    window = history_values[-5:]
    average_value = mean(window)
    std_value = pstdev(window) if len(window) > 1 else 0

    difference = abs(current_value - average_value)

    dynamic_limit = max(
        3 * std_value,
        abs(average_value) * 0.35,
        1,
    )

    if difference <= dynamic_limit:
        return None

    rule = thresholds.get(metric_name)

    if rule is None:
        return None

    unit = rule.get("unit") or ""
    direction = "увеличилось" if current_value > average_value else "уменьшилось"

    return make_time_series_deviation(
        code=f"{metric_name}_window_anomaly",
        level="warning",
        metric_name=metric_name,
        title=f"Резкое изменение показателя: {rule['title']}",
        description=(
            f"Метод временного окна выявил резкое изменение: значение {direction} "
            f"со среднего {round(average_value, 2)} {unit} до {current_value} {unit}."
        ),
        recommendation=(
            "Проверить устройство и оценить, не связано ли изменение с началом сбоя, "
            "перегрузкой или изменением сетевых условий."
        ),
    )


def analyze_time_series(metrics: dict, history_by_metric: dict, thresholds: dict):
    deviations = []

    for metric_name in thresholds.keys():
        current_value = get_metric_value(metrics, metric_name)

        if current_value is None:
            continue

        history_values = history_by_metric.get(metric_name, [])

        des_deviation = analyze_des(
            metric_name=metric_name,
            history_values=history_values,
            current_value=current_value,
            thresholds=thresholds,
        )

        if des_deviation is not None:
            deviations.append(des_deviation)

        window_deviation = analyze_window_change(
            metric_name=metric_name,
            history_values=history_values,
            current_value=current_value,
            thresholds=thresholds,
        )

        if window_deviation is not None:
            deviations.append(window_deviation)

    return deviations