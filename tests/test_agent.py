from agent.agent import collect_metrics, load_config


def test_load_config_prefers_environment_variables(monkeypatch):
    monkeypatch.setenv("AGENT_API_URL", "http://example.test/api/metrics")
    monkeypatch.setenv("AGENT_INTERVAL_SECONDS", "9")
    monkeypatch.setenv("AGENT_HOSTNAME", "linux-env-host")

    config = load_config(None)

    assert config["api_url"] == "http://example.test/api/metrics"
    assert config["interval_seconds"] == 9
    assert config["hostname"] == "linux-env-host"


def test_collect_metrics_returns_linux_resource_payload():
    payload = collect_metrics("linux-test-host")

    assert payload["hostname"] == "linux-test-host"
    assert 0 <= payload["cpu_percent"] <= 100
    assert 0 <= payload["ram_percent"] <= 100
    assert 0 <= payload["disk_percent"] <= 100
    assert payload["uptime_seconds"] >= 0
    assert payload["process_count"] > 0
