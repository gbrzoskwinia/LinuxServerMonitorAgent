import argparse
import logging
import os
import socket
import time
from datetime import datetime, timezone

import psutil
import requests
import yaml


DEFAULT_CONFIG = {
    "api_url": "http://localhost:8000/api/metrics",
    "interval_seconds": 5,
    "hostname": None,
}


def load_config(path: str | None) -> dict:
    config = DEFAULT_CONFIG.copy()
    if path and os.path.exists(path):
        with open(path, "r", encoding="utf-8") as file:
            loaded = yaml.safe_load(file) or {}
            config.update(loaded)

    config["api_url"] = os.getenv("AGENT_API_URL", config["api_url"])
    config["interval_seconds"] = int(
        os.getenv("AGENT_INTERVAL_SECONDS", config["interval_seconds"])
    )
    config["hostname"] = os.getenv("AGENT_HOSTNAME", config["hostname"]) or socket.gethostname()
    return config


def collect_metrics(hostname: str) -> dict:
    boot_time = psutil.boot_time()
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage("/")
    network = psutil.net_io_counters()

    return {
        "hostname": hostname,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "uptime_seconds": time.time() - boot_time,
        "cpu_percent": psutil.cpu_percent(interval=1),
        "ram_total_mb": round(memory.total / 1024 / 1024, 2),
        "ram_used_mb": round(memory.used / 1024 / 1024, 2),
        "ram_percent": memory.percent,
        "disk_total_gb": round(disk.total / 1024 / 1024 / 1024, 2),
        "disk_used_gb": round(disk.used / 1024 / 1024 / 1024, 2),
        "disk_percent": disk.percent,
        "net_bytes_sent": network.bytes_sent,
        "net_bytes_recv": network.bytes_recv,
        "process_count": len(psutil.pids()),
    }


def send_metrics(api_url: str, payload: dict) -> None:
    response = requests.post(api_url, json=payload, timeout=5)
    response.raise_for_status()


def run_agent(config: dict) -> None:
    logging.info("Starting Linux Server Monitor agent for host=%s", config["hostname"])
    while True:
        try:
            payload = collect_metrics(config["hostname"])
            send_metrics(config["api_url"], payload)
            logging.info(
                "Metrics sent: cpu=%s ram=%s disk=%s",
                payload["cpu_percent"],
                payload["ram_percent"],
                payload["disk_percent"],
            )
        except Exception as exc:
            logging.error("Could not send metrics: %s", exc)
        time.sleep(config["interval_seconds"])


def main() -> None:
    parser = argparse.ArgumentParser(description="Linux Server Monitor agent")
    parser.add_argument("--config", help="Path to YAML config file", default=None)
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    config = load_config(args.config)
    run_agent(config)


if __name__ == "__main__":
    main()
