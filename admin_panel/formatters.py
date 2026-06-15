import pandas as pd


METRIC_NAMES = {
    "availability": "Доступность устройства",
    "response_time_ms": "Время отклика",
    "packet_loss_percent": "Потеря пакетов",

    "port_22_open": "Порт 22 SSH",
    "port_80_open": "Порт 80 HTTP",
    "port_443_open": "Порт 443 HTTPS",
    "port_445_open": "Порт 445 SMB",
    "port_3389_open": "Порт 3389 RDP",

    "cpu_percent": "Загрузка процессора",
    "cpu_count": "Количество логических ядер",
    "memory_percent": "Использование оперативной памяти",
    "memory_available_gb": "Свободная оперативная память",
    "disk_percent": "Использование диска",
    "disk_free_gb": "Свободное место на диске",
    "process_count": "Количество процессов",
    "uptime_hours": "Время работы системы",
    "network_sent_kb_sec": "Скорость отправки данных",
    "network_received_kb_sec": "Скорость приема данных",
}


UNIT_NAMES = {
    "state": "",
    "open_state": "",
    "ms": "мс",
    "%": "%",
    "bytes": "",
    "GB": "ГБ",
    "count": "шт.",
    "hours": "ч",
    "KB/s": "КБ/с",
}


def format_metric_value(metric_name, value, unit):
    if value is None:
        return "-"

    if metric_name == "availability":
        return "Доступно" if int(value) == 1 else "Недоступно"

    if unit == "open_state":
        return "Открыт" if int(value) == 1 else "Закрыт"

    if unit == "ms":
        return f"{float(value):.2f} мс"

    if unit == "%":
        return f"{float(value):.1f} %"

    if unit == "GB":
        return f"{float(value):.2f} ГБ"

    if unit == "count":
        return f"{int(value)} шт."

    if unit == "hours":
        return f"{float(value):.2f} ч"

    if unit == "KB/s":
        return f"{float(value):.2f} КБ/с"

    if unit == "bytes":
        value = float(value)

        if value >= 1024 ** 3:
            return f"{value / 1024 ** 3:.2f} ГБ"

        if value >= 1024 ** 2:
            return f"{value / 1024 ** 2:.2f} МБ"

        if value >= 1024:
            return f"{value / 1024:.2f} КБ"

        return f"{value:.0f} Б"

    return str(value)


def make_devices_dataframe(devices):
    df = pd.DataFrame(
        devices,
        columns=[
            "ID",
            "IP-адрес",
            "Имя устройства",
            "Тип",
            "Статус",
            "Последняя проверка"
        ]
    )

    if not df.empty:
        df["Последняя проверка"] = df["Последняя проверка"].fillna("-")

    return df


LEVEL_NAMES = {
    "warning": "Предупреждение",
    "critical": "Критическая ошибка",
    "normal": "Норма",
}


def make_incidents_dataframe(incidents):
    return pd.DataFrame(
        [
            (
                incident[0],
                incident[1],
                incident[2],
                LEVEL_NAMES.get(incident[3], incident[3]),
                incident[4],
                incident[5],
                incident[6],
                incident[7],
            )
            for incident in incidents
        ],
        columns=[
            "ID",
            "Устройство",
            "IP-адрес",
            "Уровень",
            "Описание",
            "Рекомендация",
            "Время обнаружения",
            "Статус",
        ]
    )


def make_metrics_dataframe(latest_metrics):
    rows = []

    for metric in latest_metrics:
        device_name = metric[0]
        ip_address = metric[1]
        metric_name = metric[2]
        metric_value = metric[3]
        metric_unit = metric[4]
        collected_at = metric[5]

        rows.append(
            {
                "Устройство": device_name,
                "IP-адрес": ip_address,
                "Показатель": METRIC_NAMES.get(metric_name, metric_name),
                "Значение": format_metric_value(metric_name, metric_value, metric_unit),
                "Единица измерения": UNIT_NAMES.get(metric_unit, metric_unit),
                "Время сбора": collected_at,
            }
        )

    return pd.DataFrame(rows)

def make_export_devices_dataframe(devices):
    return pd.DataFrame(
        devices,
        columns=[
            "ID",
            "IP-адрес",
            "Имя устройства",
            "Тип",
            "Статус",
            "Последняя проверка",
        ]
    )


def make_export_metrics_dataframe(metrics):
    return pd.DataFrame(
        metrics,
        columns=[
            "ID",
            "Устройство",
            "IP-адрес",
            "Метрика",
            "Значение",
            "Единица измерения",
            "Время сбора",
        ]
    )


def make_export_incidents_dataframe(incidents):
    return pd.DataFrame(
        incidents,
        columns=[
            "ID",
            "Устройство",
            "IP-адрес",
            "Уровень",
            "Описание",
            "Рекомендация",
            "Время обнаружения",
            "Время закрытия",
            "Статус",
        ]
    )
def make_thresholds_dataframe(thresholds):
    return pd.DataFrame(
        thresholds,
        columns=[
            "Метрика",
            "Название",
            "Предупреждение",
            "Критическое значение",
            "Единица",
            "Рекомендация",
        ]
    )


def make_event_logs_dataframe(events):
    return pd.DataFrame(
        events,
        columns=[
            "ID",
            "Тип события",
            "Уровень",
            "Сообщение",
            "Время",
        ]
    )