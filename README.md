# Linux Server Monitor

Distributed Linux server monitoring system built with Python, FastAPI, PostgreSQL, Docker Compose, and Svelte.

The project contains:

- Linux agent collecting CPU, RAM, disk, network and process metrics.
- FastAPI backend receiving metrics as JSON.
- PostgreSQL database storing server and metric history.
- Svelte dashboard visualizing server health.

## What This Project Shows

- Linux system metrics collection with `psutil`.
- Background agent process that can run under `systemd`.
- REST communication with JSON.
- PostgreSQL persistence.
- Docker Compose orchestration.
- Svelte frontend dashboard with Chart.js.
- Linux troubleshooting commands such as `top`, `free`, `df`, `ps`, `systemctl` and `journalctl`.

## Architecture

```text
Linux VM / Server
+-- Python Agent
    +-- HTTP POST /api/metrics
        +-- FastAPI Backend
            +-- PostgreSQL
                +-- Svelte Dashboard
```

For a local demo, run the backend and dashboard on your main machine and run one or more agents locally or inside Ubuntu VirtualBox VMs.

## Run Backend and Dashboard

```bash
cp .env.example .env
docker compose up --build
```

Services:

- API: `http://localhost:8000`
- API docs: `http://localhost:8000/docs`
- Dashboard: `http://localhost:8080`
- PostgreSQL from host: `localhost:5433`

Check API health:

```bash
curl http://localhost:8000/health
```

Expected response:

```json
{"status":"ok"}
```

## Run Agent Locally

```bash
cd agent
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
AGENT_HOSTNAME=linux-demo-1 AGENT_API_URL=http://localhost:8000/api/metrics python agent.py
```

Run a second simulated server:

```bash
AGENT_HOSTNAME=linux-demo-2 AGENT_API_URL=http://localhost:8000/api/metrics python agent.py
```

Verify servers:

```bash
curl http://localhost:8000/api/servers
```

## Run Agent From Ubuntu VirtualBox

Set the VM network to **Bridged Adapter** so Ubuntu can reach the host machine.

On macOS, get your host IP:

```bash
ipconfig getifaddr en0
```

Inside Ubuntu:

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip curl
curl http://HOST_MAC_IP:8000/health
```

Then run the agent:

```bash
cd agent
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
AGENT_HOSTNAME=ubuntu-vm-1 AGENT_API_URL=http://HOST_MAC_IP:8000/api/metrics python agent.py
```

Replace `HOST_MAC_IP` with the IP address from `ipconfig`.

## Run Agent as systemd Service

Example Linux installation:

```bash
sudo mkdir -p /opt/linux-server-monitor
sudo cp -r agent /opt/linux-server-monitor/
sudo cp agent/config.example.yaml /etc/linux-server-monitor-agent.yaml
sudo cp agent/linux-server-monitor-agent.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now linux-server-monitor-agent
sudo systemctl status linux-server-monitor-agent
journalctl -u linux-server-monitor-agent -f
```

Edit `/etc/linux-server-monitor-agent.yaml` to point the agent to your backend:

```yaml
api_url: "http://HOST_IP:8000/api/metrics"
interval_seconds: 5
hostname: "ubuntu-vm-1"
```

## API Endpoints

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/health` | API health check |
| `POST` | `/api/metrics` | Receive metrics from an agent |
| `GET` | `/api/servers` | List known servers |
| `GET` | `/api/servers/{server_id}/latest` | Latest metrics for a server |
| `GET` | `/api/servers/{server_id}/metrics` | Historical metrics for a server |

## Manual Metric Ingestion Test

```bash
curl -X POST http://localhost:8000/api/metrics \
  -H "Content-Type: application/json" \
  -d '{
    "hostname": "manual-linux",
    "timestamp": "2026-05-26T12:00:00Z",
    "uptime_seconds": 12345,
    "cpu_percent": 12.5,
    "ram_total_mb": 8192,
    "ram_used_mb": 4096,
    "ram_percent": 50,
    "disk_total_gb": 256,
    "disk_used_gb": 100,
    "disk_percent": 39,
    "net_bytes_sent": 1000,
    "net_bytes_recv": 2000,
    "process_count": 180
  }'
```

## Linux Commands Related to Collected Metrics

- CPU and processes: `top`, `htop`, `ps aux`
- RAM: `free -m`
- Disk: `df -h`
- Network counters: `ip -s link`
- Services: `systemctl status linux-server-monitor-agent`
- Logs: `journalctl -u linux-server-monitor-agent`

## Development Tests

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
pip install -r agent/requirements.txt
python -m pytest tests -v
```

Dashboard build:

```bash
cd dashboard
npm install
npm run build
```