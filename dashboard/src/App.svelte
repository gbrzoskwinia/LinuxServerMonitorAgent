<script>
  import { onMount } from "svelte";
  import { Chart } from "chart.js/auto";
  import { fetchLatestMetric, fetchMetricHistory, fetchServers } from "./api";

  let servers = [];
  let selectedServerId = "";
  let latest = null;
  let error = "";
  let chartCanvas;
  let chart;

  async function loadServers() {
    servers = await fetchServers();
    if (!selectedServerId && servers.length > 0) {
      selectedServerId = String(servers[0].id);
    }
  }

  async function loadMetrics() {
    if (!selectedServerId) return;
    latest = await fetchLatestMetric(selectedServerId);
    const history = await fetchMetricHistory(selectedServerId);
    renderChart(history);
  }

  function renderChart(history) {
    if (!chartCanvas) return;

    const labels = history.map((item) => new Date(item.timestamp).toLocaleTimeString());
    const cpu = history.map((item) => item.cpu_percent);
    const ram = history.map((item) => item.ram_percent);
    const disk = history.map((item) => item.disk_percent);

    if (chart) chart.destroy();

    chart = new Chart(chartCanvas, {
      type: "line",
      data: {
        labels,
        datasets: [
          { label: "CPU %", data: cpu, borderColor: "#38bdf8", backgroundColor: "#38bdf822", tension: 0.35 },
          { label: "RAM %", data: ram, borderColor: "#a3e635", backgroundColor: "#a3e63522", tension: 0.35 },
          { label: "Disk %", data: disk, borderColor: "#fb7185", backgroundColor: "#fb718522", tension: 0.35 }
        ]
      },
      options: {
        responsive: true,
        plugins: {
          legend: {
            labels: { color: "#dbeafe" }
          }
        },
        scales: {
          x: {
            ticks: { color: "#8ba4c7" },
            grid: { color: "#1e3a5f" }
          },
          y: {
            min: 0,
            max: 100,
            ticks: { color: "#8ba4c7" },
            grid: { color: "#1e3a5f" }
          }
        }
      }
    });
  }

  async function refresh() {
    try {
      error = "";
      await loadServers();
      await loadMetrics();
    } catch (err) {
      error = err.message;
    }
  }

  onMount(() => {
    refresh();
    const interval = setInterval(refresh, 5000);
    return () => {
      clearInterval(interval);
      if (chart) chart.destroy();
    };
  });
</script>

<main class="page">
  <section class="hero">
    <div>
      <p class="eyebrow">Linux monitoring cockpit</p>
      <h1>Linux Server Monitor</h1>
      <p class="lead">Centralny podglad CPU, RAM, dysku, sieci i procesow z agentow dzialajacych na serwerach Linux.</p>
    </div>

    <div class="selector">
      <span>Monitored host</span>
      <select bind:value={selectedServerId} onchange={loadMetrics}>
        {#each servers as server}
          <option value={server.id}>{server.display_name} ({server.is_online ? "online" : "offline"})</option>
        {/each}
      </select>
    </div>
  </section>

  {#if error}
    <div class="error">{error}</div>
  {/if}

  {#if servers.length === 0 && !error}
    <section class="empty">
      <h2>No agents connected yet</h2>
      <p>Uruchom agenta z `AGENT_API_URL=http://localhost:8000/api/metrics`, a serwer pojawi sie tutaj automatycznie.</p>
    </section>
  {/if}

  {#if latest}
    <section class="cards">
      <article><span>CPU</span><strong>{latest.cpu_percent}%</strong></article>
      <article><span>RAM</span><strong>{latest.ram_percent}%</strong></article>
      <article><span>Disk</span><strong>{latest.disk_percent}%</strong></article>
      <article><span>Processes</span><strong>{latest.process_count}</strong></article>
    </section>
  {/if}

  <section class="panel">
    <div class="panel-title">
      <h2>Resource usage history</h2>
      <span>auto refresh: 5s</span>
    </div>
    <canvas bind:this={chartCanvas}></canvas>
  </section>
</main>
