import socket
import time
from pathlib import Path

import psutil
from pythonping import ping


DEFAULT_PORTS = [22, 80, 443, 445, 3389]


def get_local_ip_addresses() -> set[str]:
    local_ips = {"127.0.0.1", "localhost"}

    try:
        local_ips.add(socket.gethostbyname(socket.gethostname()))
    except Exception:
        pass

    try:
        for interface_addresses in psutil.net_if_addrs().values():
            for address in interface_addresses:
                if address.family == socket.AF_INET:
                    local_ips.add(address.address)
    except Exception:
        pass

    return local_ips


def check_tcp_port(ip_address: str, port: int, timeout: float = 0.5) -> int:
    """
    Проверяет доступность TCP-порта.
    Возвращает 1, если порт открыт, и 0, если закрыт или недоступен.
    """
    try:
        with socket.create_connection((ip_address, port), timeout=timeout):
            return 1
    except Exception:
        return 0


def collect_network_metrics(ip_address: str) -> dict:
    """
    Собирает сетевые метрики устройства.
    """
    try:
        responses = ping(ip_address, count=3, timeout=1, verbose=False)

        is_available = responses.success()

        try:
            response_time = round(responses.rtt_avg_ms, 2)
        except Exception:
            response_time = None

        try:
            packet_loss = round(responses.packet_loss * 100, 2)
        except Exception:
            packet_loss = None

        metrics = {
            "availability": {
                "value": 1 if is_available else 0,
                "unit": "state"
            },
            "response_time_ms": {
                "value": response_time,
                "unit": "ms"
            },
            "packet_loss_percent": {
                "value": packet_loss,
                "unit": "%"
            }
        }

    except Exception:
        metrics = {
            "availability": {
                "value": 0,
                "unit": "state"
            },
            "response_time_ms": {
                "value": None,
                "unit": "ms"
            },
            "packet_loss_percent": {
                "value": 100,
                "unit": "%"
            }
        }

    for port in DEFAULT_PORTS:
        metrics[f"port_{port}_open"] = {
            "value": check_tcp_port(ip_address, port),
            "unit": "open_state"
        }

    return metrics


def collect_local_system_metrics() -> dict:
    """
    Собирает расширенные метрики компьютера, на котором запущена система.
    """
    disk_path = Path.home().anchor or "/"

    memory = psutil.virtual_memory()
    disk = psutil.disk_usage(disk_path)

    net_before = psutil.net_io_counters()
    time.sleep(1)
    net_after = psutil.net_io_counters()

    bytes_sent_per_sec = net_after.bytes_sent - net_before.bytes_sent
    bytes_recv_per_sec = net_after.bytes_recv - net_before.bytes_recv

    boot_time = psutil.boot_time()
    uptime_hours = round((time.time() - boot_time) / 3600, 2)

    return {
        "cpu_percent": {
            "value": psutil.cpu_percent(interval=0.3),
            "unit": "%"
        },
        "cpu_count": {
            "value": psutil.cpu_count(logical=True),
            "unit": "count"
        },
        "memory_percent": {
            "value": memory.percent,
            "unit": "%"
        },
        "memory_available_gb": {
            "value": round(memory.available / 1024 ** 3, 2),
            "unit": "GB"
        },
        "disk_percent": {
            "value": disk.percent,
            "unit": "%"
        },
        "disk_free_gb": {
            "value": round(disk.free / 1024 ** 3, 2),
            "unit": "GB"
        },
        "process_count": {
            "value": len(psutil.pids()),
            "unit": "count"
        },
        "uptime_hours": {
            "value": uptime_hours,
            "unit": "hours"
        },
        "network_sent_kb_sec": {
            "value": round(bytes_sent_per_sec / 1024, 2),
            "unit": "KB/s"
        },
        "network_received_kb_sec": {
            "value": round(bytes_recv_per_sec / 1024, 2),
            "unit": "KB/s"
        }
    }


def collect_device_metrics(ip_address: str) -> dict:
    """
    Собирает доступные метрики устройства.
    Для любого IP выполняется сетевой мониторинг.
    Для локального устройства дополнительно собираются системные метрики.
    """
    metrics = collect_network_metrics(ip_address)

    local_ips = get_local_ip_addresses()

    if ip_address in local_ips:
        metrics.update(collect_local_system_metrics())

    return metrics


def check_device_availability(ip_address: str) -> bool:
    metrics = collect_network_metrics(ip_address)
    return metrics["availability"]["value"] == 1