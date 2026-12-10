
import { useEffect, useState } from "react";

import {
  Activity,
  BrainCircuit,
  ChartNoAxesCombined,
  Database,
  LayoutDashboard,
  MapPin,
  RefreshCw,
  Send,
  ShieldCheck,
  Wind,
} from "lucide-react";

import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  BarChart,
  Bar,
} from "recharts";

import {
  checkBackendHealth,
  getDashboardSummary,
  getStationAnalytics,
  getDailyTrend,
  getHighestDaily,
  askAI,
} from "./services/api";

import "./App.css";

function formatDate(value) {
  if (!value) return "N/A";
  return String(value).slice(0, 10);
}

function formatNumber(value) {
  const number = Number(value);
  return Number.isFinite(number) ? number.toFixed(2) : "N/A";
}

function KPICard({ title, value, subtitle, icon: Icon }) {
  return (
    <div className="kpi-card">
      <div className="kpi-top">
        <span>{title}</span>
        <div className="kpi-icon">
          <Icon size={19} />
        </div>
      </div>
      <h2>{value}</h2>
      <p>{subtitle}</p>
    </div>
  );
}

function App() {
  const [summary, setSummary] = useState(null);
  const [stations, setStations] = useState([]);
  const [trend, setTrend] = useState([]);
  const [highestDaily, setHighestDaily] = useState(null);

  const [backendStatus, setBackendStatus] = useState("Checking");
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState("");

  const [question, setQuestion] = useState("");
  const [aiResult, setAiResult] = useState(null);
  const [asking, setAsking] = useState(false);
  const [aiError, setAiError] = useState("");

  async function loadDashboard(isRefresh = false) {
    if (isRefresh) {
      setRefreshing(true);
    } else {
      setLoading(true);
    }

    setError("");

    try {
      const [
        health,
        summaryData,
        stationData,
        trendData,
        highestData,
      ] = await Promise.all([
        checkBackendHealth(),
        getDashboardSummary(),
        getStationAnalytics(),
        getDailyTrend(),
        getHighestDaily(),
      ]);

      setBackendStatus(health.status || "Connected");
      setSummary(summaryData);
      setStations(stationData.stations || []);
      setTrend(trendData.trend || []);
      setHighestDaily(highestData.highest_daily?.[0] || null);
    } catch (err) {
      setBackendStatus("Disconnected");
      setError(err.message || "Unable to load analytics.");
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  }

  useEffect(() => {
    loadDashboard();
  }, []);

  async function handleAskAI(event) {
    event.preventDefault();

    if (!question.trim()) return;

    setAsking(true);
    setAiError("");
    setAiResult(null);

    try {
      const result = await askAI(question.trim());
      setAiResult(result);
    } catch (err) {
      setAiError(err.message || "Unable to contact the AI service.");
    } finally {
      setAsking(false);
    }
  }

  const trendChartData = trend.map((item) => ({
    date: formatDate(item.measurement_date),
    average: Number(item.avg_pm25),
    measurements: Number(item.total_measurements),
  }));

  const stationChartData = stations.map((station) => ({
    name: station.location_name,
    average: Number(station.weighted_avg_pm25),
    measurements: Number(station.total_measurements),
  }));

  if (loading) {
    return (
      <div className="loading-screen">
        <Activity size={34} />
        <h2>DataInsight AI</h2>
        <p>Loading your analytics...</p>
      </div>
    );
  }

  return (
    <div className="dashboard-layout">

      {/* SIDEBAR */}
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">
            <Wind size={24} />
          </div>
          <div>
            <h2>DataInsight</h2>
            <span>AI Analytics Platform</span>
          </div>
        </div>

        <div className="sidebar-label">WORKSPACE</div>

        <nav className="sidebar-nav">
          <a className="nav-link active" href="#overview">
            <LayoutDashboard size={18} />
            Dashboard
          </a>

          <a className="nav-link" href="#trends">
            <ChartNoAxesCombined size={18} />
            Air Quality Trends
          </a>

          <a className="nav-link" href="#stations">
            <MapPin size={18} />
            Monitoring Stations
          </a>

          <a className="nav-link" href="#ai-assistant">
            <BrainCircuit size={18} />
            AI Assistant
          </a>
        </nav>

        <div className="sidebar-bottom">
          <div className="pipeline-status">
            <ShieldCheck size={19} />
            <div>
              <strong>Data Pipeline</strong>
              <span>Analytics available</span>
            </div>
          </div>

          <p className="sidebar-version">DataInsight AI · v1.0.0</p>
        </div>
      </aside>

      {/* MAIN CONTENT */}
      <main className="main-content">

        <header className="topbar">
          <div>
            <p className="eyebrow">AIR QUALITY INTELLIGENCE</p>
            <h1>Analytics Dashboard</h1>
            <p className="page-description">
              Monitor air quality measurements and discover insights.
            </p>
          </div>

          <div className="topbar-actions">
            <div className={`connection-status ${
              backendStatus === "healthy" ||
              backendStatus === "Connected"
                ? "connected"
                : "disconnected"
            }`}>
              <span className="status-dot" />
              API {backendStatus}
            </div>

            <button
              className="refresh-button"
              onClick={() => loadDashboard(true)}
              disabled={refreshing}
            >
              <RefreshCw
                size={16}
                className={refreshing ? "spin" : ""}
              />
              {refreshing ? "Refreshing" : "Refresh"}
            </button>
          </div>
        </header>

        {error && (
          <div className="error-banner">
            <strong>Unable to load analytics.</strong>
            <span>{error}</span>
            <button onClick={() => loadDashboard(true)}>
              Try again
            </button>
          </div>
        )}

        {/* KPI SECTION */}
        <section id="overview" className="dashboard-section">
          <div className="section-heading">
            <div>
              <h2>Overview</h2>
              <p>Your air quality data at a glance.</p>
            </div>
            <span className="data-tag">
              <Database size={14} />
              Gold Analytics
            </span>
          </div>

          <div className="kpi-grid">
            <KPICard
              title="Monitoring Stations"
              value={summary?.total_stations ?? "--"}
              subtitle="Available stations"
              icon={MapPin}
            />

            <KPICard
              title="Total Measurements"
              value={
                summary?.total_measurements?.toLocaleString() ?? "--"
              }
              subtitle="Recorded observations"
              icon={Activity}
            />

            <KPICard
              title="Average PM2.5"
              value={
                summary
                  ? formatNumber(summary.overall_avg_pm25)
                  : "--"
              }
              subtitle="µg/m³ · Weighted average"
              icon={Wind}
            />

            <KPICard
              title="Data Coverage"
              value={summary?.days_of_data ?? "--"}
              subtitle="Days available"
              icon={ChartNoAxesCombined}
            />
          </div>
        </section>

        {/* HIGHEST READING */}
        <section className="highlight-card">
          <div className="highlight-icon">
            <Activity size={23} />
          </div>

          <div className="highlight-content">
            <span>HIGHEST DAILY PM2.5 AVERAGE</span>

            {highestDaily ? (
              <>
                <h2>{highestDaily.location_name}</h2>
                <p>
                  {formatDate(highestDaily.measurement_date)}
                  {" · "}
                  {highestDaily.measurement_count} measurements
                </p>
              </>
            ) : (
              <p>No highest daily record available.</p>
            )}
          </div>

          <div className="highlight-value">
            <strong>
              {highestDaily
                ? formatNumber(highestDaily.avg_pm25)
                : "--"}
            </strong>
            <span>µg/m³</span>
          </div>
        </section>

        {/* CHARTS */}
        <section id="trends" className="dashboard-section">
          <div className="section-heading">
            <div>
              <h2>Air Quality Trends</h2>
              <p>Daily average PM2.5 across the available data.</p>
            </div>
          </div>

          <div className="chart-grid">
            <div className="panel trend-panel">
              <div className="panel-heading">
                <div>
                  <h3>Daily PM2.5 Trend</h3>
                  <p>Average concentration · µg/m³</p>
                </div>
                <span className="chart-indicator">Daily</span>
              </div>

              <div className="chart-container">
                {trendChartData.length > 0 ? (
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart
                      data={trendChartData}
                      margin={{ top: 10, right: 15, left: 0, bottom: 5 }}
                    >
                      <CartesianGrid
                        stroke="#293447"
                        strokeDasharray="4 4"
                        vertical={false}
                      />
                      <XAxis
                        dataKey="date"
                        stroke="#8390a5"
                        tick={{ fontSize: 11 }}
                      />
                      <YAxis
                        stroke="#8390a5"
                        tick={{ fontSize: 11 }}
                        width={45}
                      />
                      <Tooltip
                        contentStyle={{
                          background: "#151e2e",
                          border: "1px solid #334155",
                          borderRadius: "9px",
                          color: "#fff",
                        }}
                      />
                      <Line
                        type="monotone"
                        dataKey="average"
                        name="Average PM2.5"
                        stroke="#38bdf8"
                        strokeWidth={3}
                        dot={{ fill: "#38bdf8", r: 4 }}
                        activeDot={{ r: 7 }}
                      />
                    </LineChart>
                  </ResponsiveContainer>
                ) : (
                  <p className="empty-state">No trend data available.</p>
                )}
              </div>
            </div>

            <div className="panel station-panel">
              <div className="panel-heading">
                <div>
                  <h3>Station Comparison</h3>
                  <p>Weighted average PM2.5</p>
                </div>
              </div>

              <div className="chart-container">
                {stationChartData.length > 0 ? (
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart
                      data={stationChartData}
                      layout="vertical"
                      margin={{ top: 5, right: 20, left: 10, bottom: 5 }}
                    >
                      <CartesianGrid
                        stroke="#293447"
                        strokeDasharray="4 4"
                        horizontal={false}
                      />
                      <XAxis
                        type="number"
                        stroke="#8390a5"
                        tick={{ fontSize: 11 }}
                      />
                      <YAxis
                        type="category"
                        dataKey="name"
                        stroke="#8390a5"
                        width={115}
                        tick={{ fontSize: 10 }}
                      />
                      <Tooltip
                        contentStyle={{
                          background: "#151e2e",
                          border: "1px solid #334155",
                          borderRadius: "9px",
                          color: "#fff",
                        }}
                      />
                      <Bar
                        dataKey="average"
                        name="Average PM2.5"
                        fill="#818cf8"
                        radius={[0, 5, 5, 0]}
                      />
                    </BarChart>
                  </ResponsiveContainer>
                ) : (
                  <p className="empty-state">No station data available.</p>
                )}
              </div>
            </div>
          </div>
        </section>

        {/* STATION TABLE */}
        <section id="stations" className="dashboard-section">
          <div className="section-heading">
            <div>
              <h2>Monitoring Stations</h2>
              <p>Station-level air quality performance.</p>
            </div>
          </div>

          <div className="panel table-panel">
            <div className="table-scroll">
              <table>
                <thead>
                  <tr>
                    <th>Station</th>
                    <th>Average PM2.5</th>
                    <th>Measurements</th>
                    <th>Data status</th>
                  </tr>
                </thead>

                <tbody>
                  {stations.map((station) => (
                    <tr key={station.location_id}>
                      <td>
                        <div className="station-name">
                          <MapPin size={16} />
                          {station.location_name}
                        </div>
                      </td>
                      <td>
                        {formatNumber(station.weighted_avg_pm25)}
                        {" µg/m³"}
                      </td>
                      <td>{station.total_measurements}</td>
                      <td>
                        <span className="table-status">Available</span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>

              {stations.length === 0 && (
                <p className="empty-state">No station records available.</p>
              )}
            </div>
          </div>
        </section>

        {/* AI ASSISTANT */}
        <section id="ai-assistant" className="dashboard-section">
          <div className="section-heading">
            <div>
              <h2>AI Data Assistant</h2>
              <p>Ask questions about your air quality dataset.</p>
            </div>
            <BrainCircuit size={25} className="assistant-heading-icon" />
          </div>

          <div className="panel ai-panel">
            <div className="ai-intro">
              <div className="ai-icon">
                <BrainCircuit size={24} />
              </div>
              <div>
                <h3>Ask DataInsight AI</h3>
                <p>
                  Explore your data using natural language.
                </p>
              </div>
            </div>

            <form className="ai-form" onSubmit={handleAskAI}>
              <input
                value={question}
                onChange={(event) => setQuestion(event.target.value)}
                placeholder="e.g. Which station has the highest average PM2.5?"
              />
              <button type="submit" disabled={asking || !question.trim()}>
                <Send size={17} />
                {asking ? "Thinking..." : "Ask AI"}
              </button>
            </form>

            {aiError && (
              <div className="ai-error">{aiError}</div>
            )}

            {aiResult && (
              <div className="ai-answer">
                <span className="answer-label">AI RESPONSE</span>
                <p>{aiResult.answer}</p>

                <div className="confidence">
                  <strong>Confidence:</strong>{" "}
                  {(
                    Number(aiResult.confidence || 0) * 100
                  ).toFixed(0)}%
                </div>

                <div className="sources">
                  <strong>Sources</strong>

                  {aiResult.sources?.length > 0 ? (
                    <ul>
                      {aiResult.sources.map((source, index) => (
                        <li key={index}>
                          {typeof source === "string"
                            ? source
                            : source.source ||
                              source.type ||
                              JSON.stringify(source)}
                        </li>
                      ))}
                    </ul>
                  ) : (
                    <p>No sources returned.</p>
                  )}
                </div>
              </div>
            )}
          </div>
        </section>

        <footer className="footer">
          DataInsight AI · Built with React, FastAPI, Apache Spark,
          DuckDB and Retrieval-Augmented Generation
        </footer>

      </main>
    </div>
  );
}

export default App;
