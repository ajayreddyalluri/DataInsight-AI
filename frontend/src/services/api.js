
const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

async function fetchAPI(endpoint) {
  const response = await fetch(`${API_BASE_URL}${endpoint}`);

  if (!response.ok) {
    throw new Error(
      `Request failed: ${response.status} ${response.statusText}`
    );
  }

  return response.json();
}

export const checkBackendHealth = () =>
  fetchAPI("/health");

export const getDashboardSummary = () =>
  fetchAPI("/analytics/summary");

export const getStationAnalytics = () =>
  fetchAPI("/analytics/stations");

export const getDailyTrend = () =>
  fetchAPI("/analytics/trend");

export const getHighestDaily = () =>
  fetchAPI("/analytics/highest-daily");

export async function askAI(question) {
  const response = await fetch(`${API_BASE_URL}/ask`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ q: question }),
  });

  if (!response.ok) {
    throw new Error(`AI request failed: ${response.status}`);
  }

  return response.json();
}
