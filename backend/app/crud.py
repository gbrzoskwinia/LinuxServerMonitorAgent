from datetime import datetime, timedelta, timezone

from sqlalchemy import desc
from sqlalchemy.orm import Session

from . import models, schemas


ONLINE_WINDOW_SECONDS = 30


def is_online(last_seen_at: datetime) -> bool:
    now = datetime.now(timezone.utc)
    if last_seen_at.tzinfo is None:
        last_seen_at = last_seen_at.replace(tzinfo=timezone.utc)
    return now - last_seen_at <= timedelta(seconds=ONLINE_WINDOW_SECONDS)


def get_or_create_server(db: Session, hostname: str) -> models.Server:
    server = db.query(models.Server).filter(models.Server.hostname == hostname).first()
    if server:
        return server

    server = models.Server(hostname=hostname, display_name=hostname)
    db.add(server)
    db.flush()
    return server


def save_metric(db: Session, payload: schemas.MetricCreate) -> models.Metric:
    server = get_or_create_server(db, payload.hostname)
    server.last_seen_at = payload.timestamp

    metric = models.Metric(
        server_id=server.id,
        timestamp=payload.timestamp,
        uptime_seconds=payload.uptime_seconds,
        cpu_percent=payload.cpu_percent,
        ram_total_mb=payload.ram_total_mb,
        ram_used_mb=payload.ram_used_mb,
        ram_percent=payload.ram_percent,
        disk_total_gb=payload.disk_total_gb,
        disk_used_gb=payload.disk_used_gb,
        disk_percent=payload.disk_percent,
        net_bytes_sent=payload.net_bytes_sent,
        net_bytes_recv=payload.net_bytes_recv,
        process_count=payload.process_count,
    )
    db.add(metric)
    db.commit()
    db.refresh(metric)
    return metric


def list_servers(db: Session) -> list[dict]:
    servers = db.query(models.Server).order_by(models.Server.hostname).all()
    return [
        {
            "id": server.id,
            "hostname": server.hostname,
            "display_name": server.display_name,
            "first_seen_at": server.first_seen_at,
            "last_seen_at": server.last_seen_at,
            "is_online": is_online(server.last_seen_at),
        }
        for server in servers
    ]


def get_latest_metric(db: Session, server_id: int) -> models.Metric | None:
    return (
        db.query(models.Metric)
        .filter(models.Metric.server_id == server_id)
        .order_by(desc(models.Metric.timestamp))
        .first()
    )


def get_metrics(db: Session, server_id: int, limit: int = 100) -> list[models.Metric]:
    return (
        db.query(models.Metric)
        .filter(models.Metric.server_id == server_id)
        .order_by(desc(models.Metric.timestamp))
        .limit(limit)
        .all()
    )[::-1]
