from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
DB_PATH = DATA_DIR / "network_monitor.db"

DEFAULT_MONITORING_INTERVAL = 30

DEFAULT_PORTS = [22, 80, 443, 445, 3389]

DEVICE_TYPES = [
    "Сервер",
    "Маршрутизатор",
    "Коммутатор",
    "Рабочая станция",
    "Точка доступа",
    "Принтер",
    "IP-камера",
    "Другое",
]