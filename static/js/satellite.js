let satMap = null;
let satMarker = null;
let gridLayerGroup = null;
let cellPolygonMap = {};
let currentFieldLat = 13.0827;
let currentFieldLon = 77.5877;
let latestSatelliteData = null;
let coordChangeDebounceTimer = null;
let esriTileLayer = null;

function initSatelliteMap() {
  const mapContainer = document.getElementById("satellite-leaflet-map");
  if (!mapContainer) return;

  if (satMap) {
    satMap.invalidateSize();
    return;
  }

  // Create Leaflet map centered at current coordinates
  satMap = L.map('satellite-leaflet-map').setView([currentFieldLat, currentFieldLon], 16);

  // Satellite Imagery Layer (ESRI World Imagery)
  esriTileLayer = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', {
    attribution: 'Tiles &copy; Esri &mdash; Source: Esri, USDA, USGS, GeoEye',
    maxZoom: 19
  }).addTo(satMap);

  // Layer group for interactive 4x4 field grid overlay directly on the map
  gridLayerGroup = L.layerGroup().addTo(satMap);

  // Add field center marker
  satMarker = L.marker([currentFieldLat, currentFieldLon], { draggable: true }).addTo(satMap);
  satMarker.bindPopup(`<b>Selected Field Center</b><br>${currentFieldLat.toFixed(4)}° N, ${currentFieldLon.toFixed(4)}° E<br><small class="text-muted">Drag or enter coordinates to move</small>`).openPopup();

  // Click on map to pick location
  satMap.on('click', function(e) {
    updateFieldLocation(e.latlng.lat, e.latlng.lng);
  });

  // Drag marker to pick location
  satMarker.on('dragend', function(e) {
    const pos = satMarker.getLatLng();
    updateFieldLocation(pos.lat, pos.lng);
  });

  // Ensure map is properly sized after container renders
  setTimeout(() => { if (satMap) satMap.invalidateSize(); }, 150);
  setTimeout(() => { if (satMap) satMap.invalidateSize(); }, 350);
}

/**
 * Immediately applies manually entered Latitude & Longitude to the map and marker
 */
function applyManualCoordsToMap() {
  const latInput = document.getElementById("sat-lat-input");
  const lonInput = document.getElementById("sat-lon-input");
  if (!latInput || !lonInput) return;

  const latVal = parseFloat(latInput.value.trim());
  const lonVal = parseFloat(lonInput.value.trim());

  if (isNaN(latVal) || isNaN(lonVal)) {
    alert("Please enter valid numerical values for Latitude and Longitude.");
    return;
  }

  if (latVal < -90 || latVal > 90) {
    alert("Latitude must be between -90 and +90 degrees.");
    return;
  }

  if (lonVal < -180 || lonVal > 180) {
    alert("Longitude must be between -180 and +180 degrees.");
    return;
  }

  currentFieldLat = parseFloat(latVal.toFixed(6));
  currentFieldLon = parseFloat(lonVal.toFixed(6));

  if (!satMap) {
    initSatelliteMap();
  }

  if (satMap) {
    satMap.invalidateSize();
    satMap.setView([currentFieldLat, currentFieldLon], 16, { animate: true });
  }

  if (satMarker) {
    satMarker.setLatLng([currentFieldLat, currentFieldLon]);
    satMarker.setPopupContent(`<b>Location Set</b><br>${currentFieldLat.toFixed(4)}° N, ${currentFieldLon.toFixed(4)}° E<br><small class="text-muted">Click "Scan Satellite" to check crop canopy</small>`).openPopup();
  }

  // Clear previous grid and hide prior report since coordinates changed
  if (gridLayerGroup) {
    gridLayerGroup.clearLayers();
  }
  const reportPanel = document.getElementById("sat-report-panel");
  if (reportPanel) {
    reportPanel.classList.add("d-none");
  }
  const detailBox = document.getElementById("grid-selected-detail");
  if (detailBox) {
    detailBox.classList.add("d-none");
  }
}

/**
 * Reactively moves the map and marker as user types Latitude/Longitude (debounced)
 */
function onSatCoordsManualChange() {
  clearTimeout(coordChangeDebounceTimer);
  coordChangeDebounceTimer = setTimeout(() => {
    const latInput = document.getElementById("sat-lat-input");
    const lonInput = document.getElementById("sat-lon-input");
    if (!latInput || !lonInput) return;

    const latVal = parseFloat(latInput.value.trim());
    const lonVal = parseFloat(lonInput.value.trim());

    if (isNaN(latVal) || isNaN(lonVal)) return;
    if (latVal < -90 || latVal > 90 || lonVal < -180 || lonVal > 180) return;

    currentFieldLat = parseFloat(latVal.toFixed(6));
    currentFieldLon = parseFloat(lonVal.toFixed(6));

    if (!satMap) {
      initSatelliteMap();
    }

    if (satMap) {
      satMap.invalidateSize();
      satMap.setView([currentFieldLat, currentFieldLon], satMap.getZoom() || 16);
    }

    if (satMarker) {
      satMarker.setLatLng([currentFieldLat, currentFieldLon]);
      satMarker.setPopupContent(`<b>Location Set</b><br>${currentFieldLat.toFixed(4)}° N, ${currentFieldLon.toFixed(4)}° E`).openPopup();
    }

    // Clear previous grid since location moved
    if (gridLayerGroup) {
      gridLayerGroup.clearLayers();
    }
  }, 400);
}

function updateFieldLocation(lat, lon) {
  currentFieldLat = parseFloat(lat.toFixed(6));
  currentFieldLon = parseFloat(lon.toFixed(6));
  
  if (!satMap) {
    initSatelliteMap();
  }

  if (satMarker) {
    satMarker.setLatLng([currentFieldLat, currentFieldLon]);
    satMarker.setPopupContent(`<b>Selected Field Center</b><br>${currentFieldLat.toFixed(4)}° N, ${currentFieldLon.toFixed(4)}° E`).openPopup();
  }
  if (satMap) {
    satMap.panTo([currentFieldLat, currentFieldLon]);
  }

  const latInput = document.getElementById("sat-lat-input");
  const lonInput = document.getElementById("sat-lon-input");
  if (latInput) latInput.value = currentFieldLat;
  if (lonInput) lonInput.value = currentFieldLon;

  // Clear previous grid until user analyzes new spot
  if (gridLayerGroup) {
    gridLayerGroup.clearLayers();
  }
  const reportPanel = document.getElementById("sat-report-panel");
  if (reportPanel) {
    reportPanel.classList.add("d-none");
  }
  const detailBox = document.getElementById("grid-selected-detail");
  if (detailBox) {
    detailBox.classList.add("d-none");
  }
}

function setSampleFarmCoords() {
  updateFieldLocation(13.0827, 77.5877);
  fetchSatelliteAnalysis();
}

function fetchBrowserGPS() {
  if (!navigator.geolocation) {
    alert("Geolocation is not supported by your browser.");
    return;
  }

  const btn = document.getElementById("btn-gps-location");
  btn.disabled = true;
  btn.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span> Locating...';

  navigator.geolocation.getCurrentPosition(
    (pos) => {
      btn.disabled = false;
      btn.innerHTML = '<i class="bi bi-geo-alt-fill me-1"></i> Use My GPS Location';
      updateFieldLocation(pos.coords.latitude, pos.coords.longitude);
      fetchSatelliteAnalysis();
    },
    (err) => {
      btn.disabled = false;
      btn.innerHTML = '<i class="bi bi-geo-alt-fill me-1"></i> Use My GPS Location';
      console.warn("GPS lookup failed:", err.message);
      if (typeof currentDashLat !== 'undefined' && typeof currentDashLon !== 'undefined') {
        updateFieldLocation(currentDashLat, currentDashLon);
      }
      fetchSatelliteAnalysis();
    },
    { timeout: 15000, enableHighAccuracy: true, maximumAge: 0 }
  );
}

async function fetchSatelliteAnalysis(allowDemo = false) {
  const spinner = document.getElementById("sat-loading-spinner");
  const reportPanel = document.getElementById("sat-report-panel");

  if (spinner) spinner.classList.remove("d-none");
  if (reportPanel) reportPanel.classList.add("d-none");

  // Update loading message based on mode
  const loadingText = document.querySelector("#sat-loading-spinner p");
  if (loadingText) {
    if (allowDemo) {
      loadingText.textContent = "Generating demonstration optical canopy GLI sampling grid (Synthetic Fallback)...";
    } else {
      loadingText.textContent = "Acquiring optical satellite tile from ESRI World Imagery and calculating Green Leaf Index (GLI)...";
    }
  }

  // Read latest input values in case user typed them without blurring
  const latInput = document.getElementById("sat-lat-input");
  const lonInput = document.getElementById("sat-lon-input");
  if (latInput && !isNaN(parseFloat(latInput.value))) currentFieldLat = parseFloat(latInput.value);
  if (lonInput && !isNaN(parseFloat(lonInput.value))) currentFieldLon = parseFloat(lonInput.value);

  const fieldName = (document.getElementById("sat-field-name-input") ? document.getElementById("sat-field-name-input").value : "") || "Main Agricultural Field";
  const cropType = (document.getElementById("sat-crop-type-input") ? document.getElementById("sat-crop-type-input").value : "") || "Tomato";

  try {
    const resp = await fetch("/api/satellite/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        latitude: currentFieldLat,
        longitude: currentFieldLon,
        field_name: fieldName,
        crop_type: cropType,
        allow_demo: Boolean(allowDemo)
      })
    });

    const res = await resp.json();
    if (spinner) spinner.classList.add("d-none");

    if (!res.success) {
      alert("Satellite fetch error: " + (res.error || "Unknown error"));
      return;
    }

    latestSatelliteData = res.data;
    renderSatelliteReport(res.data);
  } catch (err) {
    if (spinner) spinner.classList.add("d-none");
    console.error("Satellite fetch error:", err);
    alert("Failed to connect to satellite remote sensing pipeline.");
  }
}

function renderSatelliteReport(data) {
  const reportPanel = document.getElementById("sat-report-panel");
  if (reportPanel) reportPanel.classList.remove("d-none");

  const unavailAlert = document.getElementById("sat-imagery-unavailable-alert");
  const noVegAlert = document.getElementById("sat-no-veg-alert");
  const vegContainer = document.getElementById("sat-veg-content-container");

  if (unavailAlert) unavailAlert.classList.add("d-none");
  if (noVegAlert) noVegAlert.classList.add("d-none");

  // Clear any previous grid polygons from Leaflet map
  if (gridLayerGroup) {
    gridLayerGroup.clearLayers();
  }
  const detailBox = document.getElementById("grid-selected-detail");
  if (detailBox) {
    detailBox.classList.add("d-none");
  }
  const gridMatrixEl = document.getElementById("satellite-grid-matrix");
  if (gridMatrixEl) {
    gridMatrixEl.innerHTML = "";
  }

  // 1. Imagery Unavailable State (ESRI tile fetch failed)
  if (data.imagery_available === false || data.data_status === "imagery_unavailable") {
    if (unavailAlert) {
      unavailAlert.classList.remove("d-none");
      const unavailReason = document.getElementById("sat-unavail-reason");
      if (unavailReason) {
        unavailReason.textContent = data.error || data.reason || "Satellite imagery tile could not be loaded from ESRI World Imagery.";
      }
    }
    if (noVegAlert) noVegAlert.classList.add("d-none");
    if (vegContainer) vegContainer.classList.add("d-none");
    return;
  }

  // 2. Non-Vegetated Surface State
  if (data.has_vegetation === false || data.data_status === "non_vegetated") {
    if (unavailAlert) unavailAlert.classList.add("d-none");
    if (noVegAlert) {
      noVegAlert.classList.remove("d-none");
      const reasonEl = document.getElementById("sat-no-veg-reason");
      if (reasonEl) {
        reasonEl.textContent = data.reason || "The selected coordinates show absence of crop canopy or agricultural vegetation.";
      }
    }
    if (vegContainer) vegContainer.classList.add("d-none");
    return;
  }

  // 3. Active Vegetation Report
  if (unavailAlert) unavailAlert.classList.add("d-none");
  if (noVegAlert) noVegAlert.classList.add("d-none");
  if (vegContainer) vegContainer.classList.remove("d-none");

  // Handle Synthetic Demonstration Banner
  const demoBanner = document.getElementById("sat-demo-synthetic-banner");
  if (demoBanner) {
    if (data.is_demo || data.data_status === "demo_simulated") {
      demoBanner.classList.remove("d-none");
    } else {
      demoBanner.classList.add("d-none");
    }
  }

  // Metadata
  const info = data.satellite_info || {};
  if (document.getElementById("sat-meta-provider")) document.getElementById("sat-meta-provider").textContent = info.provider || "ESRI World Imagery";
  if (document.getElementById("sat-meta-date")) document.getElementById("sat-meta-date").textContent = info.acquisition_date || "Not available";
  if (document.getElementById("sat-meta-coords")) document.getElementById("sat-meta-coords").textContent = info.coordinates || `${currentFieldLat.toFixed(4)}° N, ${currentFieldLon.toFixed(4)}° E`;
  if (document.getElementById("sat-meta-cloud")) document.getElementById("sat-meta-cloud").textContent = info.cloud_coverage || "Not available";
  if (document.getElementById("sat-meta-sensor")) document.getElementById("sat-meta-sensor").textContent = info.sensor || "Not available";
  if (document.getElementById("sat-meta-resolution")) document.getElementById("sat-meta-resolution").textContent = info.resolution || "Not available";

  const statusBadge = document.getElementById("sat-meta-status");
  if (statusBadge) {
    if (data.is_demo || data.data_status === "demo_simulated") {
      statusBadge.textContent = "Synthetic Fallback Simulation";
      statusBadge.className = "badge bg-warning text-dark";
    } else {
      statusBadge.textContent = info.status || "Historical RGB Composite";
      statusBadge.className = "badge bg-secondary";
    }
  }
  if (document.getElementById("sat-meta-source")) document.getElementById("sat-meta-source").textContent = info.source_reference || "--";

  // Optical GLI notice box
  const noticeBox = document.getElementById("sat-notice-box");
  if (info.notice) {
    noticeBox.textContent = info.notice;
    noticeBox.classList.remove("d-none");
  } else {
    noticeBox.classList.add("d-none");
  }

  // Field Indices & Greenness Metrics
  const fa = data.field_analysis || {};
  const scoreVal = fa.rgb_greenness_score !== undefined ? fa.rgb_greenness_score : 0;
  const meanGliVal = fa.mean_gli !== undefined ? fa.mean_gli : "--";
  const highGreenPct = fa.higher_greenness_percent !== undefined ? fa.higher_greenness_percent : (fa.high_green_percent !== undefined ? fa.high_green_percent : 0);
  const lowGreenPct = fa.lower_greenness_percent !== undefined ? fa.lower_greenness_percent : (fa.low_green_percent !== undefined ? fa.low_green_percent : 0);

  const scoreEl = document.getElementById("sat-score-val");
  if (scoreEl) {
    scoreEl.textContent = `${scoreVal}/100`;
    scoreEl.className = "text-success fs-6 fw-bold";
  }
  const statusEl = document.getElementById("sat-meta-status");
  if (statusEl) {
    statusEl.className = "badge bg-secondary";
  }
  document.getElementById("sat-mean-ndvi").textContent = meanGliVal;
  document.getElementById("sat-healthy-pct").textContent = `${highGreenPct || 0}%`;
  document.getElementById("sat-stress-pct").textContent = `${lowGreenPct || 0}%`;
  document.getElementById("sat-summary-text").textContent = fa.status_summary || "";
  document.getElementById("sat-disclaimer-text").textContent = fa.disclaimer || "";

  // Heatmap Image
  if (data.heatmap_image) {
    document.getElementById("sat-heatmap-img").src = data.heatmap_image;
  }

  // Render Grid directly ON the Leaflet Map
  renderMapGridOverlay(data.grid_matrix);

  // Render 4x4 Grid Matrix on side panel
  renderGridMatrix(data.grid_matrix);
}

/**
 * Creates and renders the interactive 4x4 Field Grid directly on the Leaflet map under the location marker
 */
function renderMapGridOverlay(gridCells) {
  if (!satMap || !gridLayerGroup) return;

  gridLayerGroup.clearLayers();
  cellPolygonMap = {};

  if (!gridCells || gridCells.length === 0) return;

  gridCells.forEach(cell => {
    let strokeColor = "#ffffff";
    let fillColor = "#2e7d32"; // Healthy green
    let fillOpacity = 0.45;

    const isModerate = (
      cell.stress_level === "Moderate Greenness (RGB Heuristic)" ||
      cell.stress_level === "Moderate Green Canopy" ||
      cell.stress_level === "Moderate Stress"
    );
    const isLowGreen = (
      cell.stress_level === "Lower Greenness / Non-Vegetative (RGB Heuristic)" ||
      cell.stress_level === "Low Green / Non-Vegetative" ||
      cell.stress_level === "High Stress"
    );

    if (isModerate) {
      fillColor = "#f57f17"; // Moderate yellow/orange
      fillOpacity = 0.50;
    } else if (isLowGreen) {
      fillColor = "#d32f2f"; // Low green red
      fillOpacity = 0.55;
    }

    const bounds = cell.bounds || [
      [cell.latitude - 0.00025, cell.longitude - 0.00025],
      [cell.latitude + 0.00025, cell.longitude + 0.00025]
    ];

    const rect = L.rectangle(bounds, {
      color: strokeColor,
      weight: 1.5,
      fillColor: fillColor,
      fillOpacity: fillOpacity
    });

    const cellGliVal = cell.mean_gli !== undefined ? cell.mean_gli : "--";
    rect.bindTooltip(
      `<div class="text-center font-monospace"><strong>Grid ${cell.grid_code}</strong><br><small>GLI: ${cellGliVal} • ${cell.greenness_category || cell.stress_level}</small></div>`,
      { direction: 'center', permanent: false }
    );

    rect.on('click', () => {
      selectGridCell(cell);
      highlightMapGridCell(cell.grid_code);
    });

    rect.addTo(gridLayerGroup);
    cellPolygonMap[cell.grid_code] = rect;
  });

  // Center/fit map smoothly so the farmer clearly sees the whole grid under their marker
  try {
    const gridBounds = gridLayerGroup.getBounds();
    if (gridBounds.isValid()) {
      satMap.fitBounds(gridBounds.pad(0.12));
    }
  } catch (_) {}
}

/**
 * Visually highlights the selected grid cell on the Leaflet map
 */
function highlightMapGridCell(gridCode) {
  Object.keys(cellPolygonMap).forEach(code => {
    const poly = cellPolygonMap[code];
    if (code === gridCode) {
      poly.setStyle({ weight: 3.5, color: '#ffeb3b', fillOpacity: 0.75 });
      poly.bringToFront();
    } else {
      poly.setStyle({ weight: 1.5, color: '#ffffff', fillOpacity: 0.45 });
    }
  });
}

function renderGridMatrix(gridCells) {
  const gridContainer = document.getElementById("satellite-grid-matrix");
  if (!gridContainer) return;
  gridContainer.innerHTML = "";
  if (!gridCells || !Array.isArray(gridCells)) return;

  gridCells.forEach(cell => {
    const btn = document.createElement("div");
    btn.className = "grid-cell-btn ";
    const cellGliVal = cell.mean_gli !== undefined ? cell.mean_gli : "--";
    
    const isHigher = (
      cell.stress_level === "Higher Greenness (RGB Heuristic)" ||
      cell.stress_level === "High Green Canopy" ||
      cell.stress_level === "Healthy"
    );
    const isModerate = (
      cell.stress_level === "Moderate Greenness (RGB Heuristic)" ||
      cell.stress_level === "Moderate Green Canopy" ||
      cell.stress_level === "Moderate Stress"
    );

    if (isHigher) {
      btn.classList.add("cell-healthy");
      btn.innerHTML = `<div>${cell.grid_code}</div><small>🟢 ${cellGliVal}</small>`;
    } else if (isModerate) {
      btn.classList.add("cell-moderate");
      btn.innerHTML = `<div>${cell.grid_code}</div><small>🟡 ${cellGliVal}</small>`;
    } else {
      btn.classList.add("cell-high-stress");
      btn.innerHTML = `<div>${cell.grid_code}</div><small>🔴 ${cellGliVal}</small>`;
    }

    btn.onclick = () => {
      selectGridCell(cell);
      highlightMapGridCell(cell.grid_code);
    };
    gridContainer.appendChild(btn);
  });
}

let activeInspectedGridCell = null;

function selectGridCell(cell) {
  activeInspectedGridCell = cell;
  const detailBox = document.getElementById("grid-selected-detail");
  detailBox.classList.remove("d-none");

  const lang = (typeof currentLanguage !== "undefined") ? currentLanguage : "en";
  const statusBadge = (typeof translateText === "function" && lang !== "en")
    ? translateText(cell.status_badge, lang)
    : cell.status_badge;
  const actionRec = (typeof translateText === "function" && lang !== "en")
    ? translateText(cell.action_recommendation, lang)
    : cell.action_recommendation;

  const selGridLbl = lang === "kn" ? "ಆಯ್ಕೆಮಾಡಿದ ಗ್ರಿಡ್:" : (lang === "hi" ? "चयनित ग्रिड:" : "Selected Grid:");
  const cellGliVal = cell.mean_gli !== undefined ? cell.mean_gli : "--";
  document.getElementById("sel-grid-code").textContent = `${selGridLbl} ${cell.grid_code}`;
  document.getElementById("sel-grid-status").textContent = statusBadge;
  document.getElementById("sel-grid-ndvi").textContent = `GLI: ${cellGliVal}`;
  document.getElementById("sel-grid-coords").textContent = `Coords: ${cell.latitude}° N, ${cell.longitude}° E`;
  document.getElementById("sel-grid-action").textContent = actionRec;

  highlightMapGridCell(cell.grid_code);

  const inspectBtn = document.getElementById("btn-inspect-grid-camera");
  const isTargetForScouting = (
    cell.stress_level === "Lower Greenness / Non-Vegetative (RGB Heuristic)" ||
    cell.stress_level === "Low Green / Non-Vegetative" ||
    cell.stress_level === "High Stress" ||
    cell.stress_level === "Moderate Greenness (RGB Heuristic)" ||
    cell.stress_level === "Moderate Green Canopy" ||
    cell.stress_level === "Moderate Stress"
  );
  if (isTargetForScouting) {
    inspectBtn.classList.remove("d-none");
    inspectBtn.onclick = () => {
      // Route farmer to Camera Leaf Scanner tab targeting this grid
      const camTabBtn = document.getElementById("tab-camera-btn");
      if (camTabBtn) camTabBtn.click();
      
      const hud = document.getElementById("camera-status-hud");
      if (hud) {
        hud.textContent = `Targeting Grid ${cell.grid_code} (${cell.greenness_category || cell.stress_level}). Align leaf in camera.`;
      }
      startCamera();
    };
  } else {
    inspectBtn.classList.add("d-none");
  }

  detailBox.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

window.addEventListener("languageChanged", () => {
  if (activeInspectedGridCell) {
    selectGridCell(activeInspectedGridCell);
  }
});

