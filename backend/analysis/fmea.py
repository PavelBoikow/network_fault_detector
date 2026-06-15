FMEA_RULES = {
    "availability": {
        "failure": "Потеря связи с устройством",
        "cause": "Отключение питания, повреждение кабеля, неверный IP-адрес или сбой маршрута",
        "detection": 3,
        "action": "Проверить питание, сетевой кабель, IP-адрес и доступность маршрута.",
    },
    "response_time_ms": {
        "failure": "Увеличение задержки ответа",
        "cause": "Перегрузка сети, высокая нагрузка на устройство или проблемы маршрутизации",
        "detection": 4,
        "action": "Проверить состояние канала связи, маршрутизатор и нагрузку устройства.",
    },
    "packet_loss_percent": {
        "failure": "Потеря сетевых пакетов",
        "cause": "Нестабильное соединение, перегрузка канала или неисправность сетевого оборудования",
        "detection": 4,
        "action": "Проверить физическое подключение, коммутатор, маршрутизатор и сетевой интерфейс.",
    },
    "cpu_percent": {
        "failure": "Перегрузка процессора",
        "cause": "Высокая нагрузка процессов, зависшее приложение или нехватка вычислительных ресурсов",
        "detection": 5,
        "action": "Проверить активные процессы и нагрузку на систему.",
    },
    "memory_percent": {
        "failure": "Недостаток оперативной памяти",
        "cause": "Большое количество процессов, утечка памяти или нехватка ресурсов",
        "detection": 5,
        "action": "Проверить потребление памяти процессами и перезапустить проблемные службы.",
    },
    "disk_percent": {
        "failure": "Заполнение диска",
        "cause": "Накопление логов, временных файлов или пользовательских данных",
        "detection": 4,
        "action": "Очистить временные файлы, журналы и проверить свободное место.",
    },
    "disk_free_gb": {
        "failure": "Критически малый объем свободного места",
        "cause": "Заполнение накопителя системными или пользовательскими файлами",
        "detection": 4,
        "action": "Освободить место или увеличить объем хранилища.",
    },
}


def calculate_fmea_rpn(level: str, detection: int):
    if level == "critical":
        severity = 9
        occurrence = 8
    else:
        severity = 6
        occurrence = 5

    rpn = severity * occurrence * detection

    return severity, occurrence, detection, rpn


def enrich_deviation_with_fmea(deviation: dict):
    metric_name = deviation.get("metric_name")
    rule = FMEA_RULES.get(metric_name)

    if rule is None:
        return deviation

    severity, occurrence, detection, rpn = calculate_fmea_rpn(
        level=deviation.get("level", "warning"),
        detection=rule["detection"],
    )

    current_recommendation = deviation.get("recommendation", "")

    fmea_text = (
        f" FMEA-анализ: возможный отказ — {rule['failure']}; "
        f"вероятная причина — {rule['cause']}; "
        f"S={severity}, O={occurrence}, D={detection}, RPN={rpn}. "
        f"Рекомендуемое действие: {rule['action']}"
    )

    deviation["recommendation"] = current_recommendation + fmea_text
    deviation["fmea_rpn"] = rpn

    return deviation


def enrich_deviations_with_fmea(deviations: list[dict]):
    return [
        enrich_deviation_with_fmea(deviation)
        for deviation in deviations
    ]