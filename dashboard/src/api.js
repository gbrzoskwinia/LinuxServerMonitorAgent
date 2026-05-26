const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

export async function fetchServers() {
  const response = await fetch(`${API_BASE_URL}/api/servers`);
  if (!response.ok) throw new Error("Could not fetch servers");
  return response.json();
}

export async function fetchLatestMetric(serverId) {
  const response = await fetch(`${API_BASE_URL}/api/servers/${serverId}/latest`);
  if (!response.ok) throw new Error("Could not fetch latest metric");
  return response.json();
}

export async function fetchMetricHistory(serverId) {
  const response = await fetch(`${API_BASE_URL}/api/servers/${serverId}/metrics?limit=60`);
  if (!response.ok) throw new Error("Could not fetch metric history");
  return response.json();
}
