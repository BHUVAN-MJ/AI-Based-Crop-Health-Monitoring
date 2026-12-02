let marketChartInstance = null;
let latestMarketData = null;
let currentMarketFilters = {
  crop: "Tomato",
  state: "",
  district: "",
  market: ""
};
let allCropsCurrentState = "";

async function initMarketFilters() {
  const cropEl = document.getElementById("market-crop-dropdown");
  if (cropEl && cropEl.value) {
    currentMarketFilters.crop = cropEl.value;
  }
  await loadAllCropsDashboard();
  await fetchMarketPrediction();
}

async function refreshAllCropsDashboard() {
  await loadAllCropsDashboard();
}

async function loadAllCropsDashboard(stateName = "") {
  const spinner = document.getElementById("all-crops-loading-spinner");
  const container = document.getElementById("all-crops-table-container");
  const loadingText = document.getElementById("all-crops-loading-text");
  const searchInput = document.getElementById("all-crops-table-search");
  if (searchInput) searchInput.value = "";

  if (spinner) spinner.classList.remove("d-none");
  if (container) container.classList.add("d-none");
  if (loadingText) {
    loadingText.textContent = "Loading multi-crop price intelligence and forecasting models...";
  }

  try {
    let url = "/api/market/all-crops";
    if (stateName) {
      url += `?state=${encodeURIComponent(stateName)}`;
    }
    const resp = await fetch(url);
    const res = await resp.json();
    if (res.success && res.data && res.data.crops) {
      renderAllCropsDashboard(res.data.crops, res.data.state_filter);
    }
  } catch (err) {
    console.warn("Failed to load all crops market dashboard:", err);
  } finally {
    if (spinner) spinner.classList.add("d-none");
    if (container) container.classList.remove("d-none");
  }
}

function renderAllCropsDashboard(crops, stateFilterLabel) {
  const tbody = document.getElementById("all-crops-market-tbody");
  const scopeBadge = document.getElementById("all-crops-scope-badge");
  const emptyMsg = document.getElementById("all-crops-empty-msg");
  if (!tbody) return;
  tbody.innerHTML = "";

  if (scopeBadge) {
    if (stateFilterLabel === "All States" || allCropsCurrentState === "all") {
      scopeBadge.textContent = `All States (${crops.length} Crop Records)`;
      scopeBadge.className = "badge bg-primary text-white border";
    } else if (allCropsCurrentState) {
      scopeBadge.textContent = `${allCropsCurrentState} (${crops.length} Crops)`;
      scopeBadge.className = "badge bg-success text-white border";
    } else {
      scopeBadge.textContent = "All 9 Supported Crops";
      scopeBadge.className = "badge bg-light text-dark border";
    }
  }

  if (!crops || crops.length === 0) {
    if (emptyMsg) emptyMsg.classList.remove("d-none");
    return;
  }
  if (emptyMsg) emptyMsg.classList.add("d-none");

  const cropIcons = {
    "Tomato": "🍅",
    "Potato": "🥔",
    "Corn (Maize)": "🌽",
    "Rice (Paddy)": "🌾",
    "Wheat": "🌾",
    "Bell Pepper": "🫑",
    "Cotton": "🌱",
    "Apple": "🍎",
    "Grape": "🍇"
  };

  crops.forEach(c => {
    const tr = document.createElement("tr");
    tr.className = "all-crops-row";
    tr.dataset.search = `${c.crop_name} ${c.recommendation || ''}`.toLowerCase();

    const icon = cropIcons[c.crop_name] || "🌿";

    // Format date nicely
    let formattedDate = c.latest_date;
    try {
      if (c.latest_date && c.latest_date !== "-") {
        const parts = c.latest_date.split("-");
        if (parts.length === 3) {
          const d = new Date(parts[0], parts[1] - 1, parts[2]);
          formattedDate = d.toLocaleDateString("en-GB", { day: "2-digit", month: "short", year: "numeric" });
        }
      }
    } catch (_) {}

    const formatChangeBadge = (pct) => {
      if (pct === undefined || pct === null) return "";
      const val = Number(pct);
      const isPositive = val >= 0;
      const badgeCls = isPositive ? "bg-success-subtle text-success border border-success-subtle" : "bg-danger-subtle text-danger border border-danger-subtle";
      const sign = isPositive ? "+" : "";
      return `<span class="badge ${badgeCls} ms-1">${sign}${val.toFixed(1)}%</span>`;
    };

    let advisoryCls = "bg-primary-subtle text-primary border border-primary-subtle";
    const recLower = (c.recommendation || "").toLowerCase();
    if (recLower.includes("sell")) {
      advisoryCls = "bg-warning-subtle text-warning-emphasis border border-warning-subtle";
    } else if (recLower.includes("hold") || recLower.includes("wait")) {
      advisoryCls = "bg-success-subtle text-success border border-success-subtle";
    } else if (recLower.includes("no local data")) {
      advisoryCls = "bg-secondary-subtle text-secondary border";
    }

    const d3 = c.day_3 || {};
    const d7 = c.day_7 || {};
    const d10 = c.day_10 || {};

    const priceDisplay = (Number(c.modal_price) > 0)
      ? `₹${Number(c.modal_price).toLocaleString()}`
      : `<span class="text-muted">N/A</span>`;

    const d3Display = (Number(d3.price) > 0)
      ? `<div class="fw-bold text-primary">₹${Number(d3.price || 0).toLocaleString(undefined, {minimumFractionDigits: 1, maximumFractionDigits: 1})}</div>
         <small>${formatChangeBadge(d3.change_pct)}</small>`
      : `<span class="text-muted">N/A</span>`;

    const d7Display = (Number(d7.price) > 0)
      ? `<div class="fw-bold text-primary">₹${Number(d7.price || 0).toLocaleString(undefined, {minimumFractionDigits: 1, maximumFractionDigits: 1})}</div>
         <small>${formatChangeBadge(d7.change_pct)}</small>`
      : `<span class="text-muted">N/A</span>`;

    const d10Display = (Number(d10.price) > 0)
      ? `<div class="fw-bold text-primary">₹${Number(d10.price || 0).toLocaleString(undefined, {minimumFractionDigits: 1, maximumFractionDigits: 1})}</div>
         <small>${formatChangeBadge(d10.change_pct)}</small>`
      : `<span class="text-muted">N/A</span>`;

    const escapedCrop = escapeHtml(c.crop_name);
    const escapedState = escapeHtml(c.state || "");

    tr.innerHTML = `
      <td class="ps-3">
        <div class="d-flex align-items-center gap-2">
          <span style="font-size: 1.3rem;">${icon}</span>
          <div>
            <strong class="text-dark d-block">${escapedCrop}</strong>
            <small class="text-muted">₹ / Quintal</small>
          </div>
        </div>
      </td>
      <td class="text-end">
        <span class="fw-bold text-dark fs-6">${priceDisplay}</span>
      </td>
      <td class="text-end">${d3Display}</td>
      <td class="text-end">${d7Display}</td>
      <td class="text-end">${d10Display}</td>
      <td class="text-center">
        <span class="badge bg-light text-dark border">${formattedDate}</span>
      </td>
      <td class="text-center">
        <span class="badge ${advisoryCls} py-1 px-2">${escapeHtml(c.recommendation)}</span>
      </td>
      <td class="text-center pe-3">
        <button class="btn btn-sm btn-outline-success py-1 px-2 fw-bold" 
                onclick="selectCropFromAllCropsTable('${escapedCrop}');" 
                title="View in-depth analysis and market charts for ${escapedCrop}">
          <i class="bi bi-graph-up me-1"></i>View
        </button>
      </td>
    `;
    tbody.appendChild(tr);
  });
}

function onAllCropsTableSearch() {
  const input = document.getElementById("all-crops-table-search");
  if (!input) return;
  const filter = input.value.toLowerCase().trim();
  const rows = document.querySelectorAll("#all-crops-market-tbody tr.all-crops-row");
  let visibleCount = 0;

  rows.forEach(row => {
    const text = row.dataset.search || "";
    if (!filter || text.includes(filter)) {
      row.style.display = "";
      visibleCount++;
    } else {
      row.style.display = "none";
    }
  });

  const emptyMsg = document.getElementById("all-crops-empty-msg");
  if (emptyMsg) {
    if (visibleCount === 0 && rows.length > 0) {
      emptyMsg.classList.remove("d-none");
      emptyMsg.innerHTML = `<i class="bi bi-search me-1"></i> No crops match "<strong>${escapeHtml(filter)}</strong>"`;
    } else if (rows.length === 0) {
      emptyMsg.classList.remove("d-none");
      emptyMsg.innerHTML = `<i class="bi bi-info-circle me-1"></i> No crop records available.`;
    } else {
      emptyMsg.classList.add("d-none");
    }
  }
}

async function selectCropFromAllCropsTable(cropName) {
  const cropEl = document.getElementById("market-crop-dropdown");
  if (cropEl) {
    cropEl.value = cropName;
  }
  currentMarketFilters.crop = cropName;
  currentMarketFilters.state = "";
  currentMarketFilters.district = "";
  currentMarketFilters.market = "";

  await fetchMarketPrediction(cropName);

  const filterSection = document.getElementById("market-crop-dropdown");
  if (filterSection) {
    filterSection.scrollIntoView({ behavior: "smooth", block: "center" });
  }
}

async function onMarketFilterChange(level) {
  const cropEl = document.getElementById("market-crop-dropdown");
  if (cropEl && cropEl.value) {
    currentMarketFilters.crop = cropEl.value;
  }
  currentMarketFilters.state = "";
  currentMarketFilters.district = "";
  currentMarketFilters.market = "";

  await fetchMarketPrediction(currentMarketFilters.crop);
}

async function fetchMarketPrediction(cropName = null, marketName = null, stateName = null, districtName = null) {
  const spinner = document.getElementById("market-loading-spinner");
  const content = document.getElementById("market-content-panel");

  if (cropName) currentMarketFilters.crop = cropName;
  if (marketName !== null && marketName !== undefined) currentMarketFilters.market = marketName;
  if (stateName !== null && stateName !== undefined) currentMarketFilters.state = stateName;
  if (districtName !== null && districtName !== undefined) currentMarketFilters.district = districtName;

  if (spinner) spinner.classList.remove("d-none");
  if (content) content.classList.add("d-none");

  try {
    let url = `/api/market/predict?crop=${encodeURIComponent(currentMarketFilters.crop || "Tomato")}`;
    if (currentMarketFilters.state) {
      url += `&state=${encodeURIComponent(currentMarketFilters.state)}`;
    }
    if (currentMarketFilters.district) {
      url += `&district=${encodeURIComponent(currentMarketFilters.district)}`;
    }
    if (currentMarketFilters.market) {
      url += `&market=${encodeURIComponent(currentMarketFilters.market)}`;
    }

    const resp = await fetch(url);
    const res = await resp.json();
    
    if (spinner) spinner.classList.add("d-none");
    if (!res.success) {
      alert("Market fetch error: " + (res.error || "Unknown server error"));
      return;
    }

    renderMarketDashboard(res.data);

  } catch (err) {
    if (spinner) spinner.classList.add("d-none");
    console.error("Market prediction error:", err);
    alert("Failed to load market predictions.");
  }
}

function renderMarketDashboard(data) {
  latestMarketData = data;
  const content = document.getElementById("market-content-panel");
  if (content) content.classList.remove("d-none");

  const lang = (typeof currentLanguage !== "undefined") ? currentLanguage : "en";

  // Handle Insufficient / Empty-market Search State
  if (data.data_status === "insufficient_data") {
    const decisionBox = document.getElementById("mkt-decision-box");
    if (decisionBox) {
      decisionBox.className = "card-custom p-4 mb-4 decision-card bg-light border-warning";
    }

    const cropDisplay = (typeof translateText === "function" && lang !== "en")
      ? translateText(data.crop_name, lang)
      : data.crop_name;

    const cropElem = document.getElementById("mkt-crop-display");
    if (cropElem) cropElem.textContent = cropDisplay;
    
    const mktNameElem = document.getElementById("mkt-market-name");
    if (mktNameElem) mktNameElem.textContent = data.market_name || "Official Market Benchmark";
    
    const currPriceElem = document.getElementById("mkt-current-price");
    if (currPriceElem) currPriceElem.textContent = "N/A";

    const d3Elem = document.getElementById("mkt-d3-price");
    const d7Elem = document.getElementById("mkt-d7-price");
    const d10Elem = document.getElementById("mkt-d10-price");
    if (d3Elem) d3Elem.textContent = "N/A";
    if (d7Elem) d7Elem.textContent = "N/A";
    if (d10Elem) d10Elem.textContent = "N/A";

    const d3Badge = document.getElementById("mkt-d3-badge");
    const d7Badge = document.getElementById("mkt-d7-badge");
    const d10Badge = document.getElementById("mkt-d10-badge");
    if (d3Badge) d3Badge.textContent = "N/A";
    if (d7Badge) d7Badge.textContent = "N/A";
    if (d10Badge) d10Badge.textContent = "N/A";

    const decTitle = document.getElementById("mkt-decision-title");
    if (decTitle) {
      decTitle.textContent = "Data Unavailable for Selection";
      decTitle.className = "fw-bold text-secondary mb-0";
    }
    const decReason = document.getElementById("mkt-decision-reason");
    if (decReason) decReason.textContent = data.message || "No verified official market records found for this commodity.";
    
    const trendText = document.getElementById("mkt-trend-text");
    if (trendText) {
      trendText.textContent = "Records: 0";
      trendText.className = "badge bg-secondary fs-6";
    }

    const dataBadge = document.getElementById("mkt-data-badge");
    if (dataBadge) {
      dataBadge.className = "badge bg-warning-subtle text-warning border border-warning ms-1";
      dataBadge.innerHTML = `<i class="bi bi-exclamation-triangle me-1"></i><span>No Official Records</span>`;
    }

    const histBadge = document.getElementById("mkt-history-status-badge");
    if (histBadge) {
      histBadge.textContent = "0 Market Records Available";
      histBadge.className = "badge bg-warning-subtle text-warning border border-warning";
    }

    if (marketChartInstance) {
      marketChartInstance.destroy();
      marketChartInstance = null;
    }
    renderMarketTable([]);
    return;
  }

  // Active / Verified Market Data Rendering
  const cropDisplay = (typeof translateText === "function" && lang !== "en")
    ? translateText(data.crop_name, lang)
    : data.crop_name;
  const marketName = (typeof translateText === "function" && lang !== "en")
    ? translateText(data.market_name, lang)
    : data.market_name;
  const unit = (typeof translateText === "function" && lang !== "en")
    ? translateText(data.unit, lang)
    : data.unit;

  const cropElem = document.getElementById("mkt-crop-display");
  if (cropElem) cropElem.textContent = cropDisplay;

  const mktNameElem = document.getElementById("mkt-market-name");
  if (mktNameElem) mktNameElem.textContent = `${data.market_clean || marketName}`;

  const varietyElem = document.getElementById("mkt-variety-name");
  if (varietyElem) varietyElem.textContent = data.variety || "Standard";

  const rangeElem = document.getElementById("mkt-range-price");
  if (rangeElem) rangeElem.textContent = `₹${data.min_price.toLocaleString()} - ₹${data.max_price.toLocaleString()}`;

  const reportDateElem = document.getElementById("mkt-report-date");
  if (reportDateElem) reportDateElem.textContent = data.latest_date || "Official Archive";

  const currPriceElem = document.getElementById("mkt-current-price");
  if (currPriceElem) currPriceElem.textContent = `₹${data.current_price.toLocaleString()}`;

  const unitElem = document.getElementById("mkt-unit-display");
  if (unitElem) unitElem.textContent = unit;

  const priceLabelElem = document.getElementById("mkt-price-label");
  if (priceLabelElem) priceLabelElem.textContent = "Latest Reported Market Price";

  // Provenance fields
  const provFreshness = document.getElementById("mkt-provenance-freshness");
  if (provFreshness) provFreshness.textContent = data.data_freshness || "Daily Arrival Record";

  const provRetrieval = document.getElementById("mkt-provenance-retrieval");
  if (provRetrieval) provRetrieval.textContent = data.retrieval_timestamp || data.latest_date || "2026-11-02";

  const histBadge = document.getElementById("mkt-history-status-badge");
  if (histBadge) {
    if (data.distinct_dates_count >= 28) {
      histBadge.textContent = `History Depth: ${data.distinct_dates_count} Dates (ML Forecasting Active)`;
      histBadge.className = "badge bg-success-subtle text-success border border-success-subtle";
    } else {
      histBadge.textContent = `History Depth: ${data.distinct_dates_count} Date (Accumulating - 28 Req)`;
      histBadge.className = "badge bg-info-subtle text-info border border-info-subtle";
    }
  }

  // Forecast Targets & Validation State Handling
  const t = data.prediction_targets;
  const isUnvalidated = (data.forecast_status === "insufficient_history");
  
  const d3Lbl = document.getElementById("mkt-d3-label");
  const d7Lbl = document.getElementById("mkt-d7-label");
  const d10Lbl = document.getElementById("mkt-d10-label");

  // Day 3
  const d3PriceElem = document.getElementById("mkt-d3-price");
  if (d3PriceElem) d3PriceElem.textContent = `₹${t.day_3.price.toLocaleString()}`;
  const d3Badge = document.getElementById("mkt-d3-badge");
  const d3Date = document.getElementById("mkt-d3-date");
  if (d3Date && t.day_3.date) d3Date.textContent = t.day_3.date;
  if (d3Badge) {
    if (isUnvalidated) {
      if (d3Lbl) d3Lbl.textContent = "3-Day Unvalidated Estimate";
      d3Badge.textContent = "Unvalidated (0.0%)";
      d3Badge.className = "badge bg-secondary";
    } else {
      if (d3Lbl) d3Lbl.textContent = "3-Day Forecast";
      d3Badge.textContent = `${t.day_3.change_pct >= 0 ? '+' : ''}${t.day_3.change_pct}%`;
      d3Badge.className = `badge ${t.day_3.change_pct >= 0 ? 'bg-success' : 'bg-danger'}`;
    }
  }

  // Day 7
  const d7PriceElem = document.getElementById("mkt-d7-price");
  if (d7PriceElem) d7PriceElem.textContent = `₹${t.day_7.price.toLocaleString()}`;
  const d7Badge = document.getElementById("mkt-d7-badge");
  const d7Date = document.getElementById("mkt-d7-date");
  if (d7Date && t.day_7.date) d7Date.textContent = t.day_7.date;
  if (d7Badge) {
    if (isUnvalidated) {
      if (d7Lbl) d7Lbl.textContent = "7-Day Unvalidated Estimate";
      d7Badge.textContent = "Unvalidated (0.0%)";
      d7Badge.className = "badge bg-secondary";
    } else {
      if (d7Lbl) d7Lbl.textContent = "7-Day Forecast";
      d7Badge.textContent = `${t.day_7.change_pct >= 0 ? '+' : ''}${t.day_7.change_pct}%`;
      d7Badge.className = `badge ${t.day_7.change_pct >= 0 ? 'bg-success' : 'bg-danger'}`;
    }
  }

  // Day 10
  const d10PriceElem = document.getElementById("mkt-d10-price");
  if (d10PriceElem) d10PriceElem.textContent = `₹${t.day_10.price.toLocaleString()}`;
  const d10Badge = document.getElementById("mkt-d10-badge");
  const d10Date = document.getElementById("mkt-d10-date");
  if (d10Date && t.day_10.date) d10Date.textContent = t.day_10.date;
  if (d10Badge) {
    if (isUnvalidated) {
      if (d10Lbl) d10Lbl.textContent = "10-Day Unvalidated Estimate";
      d10Badge.textContent = "Unvalidated (0.0%)";
      d10Badge.className = "badge bg-secondary";
    } else {
      if (d10Lbl) d10Lbl.textContent = "10-Day Forecast";
      d10Badge.textContent = `${t.day_10.change_pct >= 0 ? '+' : ''}${t.day_10.change_pct}%`;
      d10Badge.className = `badge ${t.day_10.change_pct >= 0 ? 'bg-success' : 'bg-danger'}`;
    }
  }

  // Recommendation Card
  const rec = data.recommendation;
  const decisionBox = document.getElementById("mkt-decision-box");
  const decision = (typeof translateText === "function" && lang !== "en")
    ? translateText(rec.decision, lang)
    : rec.decision;
  const reasoning = (typeof translateText === "function" && lang !== "en")
    ? translateText(rec.reasoning, lang)
    : rec.reasoning;
  const maeDisplay = (data.model_mae !== null && data.model_mae !== undefined) ? `₹${data.model_mae}` : "Pending History";

  const decTitle = document.getElementById("mkt-decision-title");
  if (decTitle) decTitle.textContent = decision;
  const decReason = document.getElementById("mkt-decision-reason");
  if (decReason) decReason.textContent = reasoning;

  const trendText = document.getElementById("mkt-trend-text");
  if (isUnvalidated) {
    if (decTitle) decTitle.className = "fw-bold text-secondary mb-0";
    if (trendText) {
      trendText.textContent = `Trend: Disabled (Unvalidated) | Model: ${data.selected_model} (MAE: ${maeDisplay})`;
      trendText.className = "badge bg-secondary fs-6";
    }
    if (decisionBox) decisionBox.className = "card-custom p-4 mb-4 decision-card bg-light border border-secondary-subtle";
  } else {
    if (trendText) {
      trendText.textContent = `Trend: ${rec.price_trend} | Model: ${data.selected_model} (MAE: ${maeDisplay})`;
      trendText.className = "badge bg-success fs-6";
    }
    if (decisionBox) {
      decisionBox.className = "card-custom p-4 mb-4 decision-card ";
      if (rec.decision.includes("Wait")) {
        decisionBox.classList.add("wait-sell");
        if (decTitle) decTitle.className = "fw-bold text-success mb-0";
      } else if (rec.decision.includes("Sell Now")) {
        decisionBox.classList.add("sell-now");
        if (decTitle) decTitle.className = "fw-bold text-danger mb-0";
      } else {
        if (decTitle) decTitle.className = "fw-bold text-primary mb-0";
      }
    }
  }

  // Actual Data Source Badge (Dynamic Provenance & Date Range)
  const dataBadge = document.getElementById("mkt-data-badge");
  if (dataBadge) {
    const rangeStr = (data.date_range && data.date_range.start && data.date_range.end)
      ? `${data.date_range.start} to ${data.date_range.end}`
      : "Official APMC";
    dataBadge.className = "badge bg-success-subtle text-success border border-success-subtle ms-1";
    dataBadge.innerHTML = `<i class="bi bi-shield-check me-1"></i><span>AGMARKNET Market Data (${rangeStr})</span>`;
  }

  // Render Chart.js
  if (data.chart_data) {
    renderMarketChart(data.chart_data);
  }

  // Render Available Market Prices Table
  renderMarketTable(data.available_records || []);
}

function renderMarketChart(chartData) {
  const ctx = document.getElementById("market-price-chart").getContext("2d");

  if (marketChartInstance) {
    marketChartInstance.destroy();
  }

  const lang = (typeof currentLanguage !== "undefined") ? currentLanguage : "en";
  const hasBounds = Boolean(chartData.has_confidence_bounds && chartData.forecast_upper && chartData.forecast_upper.length > 0);

  const chartSub = document.getElementById("mkt-chart-sub");
  if (chartSub) {
    if (hasBounds) {
      chartSub.textContent = "Data points represent daily market price benchmarks with empirical 95% confidence intervals.";
    } else {
      chartSub.textContent = "Data points represent daily market price benchmarks. Statistical confidence intervals are disabled until sufficient multi-day historical residual data accumulates.";
    }
  }

  const histLbl = (typeof translateText === "function" && lang !== "en")
    ? translateText("Historical Market Price (₹/Qtl)", lang)
    : "Historical Market Price (₹/Qtl)";
  const predLbl = hasBounds
    ? ((typeof translateText === "function" && lang !== "en") ? translateText("Predicted Price (3, 7, 10 Days)", lang) : "Predicted Price (3, 7, 10 Days)")
    : ((typeof translateText === "function" && lang !== "en") ? translateText("Unvalidated Persistence Estimate", lang) : "Unvalidated Persistence Estimate");
  const upperLbl = (typeof translateText === "function" && lang !== "en")
    ? translateText("Upper Empirical Bound", lang)
    : "Upper Empirical Bound";
  const lowerLbl = (typeof translateText === "function" && lang !== "en")
    ? translateText("Lower Empirical Bound", lang)
    : "Lower Empirical Bound";

  // Combine historical and forecast labels
  const allLabels = [...chartData.historical_labels.slice(0, -1), ...chartData.forecast_labels];
  
  // Historical line points (null for forecast days)
  const histPoints = [...chartData.historical_prices];
  for (let i = 1; i < chartData.forecast_labels.length; i++) {
    histPoints.push(null);
  }

  // Forecast line points (null for historical days)
  const forecastPoints = [];
  for (let i = 0; i < chartData.historical_labels.length - 1; i++) {
    forecastPoints.push(null);
  }
  forecastPoints.push(...chartData.forecast_prices);

  const datasets = [
    {
      label: histLbl,
      data: histPoints,
      borderColor: '#1e7e34',
      backgroundColor: 'rgba(30, 126, 52, 0.1)',
      borderWidth: 2.5,
      tension: 0.25,
      pointRadius: 3
    },
    {
      label: predLbl,
      data: forecastPoints,
      borderColor: hasBounds ? '#fd7e14' : '#6c757d',
      borderDash: [6, 4],
      backgroundColor: hasBounds ? 'rgba(253, 126, 20, 0.15)' : 'rgba(108, 117, 125, 0.1)',
      borderWidth: 2.5,
      tension: 0.25,
      pointRadius: 4,
      pointBackgroundColor: hasBounds ? '#fd7e14' : '#6c757d'
    }
  ];

  // Only display statistical confidence intervals if genuine historical residual data exists
  if (hasBounds) {
    const upperPoints = [];
    const lowerPoints = [];
    for (let i = 0; i < chartData.historical_labels.length - 1; i++) {
      upperPoints.push(null);
      lowerPoints.push(null);
    }
    upperPoints.push(...chartData.forecast_upper);
    lowerPoints.push(...chartData.forecast_lower);

    datasets.push({
      label: upperLbl,
      data: upperPoints,
      borderColor: 'rgba(253, 126, 20, 0.3)',
      borderDash: [2, 2],
      borderWidth: 1,
      pointRadius: 0,
      fill: false
    });
    datasets.push({
      label: lowerLbl,
      data: lowerPoints,
      borderColor: 'rgba(253, 126, 20, 0.3)',
      borderDash: [2, 2],
      borderWidth: 1,
      pointRadius: 0,
      fill: false
    });
  }

  marketChartInstance = new Chart(ctx, {
    type: 'line',
    data: {
      labels: allLabels,
      datasets: datasets
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: {
        mode: 'index',
        intersect: false
      },
      plugins: {
        legend: {
          position: 'top'
        },
        tooltip: {
          callbacks: {
            label: function(context) {
              if (context.parsed.y !== null) {
                return `${context.dataset.label}: ₹${context.parsed.y.toLocaleString()}`;
              }
              return '';
            }
          }
        }
      },
      scales: {
        y: {
          beginAtZero: false,
          ticks: {
            callback: function(value) { return '₹' + value; }
          }
        }
      }
    }
  });
}

function renderMarketTable(records) {
  const tbody = document.getElementById("mkt-prices-tbody");
  const countBadge = document.getElementById("mkt-table-count-badge");
  const emptyMsg = document.getElementById("mkt-table-empty-msg");
  const searchInput = document.getElementById("mkt-table-search");
  if (searchInput) searchInput.value = "";

  if (!tbody) return;
  tbody.innerHTML = "";

  if (!records || records.length === 0) {
    if (emptyMsg) emptyMsg.classList.remove("d-none");
    if (countBadge) {
      countBadge.textContent = "0 Mandis";
      countBadge.className = "badge bg-secondary-subtle text-secondary border";
    }
    return;
  }

  if (emptyMsg) emptyMsg.classList.add("d-none");
  if (countBadge) {
    countBadge.textContent = `${records.length} Mandi${records.length > 1 ? 's' : ''}`;
    countBadge.className = "badge bg-success-subtle text-success border border-success-subtle py-2 px-2";
  }

  records.forEach(r => {
    const tr = document.createElement("tr");
    tr.className = "mkt-row";
    tr.dataset.search = `${r.market_name} ${r.district_name} ${r.state_name} ${r.variety}`.toLowerCase();

    // Format date nicely (e.g., 02 Nov 2026)
    let formattedDate = r.price_date;
    try {
      const parts = r.price_date.split("-");
      if (parts.length === 3) {
        const d = new Date(parts[0], parts[1] - 1, parts[2]);
        formattedDate = d.toLocaleDateString("en-GB", { day: "2-digit", month: "short", year: "numeric" });
      }
    } catch (_) {}

    const escapedMarket = escapeHtml(r.market_name);
    const escapedState = escapeHtml(r.state_name);

    tr.innerHTML = `
      <td><strong class="text-dark">${escapedMarket}</strong></td>
      <td><span class="badge bg-light text-dark border">${escapedState}</span></td>
      <td><span class="small text-muted">${escapeHtml(r.variety)}</span></td>
      <td class="text-end text-muted">₹${Number(r.min_price).toLocaleString()}</td>
      <td class="text-end"><strong class="text-success fs-6">₹${Number(r.modal_price).toLocaleString()}</strong></td>
      <td class="text-end text-muted">₹${Number(r.max_price).toLocaleString()}</td>
      <td class="text-center"><small class="badge bg-light text-secondary border">${formattedDate}</small></td>
      <td class="text-center">
        <button class="btn btn-outline-success btn-sm py-0 px-2 fw-bold" 
                onclick="selectMandiFromTable('${escapedMarket.replace(/'/g, "\\'")}', '${escapedState.replace(/'/g, "\\'")}')"
                title="View projections and details for this Mandi">
          View
        </button>
      </td>
    `;
    tbody.appendChild(tr);
  });
}

function onMarketTableSearch() {
  const input = document.getElementById("mkt-table-search");
  if (!input) return;
  const filter = input.value.toLowerCase().trim();
  const rows = document.querySelectorAll("#mkt-prices-tbody tr.mkt-row");
  let visibleCount = 0;

  rows.forEach(row => {
    const text = row.dataset.search || "";
    if (!filter || text.includes(filter)) {
      row.style.display = "";
      visibleCount++;
    } else {
      row.style.display = "none";
    }
  });

  const countBadge = document.getElementById("mkt-table-count-badge");
  const emptyMsg = document.getElementById("mkt-table-empty-msg");
  if (countBadge) {
    countBadge.textContent = `${visibleCount} Mandi${visibleCount !== 1 ? 's' : ''}`;
  }
  if (emptyMsg) {
    if (visibleCount === 0 && rows.length > 0) {
      emptyMsg.classList.remove("d-none");
      emptyMsg.innerHTML = `<i class="bi bi-search me-1"></i> No mandis match "<strong>${escapeHtml(filter)}</strong>"`;
    } else if (rows.length === 0) {
      emptyMsg.classList.remove("d-none");
      emptyMsg.innerHTML = `<i class="bi bi-info-circle me-1"></i> No reporting mandis found for this filter.`;
    } else {
      emptyMsg.classList.add("d-none");
    }
  }
}

async function selectMandiFromTable(marketName, stateName) {
  currentMarketFilters.state = stateName || "";
  currentMarketFilters.district = "";
  currentMarketFilters.market = marketName || "";

  const stateDropdown = document.getElementById("market-state-dropdown");
  if (stateDropdown && stateName) stateDropdown.value = stateName;

  await fetchMarketPrediction(currentMarketFilters.crop, marketName, stateName, null);

  const decisionBox = document.getElementById("mkt-decision-box");
  if (decisionBox) {
    decisionBox.scrollIntoView({ behavior: "smooth", block: "start" });
  }
}

function escapeHtml(str) {
  if (!str) return "";
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}

window.addEventListener("languageChanged", () => {
  if (latestMarketData) {
    renderMarketDashboard(latestMarketData);
  }
});

document.addEventListener("DOMContentLoaded", () => {
  const mktTabBtn = document.getElementById("tab-market-btn");
  if (mktTabBtn) {
    mktTabBtn.addEventListener("shown.bs.tab", () => {
      initMarketFilters();
    });
  }
  // Initialize filters on initial page load
  initMarketFilters();
});
