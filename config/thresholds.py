THRESHOLDS = {
    "response_time_ms": {
        "warning": 100,
        "critical": 300,
        "unit": "мс",
        "title": "Повышенное время отклика",
        "recommendation": "Проверить качество соединения, загрузку устройства и сетевой маршрут."
    },

    "packet_loss_percent": {
        "warning": 10,
        "critical": 30,
        "unit": "%",
        "title": "Потеря пакетов",
        "recommendation": "Проверить сетевой кабель, Wi-Fi-соединение, коммутатор или маршрутизатор."
    },

    "cpu_percent": {
        "warning": 85,
        "critical": 95,
        "unit": "%",
        "title": "Высокая загрузка процессора",
        "recommendation": "Проверить активные процессы и возможную перегрузку устройства."
    },

    "memory_percent": {
        "warning": 85,
        "critical": 95,
        "unit": "%",
        "title": "Высокое использование оперативной памяти",
        "recommendation": "Проверить запущенные приложения и потребление памяти процессами."
    },

    "disk_percent": {
        "warning": 90,
        "critical": 95,
        "unit": "%",
        "title": "Высокое заполнение диска",
        "recommendation": "Освободить место на диске или проверить накопление временных файлов."
    },

    "disk_free_gb": {
        "warning": 5,
        "critical": 1,
        "unit": "ГБ",
        "title": "Недостаточно свободного места на диске",
        "recommendation": "Освободить место на диске или увеличить объем хранилища."
    },
}