from datetime import datetime

from pydantic import BaseModel, Field


class MetricCreate(BaseModel):
    hostname: str = Field(min_length=1, max_length=255)
    timestamp: datetime
    uptime_seconds: float = Field(ge=0)
    cpu_percent: float = Field(ge=0, le=100)
    ram_total_mb: float = Field(ge=0)
    ram_used_mb: float = Field(ge=0)
    ram_percent: float = Field(ge=0, le=100)
    disk_total_gb: float = Field(ge=0)
    disk_used_gb: float = Field(ge=0)
    disk_percent: float = Field(ge=0, le=100)
    net_bytes_sent: int = Field(ge=0)
    net_bytes_recv: int = Field(ge=0)
    process_count: int = Field(ge=0)


class ServerRead(BaseModel):
    id: int
    hostname: str
    display_name: str
    first_seen_at: datetime
    last_seen_at: datetime
    is_online: bool

    model_config = {"from_attributes": True}


class MetricRead(BaseModel):
    id: int
    server_id: int
    timestamp: datetime
    uptime_seconds: float
    cpu_percent: float
    ram_total_mb: float
    ram_used_mb: float
    ram_percent: float
    disk_total_gb: float
    disk_used_gb: float
    disk_percent: float
    net_bytes_sent: int
    net_bytes_recv: int
    process_count: int

    model_config = {"from_attributes": True}
from datetime import datetime

from pydantic import BaseModel, Field


class MetricCreate(BaseModel):
    hostname: str = Field(min_length=1, max_length=255)
    timestamp: datetime
    uptime_seconds: float = Field(ge=0)
    cpu_percent: float = Field(ge=0, le=100)
    ram_total_mb: float = Field(ge=0)
    ram_used_mb: float = Field(ge=0)
    ram_percent: float = Field(ge=0, le=100)
    disk_total_gb: float = Field(ge=0)
    disk_used_gb: float = Field(ge=0)
    disk_percent: float = Field(ge=0, le=100)
    net_bytes_sent: int = Field(ge=0)
    net_bytes_recv: int = Field(ge=0)
    process_count: int = Field(ge=0)


class ServerRead(BaseModel):
    id: int
    hostname: str
    display_name: str
    first_seen_at: datetime
    last_seen_at: datetime
    is_online: bool

    model_config = {"from_attributes": True}


class MetricRead(BaseModel):
    id: int
    server_id: int
    timestamp: datetime
    uptime_seconds: float
    cpu_percent: float
    ram_total_mb: float
    ram_used_mb: float
    ram_percent: float
    disk_total_gb: float
    disk_used_gb: float
    disk_percent: float
    net_bytes_sent: int
    net_bytes_recv: int
    process_count: int

    model_config = {"from_attributes": True}