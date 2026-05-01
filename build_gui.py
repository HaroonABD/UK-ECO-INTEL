#!/usr/bin/env python3
"""Reads data_for_gui.json and writes the HTML GUI file."""
import json, os

data_path = os.path.join(os.path.dirname(__file__), 'data_for_gui.json')
out_path = os.path.join(os.path.dirname(__file__), 'UK_Economic_Intelligence_Dashboard.html')

with open(data_path) as f:
    raw = f.read()

html = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>UK Economic Intelligence Dashboard</title>
<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.min.js"></script>
<style>
  :root {
    --primary: #1C3F6E;
    --accent: #E8501A;
    --mid: #2E86AB;
    --green: #2E8B57;
    --warn: #F4A261;
    --light: #F5F7FA;
    --dark-text: #1a2332;
    --muted: #6b7a8d;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: 'Segoe UI', Arial, sans-serif; background: #EEF2F7; color: var(--dark-text); }

  /* HEADER */
  .header {
    background: linear-gradient(135deg, var(--primary) 0%, #2E5B9A 100%);
    color: white; padding: 20px 32px 16px;
    display: flex; align-items: center; justify-content: space-between;
    box-shadow: 0 2px 12px rgba(0,0,0,0.25);
  }
  .header h1 { font-size: 1.5rem; font-weight: 700; letter-spacing: 0.4px; }
  .header p { font-size: 0.82rem; color: #b8d0f8; margin-top: 3px; }
  .badge { background: var(--accent); color: white; font-size: 0.72rem; padding: 3px 10px; border-radius: 12px; font-weight: 600; }

  /* TABS */
  .tab-bar { background: white; display: flex; border-bottom: 2px solid #dce4ef; padding: 0 28px; }
  .tab { padding: 12px 22px; cursor: pointer; font-size: 0.88rem; font-weight: 600; color: var(--muted); border-bottom: 3px solid transparent; transition: all .2s; white-space: nowrap; }
  .tab:hover { color: var(--primary); }
  .tab.active { color: var(--primary); border-bottom-color: var(--accent); }

  /* MAIN CONTENT */
  .content { padding: 24px 28px; max-width: 1400px; margin: 0 auto; }
  .section { display: none; }
  .section.active { display: block; }

  /* KPI CARDS */
  .kpi-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(175px, 1fr)); gap: 14px; margin-bottom: 24px; }
  .kpi-card { background: white; border-radius: 10px; padding: 16px 18px; box-shadow: 0 1px 6px rgba(0,0,0,0.07); border-left: 4px solid var(--primary); }
  .kpi-card .val { font-size: 2rem; font-weight: 700; color: var(--primary); line-height: 1; }
  .kpi-card .lbl { font-size: 0.78rem; color: var(--muted); margin-top: 5px; font-weight: 500; }
  .kpi-card .sub { font-size: 0.72rem; color: #9aa3ad; margin-top: 2px; }
  .kpi-card.red { border-left-color: var(--accent); } .kpi-card.red .val { color: var(--accent); }
  .kpi-card.green { border-left-color: var(--green); } .kpi-card.green .val { color: var(--green); }
  .kpi-card.warn { border-left-color: var(--warn); } .kpi-card.warn .val { color: #c07a30; }

  /* CHARTS */
  .chart-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-bottom: 24px; }
  .chart-card { background: white; border-radius: 10px; padding: 18px 20px; box-shadow: 0 1px 6px rgba(0,0,0,0.07); }
  .chart-card.wide { grid-column: 1 / -1; }
  .chart-card h3 { font-size: 0.92rem; font-weight: 700; color: var(--primary); margin-bottom: 14px; padding-bottom: 8px; border-bottom: 1px solid #eef0f4; }
  .chart-wrap { position: relative; height: 280px; }
  .chart-wrap.tall { height: 360px; }

  /* REGION TABLE */
  .region-table { width: 100%; border-collapse: collapse; font-size: 0.83rem; }
  .region-table th { background: var(--primary); color: white; padding: 10px 14px; text-align: left; font-weight: 600; font-size: 0.8rem; }
  .region-table td { padding: 9px 14px; border-bottom: 1px solid #e8edf4; }
  .region-table tr:hover td { background: #f0f5ff; }
  .risk-badge { display: inline-block; padding: 2px 10px; border-radius: 10px; font-size: 0.74rem; font-weight: 700; }
  .risk-badge.High { background: #FFD0C0; color: #8B2500; }
  .risk-badge.Medium { background: #FFF3CD; color: #7B5800; }
  .risk-badge.Low { background: #D4EDDA; color: #155724; }

  /* FILTERS */
  .filters { display: flex; gap: 14px; align-items: center; flex-wrap: wrap; margin-bottom: 18px; }
  .filters label { font-size: 0.83rem; font-weight: 600; color: var(--muted); }
  .filters select, .filters input[type=range] { border: 1px solid #d0d8e4; border-radius: 6px; padding: 6px 10px; font-size: 0.83rem; background: white; color: var(--dark-text); cursor: pointer; }
  .range-labels { display: flex; justify-content: space-between; font-size: 0.75rem; color: var(--muted); }

  /* AI FORECAST */
  .forecast-info { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 12px; margin-bottom: 20px; }
  .forecast-card { background: linear-gradient(135deg, #1C3F6E, #2E5B9A); color: white; border-radius: 10px; padding: 16px 18px; }
  .forecast-card .val { font-size: 1.5rem; font-weight: 700; }
  .forecast-card .lbl { font-size: 0.78rem; color: #b8d0f8; margin-top: 4px; }

  /* FEATURE IMPORTANCE */
  .feat-bar-wrap { margin-bottom: 10px; }
  .feat-label { display: flex; justify-content: space-between; font-size: 0.82rem; margin-bottom: 3px; }
  .feat-bar-bg { background: #e8edf4; border-radius: 4px; height: 18px; }
  .feat-bar-fill { height: 100%; border-radius: 4px; background: linear-gradient(90deg, var(--mid), var(--primary)); transition: width 0.8s ease; }

  /* TOOLTIP */
  .info-tip { font-size: 0.78rem; color: var(--muted); font-style: italic; margin-top: 6px; }

  /* SCROLLABLE TABLE */
  .table-scroll { overflow-x: auto; border-radius: 8px; }

  @media (max-width: 800px) {
    .chart-grid { grid-template-columns: 1fr; }
    .chart-card.wide { grid-column: 1; }
    .header { flex-direction: column; align-items: flex-start; gap: 8px; }
  }
</style>
</head>
<body>

<div class="header">
  <div>
    <h1>&#127468;&#127463; UK Economic Intelligence Dashboard</h1>
    <p>Regional Cost of Living Analysis &amp; AI Forecasting Platform &nbsp;|&nbsp; Data: ONS 2011–2024 &nbsp;|&nbsp; Forecast: 2025–2026</p>
  </div>
  <span class="badge">Research Preview</span>
</div>

<div class="tab-bar">
  <div class="tab active" onclick="showTab('overview')">&#128200; Overview</div>
  <div class="tab" onclick="showTab('regional')">&#128205; Regional Analysis</div>
  <div class="tab" onclick="showTab('macro')">&#128240; Macro Trends</div>
  <div class="tab" onclick="showTab('ai')">&#129302; AI Forecast</div>
  <div class="tab" onclick="showTab('features')">&#128301; Model Insights</div>
</div>

<!-- ==================== TAB 1: OVERVIEW ==================== -->
<div id="tab-overview" class="section active content">
  <div class="kpi-grid">
    <div class="kpi-card"><div class="val" id="kpi-regions">9</div><div class="lbl">Regions Analysed</div><div class="sub">Complete case data</div></div>
    <div class="kpi-card red"><div class="val" id="kpi-highrisk">2</div><div class="lbl">High Risk Regions</div><div class="sub">Q3 2024 snapshot</div></div>
    <div class="kpi-card warn"><div class="val" id="kpi-inflation">2.6%</div><div class="lbl">Current Inflation</div><div class="sub">Nov 2024 (CPI)</div></div>
    <div class="kpi-card"><div class="val" id="kpi-unemp">4.4%</div><div class="lbl">Unemployment</div><div class="sub">Nov 2024</div></div>
    <div class="kpi-card green"><div class="val" id="kpi-wages">&#163;707</div><div class="lbl">Avg Weekly Wages</div><div class="sub">Record high</div></div>
    <div class="kpi-card red"><div class="val">11.1%</div><div class="lbl">Peak Inflation</div><div class="sub">Sep 2022 crisis peak</div></div>
  </div>

  <div class="chart-grid">
    <div class="chart-card">
      <h3>&#128205; Regional Stress Index — Q3 2024</h3>
      <div class="chart-wrap"><canvas id="chartStress"></canvas></div>
    </div>
    <div class="chart-card">
      <h3>&#128203; Risk Distribution by Region</h3>
      <div class="chart-wrap"><canvas id="chartRiskDist"></canvas></div>
    </div>
    <div class="chart-card wide">
      <h3>&#128200; UK National Unemployment &amp; Inflation Over Time</h3>
      <div class="chart-wrap"><canvas id="chartMacroOverview"></canvas></div>
    </div>
  </div>
</div>

<!-- ==================== TAB 2: REGIONAL ==================== -->
<div id="tab-regional" class="section content">
  <div class="filters">
    <label>Sort by:</label>
    <select id="sortBy" onchange="renderRegionalTable()">
      <option value="csi">Stress Index</option>
      <option value="unemployment">Unemployment</option>
      <option value="wages">Wages</option>
      <option value="housing">House Price</option>
    </select>
    <label>Risk filter:</label>
    <select id="riskFilter" onchange="renderRegionalTable()">
      <option value="all">All Risks</option>
      <option value="High Risk">High Risk</option>
      <option value="Medium Risk">Medium Risk</option>
      <option value="Low Risk">Low Risk</option>
    </select>
  </div>

  <div class="chart-grid">
    <div class="chart-card">
      <h3>&#128176; Weekly Wages by Region (&#163;/week)</h3>
      <div class="chart-wrap"><canvas id="chartWages"></canvas></div>
    </div>
    <div class="chart-card">
      <h3>&#127968; Average House Prices by Region</h3>
      <div class="chart-wrap"><canvas id="chartHousing"></canvas></div>
    </div>
    <div class="chart-card">
      <h3>&#128101; Unemployment Rate by Region (%)</h3>
      <div class="chart-wrap"><canvas id="chartUnemp"></canvas></div>
    </div>
    <div class="chart-card">
      <h3>&#9888;&#65039; Cost Stress Index Comparison</h3>
      <div class="chart-wrap"><canvas id="chartCSI"></canvas></div>
    </div>
  </div>

  <div class="chart-card" style="margin-bottom:20px">
    <h3>&#128203; Regional Data Table</h3>
    <div class="table-scroll">
      <table class="region-table" id="regionTable">
        <thead><tr>
          <th>Region</th><th>Stress Index</th><th>Risk Level</th><th>AI Predicted Risk</th>
          <th>Unemployment</th><th>Wages (&#163;/wk)</th><th>House Price</th><th>Housing Growth %</th>
        </tr></thead>
        <tbody id="regionTbody"></tbody>
      </table>
    </div>
  </div>
</div>

<!-- ==================== TAB 3: MACRO TRENDS ==================== -->
<div id="tab-macro" class="section content">
  <div class="filters">
    <label>Time Period:</label>
    <select id="macroRange" onchange="renderMacroCharts()">
      <option value="all">Full Period (2011–2024)</option>
      <option value="pre">Pre-COVID (2011–2019)</option>
      <option value="covid">COVID Period (2020–2021)</option>
      <option value="crisis">Cost of Living Crisis (2022–2023)</option>
      <option value="recent">Recent (2023–2024)</option>
    </select>
  </div>
  <div class="chart-grid">
    <div class="chart-card wide">
      <h3>&#128200; Unemployment Rate (%) — Monthly</h3>
      <div class="chart-wrap"><canvas id="chartUnempFull"></canvas></div>
    </div>
    <div class="chart-card wide">
      <h3>&#128200; CPI Inflation (%) — Monthly</h3>
      <div class="chart-wrap"><canvas id="chartInflFull"></canvas></div>
    </div>
    <div class="chart-card">
      <h3>&#128176; Weekly Wages (&#163;) — Monthly</h3>
      <div class="chart-wrap"><canvas id="chartWagesFull"></canvas></div>
    </div>
    <div class="chart-card">
      <h3>&#127968; House Price Index — Monthly</h3>
      <div class="chart-wrap"><canvas id="chartHousingFull"></canvas></div>
    </div>
  </div>
</div>

<!-- ==================== TAB 4: AI FORECAST ==================== -->
<div id="tab-ai" class="section content">
  <div class="forecast-info">
    <div class="forecast-card"><div class="val">Medium Risk</div><div class="lbl">Predicted national outlook 2025–2026</div></div>
    <div class="forecast-card" style="background: linear-gradient(135deg,#2E8B57,#1a5e3a)"><div class="val">71 / 72</div><div class="lbl">Quarters forecast as Medium Risk</div></div>
    <div class="forecast-card" style="background: linear-gradient(135deg,#E8501A,#c03a0f)"><div class="val">23.8%</div><div class="lbl">Top predictor: Unemployment Change</div></div>
    <div class="forecast-card" style="background: linear-gradient(135deg,#F4A261,#c07a30)"><div class="val">2025–2026</div><div class="lbl">Forecast horizon (8 quarters)</div></div>
  </div>

  <div class="chart-grid">
    <div class="chart-card wide">
      <h3>&#128200; UK National Stress: Historical Trend + AI Forecast</h3>
      <div class="chart-wrap tall"><canvas id="chartForecastNational"></canvas></div>
    </div>
    <div class="chart-card wide">
      <h3>&#128205; Regional Forecast 2025–2026 (AI Predicted Stress)</h3>
      <div class="chart-wrap"><canvas id="chartForecastRegional"></canvas></div>
    </div>
  </div>

  <div class="chart-card">
    <h3>&#128205; Select Region to Explore Forecast vs Historical Trend</h3>
    <div class="filters">
      <label>Region:</label>
      <select id="forecastRegion" onchange="renderRegionForecast()">
        <option value="North East">North East</option>
        <option value="North West">North West</option>
        <option value="Yorkshire and The Humber">Yorkshire and The Humber</option>
        <option value="East Midlands">East Midlands</option>
        <option value="West Midlands">West Midlands</option>
        <option value="East">East</option>
        <option value="South East">South East</option>
        <option value="South West">South West</option>
        <option value="Scotland">Scotland</option>
      </select>
    </div>
    <div class="chart-wrap tall"><canvas id="chartRegionDetail"></canvas></div>
  </div>
</div>

<!-- ==================== TAB 5: MODEL INSIGHTS ==================== -->
<div id="tab-features" class="section content">
  <div class="chart-grid">
    <div class="chart-card">
      <h3>&#128301; Feature Importance — Random Forest Model</h3>
      <div id="featBars"></div>
      <p class="info-tip">Higher importance = stronger predictor of cost of living stress. Change-based variables dominate over static levels.</p>
    </div>
    <div class="chart-card">
      <h3>&#127937; Feature Importance Chart</h3>
      <div class="chart-wrap"><canvas id="chartFeatures"></canvas></div>
    </div>
  </div>

  <div class="chart-card" style="margin-bottom:20px">
    <h3>&#128196; Methodology Summary</h3>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:18px;margin-top:10px">
      <div>
        <p style="font-weight:700;color:var(--primary);font-size:0.9rem;margin-bottom:8px">Algorithm</p>
        <p style="font-size:0.85rem;line-height:1.6;color:#444">Random Forest Classifier trained on quarterly regional observations. Input features include 9 engineered variables combining raw economic indicators with growth rates and z-scores. The model outputs both a risk classification (High/Medium/Low) and a continuous stress score regression.</p>
      </div>
      <div>
        <p style="font-weight:700;color:var(--primary);font-size:0.9rem;margin-bottom:8px">Cost Stress Index</p>
        <p style="font-size:0.85rem;line-height:1.6;color:#444">A composite z-score weighted across inflation pressure, unemployment change, housing growth, and wages growth (inverted). Thresholds: &gt;0.5 = High Risk, −0.5 to 0.5 = Medium Risk, &lt;−0.5 = Low Risk. Constructed to enable consistent cross-regional and cross-temporal comparison.</p>
      </div>
      <div>
        <p style="font-weight:700;color:var(--primary);font-size:0.9rem;margin-bottom:8px">Data Coverage</p>
        <p style="font-size:0.85rem;line-height:1.6;color:#444">167 monthly national observations (2011–2024) and 468 quarterly regional data points across 9 UK regions. Complete case analysis used throughout — regions with missing unemployment, wages, or housing data were excluded from model training to prevent bias.</p>
      </div>
      <div>
        <p style="font-weight:700;color:var(--primary);font-size:0.9rem;margin-bottom:8px">Forecast Approach</p>
        <p style="font-size:0.85rem;line-height:1.6;color:#444">2025–2026 projections generated by extrapolating individual feature trends using ARIMA-style smoothing, then feeding projected features into the trained Random Forest model. National forecast aggregated from region-level predictions. Forecast horizon: 8 quarters (Q1 2025 – Q4 2026).</p>
      </div>
    </div>
  </div>
</div>

<script>
const DATA = ''' + raw + ''';

// ============================================================
// UTILITIES
// ============================================================
function riskColor(risk) {
  if (risk === 'High Risk') return '#E8501A';
  if (risk === 'Medium Risk') return '#F4A261';
  return '#2E8B57';
}
function riskBg(risk) {
  if (risk === 'High Risk') return 'rgba(232,80,26,0.12)';
  if (risk === 'Medium Risk') return 'rgba(244,162,97,0.12)';
  return 'rgba(46,139,87,0.12)';
}
function riskClass(risk) { return risk.split(' ')[0]; }

const REGION_COLORS = {
  'North East': '#E8501A', 'North West': '#1C3F6E', 'Yorkshire and The Humber': '#2E86AB',
  'East Midlands': '#F4A261', 'West Midlands': '#9B59B6', 'East': '#2E8B57',
  'South East': '#E74C3C', 'South West': '#16A085', 'Scotland': '#F39C12',
};

let charts = {};
function destroyChart(id) { if (charts[id]) { charts[id].destroy(); delete charts[id]; } }

// ============================================================
// TAB SWITCHING
// ============================================================
function showTab(name) {
  document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
  document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
  document.getElementById('tab-'+name).classList.add('active');
  event.target.classList.add('active');
  if (name === 'macro') renderMacroCharts();
  if (name === 'ai') { renderForecastCharts(); renderRegionForecast(); }
  if (name === 'features') renderFeatureImportance();
  if (name === 'regional') renderRegionalCharts();
}

// ============================================================
// OVERVIEW TAB
// ============================================================
function initOverview() {
  const snap = DATA.snapshot;
  const highRisk = snap.filter(r => r.risk === 'High Risk').length;
  document.getElementById('kpi-highrisk').textContent = highRisk;
  document.getElementById('kpi-regions').textContent = snap.length;

  // Stress Index bar chart
  const sorted = [...snap].sort((a,b) => a.csi - b.csi);
  destroyChart('chartStress');
  charts['chartStress'] = new Chart(document.getElementById('chartStress'), {
    type: 'bar',
    data: {
      labels: sorted.map(r => r.region),
      datasets: [{
        data: sorted.map(r => r.csi),
        backgroundColor: sorted.map(r => riskBg(r.risk)),
        borderColor: sorted.map(r => riskColor(r.risk)),
        borderWidth: 2, borderRadius: 4,
      }]
    },
    options: {
      indexAxis: 'y', responsive: true, maintainAspectRatio: false,
      plugins: { legend: { display: false }, tooltip: { callbacks: {
        label: ctx => ` CSI: ${ctx.raw.toFixed(3)} — ${sorted[ctx.dataIndex].risk}`
      }}},
      scales: {
        x: { grid: { color: '#eef0f4' }, ticks: { font: { size: 10 } } },
        y: { ticks: { font: { size: 10 } } }
      }
    }
  });

  // Risk donut
  const riskCounts = {High: 0, Medium: 0, Low: 0};
  snap.forEach(r => {
    if (r.risk === 'High Risk') riskCounts.High++;
    else if (r.risk === 'Medium Risk') riskCounts.Medium++;
    else riskCounts.Low++;
  });
  destroyChart('chartRiskDist');
  charts['chartRiskDist'] = new Chart(document.getElementById('chartRiskDist'), {
    type: 'doughnut',
    data: {
      labels: ['High Risk', 'Medium Risk', 'Low Risk'],
      datasets: [{ data: [riskCounts.High, riskCounts.Medium, riskCounts.Low],
        backgroundColor: ['#E8501A', '#F4A261', '#2E8B57'],
        borderWidth: 3, borderColor: 'white', hoverOffset: 8 }]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { position: 'right', labels: { font: { size: 11 }, padding: 14 } },
        tooltip: { callbacks: { label: ctx => ` ${ctx.label}: ${ctx.raw} region${ctx.raw>1?'s':''}` }}}
    }
  });

  // Macro overview
  const macro = DATA.macro;
  const labels = macro.map(m => m.date.slice(0,7));
  destroyChart('chartMacroOverview');
  charts['chartMacroOverview'] = new Chart(document.getElementById('chartMacroOverview'), {
    type: 'line',
    data: {
      labels,
      datasets: [
        { label: 'Unemployment %', data: macro.map(m => m.unemployment), borderColor: '#1C3F6E', backgroundColor: 'rgba(28,63,110,0.08)', fill: true, tension: 0.3, pointRadius: 0, borderWidth: 2 },
        { label: 'Inflation %', data: macro.map(m => m.inflation), borderColor: '#E8501A', backgroundColor: 'rgba(232,80,26,0.08)', fill: true, tension: 0.3, pointRadius: 0, borderWidth: 2 },
      ]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { labels: { font: { size: 10 } } } },
      scales: {
        x: { ticks: { maxTicksLimit: 14, font: { size: 9 } }, grid: { display: false } },
        y: { grid: { color: '#eef0f4' }, ticks: { font: { size: 10 } } }
      }
    }
  });
}

// ============================================================
// REGIONAL TAB
// ============================================================
function renderRegionalTable() {
  const sort = document.getElementById('sortBy').value;
  const filter = document.getElementById('riskFilter').value;
  let data = [...DATA.snapshot];
  if (filter !== 'all') data = data.filter(r => r.risk === filter);
  data.sort((a,b) => {
    if (sort === 'wages' || sort === 'housing') return b[sort] - a[sort];
    return b.csi - a.csi;
  });
  const tbody = document.getElementById('regionTbody');
  tbody.innerHTML = data.map(r => `
    <tr>
      <td style="font-weight:600">${r.region}</td>
      <td style="font-weight:700;color:${riskColor(r.risk)}">${r.csi.toFixed(3)}</td>
      <td><span class="risk-badge ${riskClass(r.risk)}">${r.risk}</span></td>
      <td><span class="risk-badge ${riskClass(r.predicted_risk)}">${r.predicted_risk}</span></td>
      <td>${r.unemployment.toFixed(1)}%</td>
      <td>£${r.wages.toFixed(0)}</td>
      <td>£${r.housing.toLocaleString()}</td>
      <td style="color:${r.housing_growth > 0 ? '#2E8B57' : '#E8501A'}">${r.housing_growth > 0 ? '+' : ''}${r.housing_growth.toFixed(2)}%</td>
    </tr>`).join('');
}

function renderRegionalCharts() {
  const snap = [...DATA.snapshot].sort((a,b) => b.wages - a.wages);
  const labels = snap.map(r => r.region);
  const bgColors = snap.map(r => riskColor(r.risk));

  destroyChart('chartWages');
  charts['chartWages'] = new Chart(document.getElementById('chartWages'), {
    type: 'bar',
    data: { labels, datasets: [{ label: 'Wages £/wk', data: snap.map(r => r.wages), backgroundColor: '#2E8B57', borderRadius: 5 }] },
    options: { responsive: true, maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: { x: { ticks: { font: { size: 9 } } }, y: { grid: { color: '#eef0f4' } } }
    }
  });

  const hsorted = [...DATA.snapshot].sort((a,b) => b.housing - a.housing);
  destroyChart('chartHousing');
  charts['chartHousing'] = new Chart(document.getElementById('chartHousing'), {
    type: 'bar',
    data: { labels: hsorted.map(r => r.region), datasets: [{ label: 'House Price', data: hsorted.map(r => r.housing), backgroundColor: '#1C3F6E', borderRadius: 5 }] },
    options: { responsive: true, maintainAspectRatio: false,
      plugins: { legend: { display: false }, tooltip: { callbacks: { label: ctx => ` £${ctx.raw.toLocaleString()}` }}},
      scales: { x: { ticks: { font: { size: 9 } } }, y: { grid: { color: '#eef0f4' }, ticks: { callback: v => '£'+(v/1000).toFixed(0)+'k' } } }
    }
  });

  const usorted = [...DATA.snapshot].sort((a,b) => b.unemployment - a.unemployment);
  destroyChart('chartUnemp');
  charts['chartUnemp'] = new Chart(document.getElementById('chartUnemp'), {
    type: 'bar',
    data: { labels: usorted.map(r => r.region), datasets: [{ label: 'Unemployment %', data: usorted.map(r => r.unemployment), backgroundColor: '#E8501A', borderRadius: 5 }] },
    options: { responsive: true, maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: { x: { ticks: { font: { size: 9 } } }, y: { grid: { color: '#eef0f4' } } }
    }
  });

  const csorted = [...DATA.snapshot].sort((a,b) => a.csi - b.csi);
  destroyChart('chartCSI');
  charts['chartCSI'] = new Chart(document.getElementById('chartCSI'), {
    type: 'bar',
    data: { labels: csorted.map(r => r.region), datasets: [{ label: 'Stress Index', data: csorted.map(r => r.csi), backgroundColor: csorted.map(r => riskColor(r.risk)), borderRadius: 5 }] },
    options: {
      indexAxis: 'y', responsive: true, maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: { x: { grid: { color: '#eef0f4' } }, y: { ticks: { font: { size: 9 } } } }
    }
  });

  renderRegionalTable();
}

// ============================================================
// MACRO TRENDS TAB
// ============================================================
function renderMacroCharts() {
  const range = document.getElementById('macroRange').value;
  let macro = DATA.macro;
  const filters = { pre: ['2011-01','2020-01'], covid: ['2020-01','2022-01'], crisis: ['2022-01','2024-01'], recent: ['2023-01','2025-01'] };
  if (filters[range]) {
    const [s, e] = filters[range];
    macro = macro.filter(m => m.date >= s && m.date < e);
  }
  const labels = macro.map(m => m.date.slice(0,7));

  const makeChart = (id, label, key, color) => {
    destroyChart(id);
    charts[id] = new Chart(document.getElementById(id), {
      type: 'line',
      data: { labels, datasets: [{ label, data: macro.map(m => m[key]), borderColor: color, backgroundColor: color+'18', fill: true, tension: 0.3, pointRadius: 0, borderWidth: 2.5 }] },
      options: {
        responsive: true, maintainAspectRatio: false,
        plugins: { legend: { labels: { font: { size: 10 } } } },
        scales: {
          x: { ticks: { maxTicksLimit: 16, font: { size: 9 } }, grid: { display: false } },
          y: { grid: { color: '#eef0f4' }, ticks: { font: { size: 10 } } }
        }
      }
    });
  };
  makeChart('chartUnempFull', 'Unemployment %', 'unemployment', '#1C3F6E');
  makeChart('chartInflFull', 'Inflation (CPI) %', 'inflation', '#E8501A');
  makeChart('chartWagesFull', 'Weekly Wages £', 'wages', '#2E8B57');
  makeChart('chartHousingFull', 'House Price Index', 'housing', '#F4A261');
}

// ============================================================
// AI FORECAST TAB
// ============================================================
function renderForecastCharts() {
  // National forecast + historical
  const histStress = DATA.stress;
  const national_hist = {};
  histStress.forEach(d => { if (!national_hist[d.date]) national_hist[d.date] = []; national_hist[d.date].push(d.stress); });
  const hist_dates = Object.keys(national_hist).sort();
  const hist_avg = hist_dates.map(d => national_hist[d].reduce((a,b)=>a+b,0)/national_hist[d].length);

  const future = DATA.future_uk;
  const all_dates = [...hist_dates, ...future.map(f => f.date)];
  const hist_padded = [...hist_avg, ...future.map(() => null)];
  const future_padded = [...hist_dates.map(() => null), ...future.map(f => f.stress)];

  destroyChart('chartForecastNational');
  charts['chartForecastNational'] = new Chart(document.getElementById('chartForecastNational'), {
    type: 'line',
    data: {
      labels: all_dates.map(d => d.slice(0,7)),
      datasets: [
        { label: 'Historical Avg Stress', data: hist_padded, borderColor: '#1C3F6E', backgroundColor: 'rgba(28,63,110,0.08)', fill: true, tension: 0.3, pointRadius: 0, borderWidth: 2 },
        { label: 'AI Predicted Stress (2025–2026)', data: future_padded, borderColor: '#E8501A', backgroundColor: 'rgba(232,80,26,0.12)', fill: true, tension: 0.3, pointRadius: 4, pointBorderColor: '#E8501A', borderWidth: 2.5, borderDash: [6,3] }
      ]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { labels: { font: { size: 10 } } } },
      scales: {
        x: { ticks: { maxTicksLimit: 16, font: { size: 9 } }, grid: { display: false } },
        y: { grid: { color: '#eef0f4' }, ticks: { font: { size: 10 } } }
      }
    }
  });

  // Regional forecast bar - average 2025-2026
  const regFuture = {};
  DATA.future_regional.forEach(d => {
    if (!regFuture[d.region]) regFuture[d.region] = [];
    regFuture[d.region].push(d.stress);
  });
  const regNames = Object.keys(regFuture).sort((a,b) => {
    const avgA = regFuture[a].reduce((x,y)=>x+y,0)/regFuture[a].length;
    const avgB = regFuture[b].reduce((x,y)=>x+y,0)/regFuture[b].length;
    return avgB - avgA;
  });
  const regAvg = regNames.map(r => regFuture[r].reduce((x,y)=>x+y,0)/regFuture[r].length);

  destroyChart('chartForecastRegional');
  charts['chartForecastRegional'] = new Chart(document.getElementById('chartForecastRegional'), {
    type: 'bar',
    data: {
      labels: regNames,
      datasets: [{ label: 'Avg Predicted Stress 2025–2026', data: regAvg.map(v => Math.round(v*1000)/1000),
        backgroundColor: regNames.map(r => REGION_COLORS[r] || '#2E86AB'), borderRadius: 5 }]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        x: { ticks: { font: { size: 9 } } },
        y: { grid: { color: '#eef0f4' }, ticks: { font: { size: 10 } } }
      }
    }
  });
}

function renderRegionForecast() {
  const region = document.getElementById('forecastRegion').value;
  const hist = DATA.stress.filter(d => d.region === region).sort((a,b) => a.date > b.date ? 1 : -1);
  const fut = DATA.future_regional.filter(d => d.region === region).sort((a,b) => a.date > b.date ? 1 : -1);

  const all_dates = [...hist.map(d => d.date), ...fut.map(d => d.date)];
  const hist_padded = [...hist.map(d => d.stress), ...fut.map(() => null)];
  const fut_padded = [...hist.map(() => null), ...fut.map(d => d.stress)];

  destroyChart('chartRegionDetail');
  charts['chartRegionDetail'] = new Chart(document.getElementById('chartRegionDetail'), {
    type: 'line',
    data: {
      labels: all_dates.map(d => d.slice(0,7)),
      datasets: [
        { label: `${region} — Historical Stress`, data: hist_padded, borderColor: REGION_COLORS[region] || '#1C3F6E', backgroundColor: (REGION_COLORS[region] || '#1C3F6E')+'15', fill: true, tension: 0.3, pointRadius: 0, borderWidth: 2 },
        { label: `${region} — AI Forecast`, data: fut_padded, borderColor: '#E8501A', backgroundColor: 'rgba(232,80,26,0.12)', fill: true, tension: 0.3, pointRadius: 4, borderWidth: 2.5, borderDash: [6,3] }
      ]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { labels: { font: { size: 10 } } } },
      scales: {
        x: { ticks: { maxTicksLimit: 20, font: { size: 9 } }, grid: { display: false } },
        y: { grid: { color: '#eef0f4' }, ticks: { font: { size: 10 } } }
      }
    }
  });
}

// ============================================================
// FEATURE IMPORTANCE TAB
// ============================================================
function renderFeatureImportance() {
  const feats = [...DATA.features].sort((a,b) => b.importance - a.importance);
  const container = document.getElementById('featBars');
  container.innerHTML = feats.map(f => `
    <div class="feat-bar-wrap">
      <div class="feat-label"><span style="font-weight:600;color:#1C3F6E">${f.feature.replace(/_/g,' ')}</span><span style="font-weight:700;color:#E8501A">${f.importance.toFixed(1)}%</span></div>
      <div class="feat-bar-bg"><div class="feat-bar-fill" style="width:${f.importance/feats[0].importance*100}%"></div></div>
    </div>`).join('');

  destroyChart('chartFeatures');
  charts['chartFeatures'] = new Chart(document.getElementById('chartFeatures'), {
    type: 'pie',
    data: {
      labels: feats.map(f => f.feature.replace(/_/g,' ')),
      datasets: [{ data: feats.map(f => f.importance),
        backgroundColor: ['#1C3F6E','#2E86AB','#2E8B57','#F4A261','#E8501A','#9B59B6','#16A085','#E74C3C','#F39C12'],
        borderWidth: 2, borderColor: 'white', hoverOffset: 8 }]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { position: 'right', labels: { font: { size: 10 }, padding: 10 } },
        tooltip: { callbacks: { label: ctx => ` ${ctx.label}: ${ctx.raw.toFixed(1)}%` }}}
    }
  });
}

// ============================================================
// INIT
// ============================================================
document.addEventListener('DOMContentLoaded', () => {
  initOverview();
  renderRegionalCharts();
  renderMacroCharts();
});
</script>
</body>
</html>'''

with open(out_path, 'w', encoding='utf-8') as f:
    f.write(html)

print(f"GUI written to {out_path}")
print(f"File size: {os.path.getsize(out_path):,} bytes")
