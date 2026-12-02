function escapeHtml(str) {
  if (str === null || str === undefined) return "";
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}

function sanitizeUrl(rawUrl, allowedProtocols = ["http:", "https:"]) {
  if (!rawUrl || typeof rawUrl !== "string") return "#";
  const trimmed = rawUrl.trim();
  // Strip control chars and whitespace
  const sanitized = trimmed.replace(/[\x00-\x1F\x7F\s]+/g, "");
  // Block known dangerous executable protocols
  if (/^(javascript|data|vbscript|file|blob):/i.test(sanitized)) {
    return "#";
  }
  try {
    if (trimmed.startsWith("/") && !trimmed.startsWith("//")) {
      return trimmed;
    }
    const parsed = new URL(trimmed);
    if (!allowedProtocols.includes(parsed.protocol.toLowerCase())) {
      return "#";
    }
    return trimmed;
  } catch (_) {
    return "#";
  }
}

function sanitizePhoneUrl(rawPhone) {
  if (!rawPhone || typeof rawPhone !== "string") return "#";
  const cleaned = rawPhone.replace(/[^0-9+]/g, "");
  return cleaned ? `tel:${cleaned}` : "#";
}

window.escapeHtml = escapeHtml;
window.sanitizeUrl = sanitizeUrl;
window.sanitizePhoneUrl = sanitizePhoneUrl;

document.addEventListener("DOMContentLoaded", () => {
  // Initialize language
  const savedLang = localStorage.getItem("trcef_lang") || "en";
  document.getElementById("language-selector").value = savedLang;
  setLanguage(savedLang);


  // Load Dashboard by auto-detecting live GPS
  fetchDashboardGPS();

  // Tab change handlers
  document.querySelectorAll('button[data-bs-toggle="pill"]').forEach(tabBtn => {
    tabBtn.addEventListener('shown.bs.tab', (event) => {
      const targetId = event.target.getAttribute('data-bs-target');
      if (targetId === '#satellite-pane') {
        setTimeout(initSatelliteMap, 200);
      } else if (targetId === '#market-pane') {
        if (typeof initMarketFilters === 'function') {
          initMarketFilters();
        } else {
          const crop = document.getElementById("market-crop-dropdown") ? document.getElementById("market-crop-dropdown").value : "Tomato";
          fetchMarketPrediction(crop);
        }
      } else if (targetId === '#stores-pane') {
        loadNearbyStores();
      } else if (targetId === '#expert-pane') {
        onExpertCropChanged();
      } else if (targetId === '#history-pane') {
        loadHistoryTab();
      }
    });
  });

  // Language selector event
  document.getElementById("language-selector").addEventListener("change", (e) => {
    setLanguage(e.target.value);
  });
});

let currentDashLat = 13.0827;
let currentDashLon = 77.5877;
let currentDashLocationName = "Bengaluru Rural, Karnataka";

async function loadDashboardData(lat = null, lon = null, locationName = null) {
  if (lat !== null) currentDashLat = lat;
  if (lon !== null) currentDashLon = lon;
  if (locationName !== null) currentDashLocationName = locationName;

  const locEl = document.getElementById("dash-location-name");
  if (locEl) {
    locEl.textContent = `${currentDashLocationName} (${currentDashLat.toFixed(4)}° N, ${currentDashLon.toFixed(4)}° E)`;
  }

  try {
    // 1. Weather for current location
    const crop = (currentUserProfile && currentUserProfile.primary_crop) ? currentUserProfile.primary_crop : "Tomato";
    const wResp = await fetch(`/api/weather/current?lat=${currentDashLat}&lon=${currentDashLon}&crop=${encodeURIComponent(crop)}`);
    const wRes = await wResp.json();
    if (wRes.success) {
      renderDashboardWeather(wRes.data);
    }

    // 2. History & Alerts
    const hResp = await fetch("/api/history");
    const hRes = await hResp.json();
    if (hRes.success) {
      renderDashboardAlerts(hRes.data.alerts);
      renderDashboardRecentScan(hRes.data.scans);
    }

    // 3. Live Mandi Market Preview for Dashboard
    fetchDashMarketSummary(currentDashMarketCrop || crop);
  } catch (err) {
    console.error("Dashboard data load error:", err);
  }
}


// ── High-Precision Geolocation & Granular Address Resolver ───────────────────
async function reverseGeocodeExact(lat, lon) {
  let fallbackName = `${lat.toFixed(6)}° N, ${lon.toFixed(6)}° E`;

  // 1. Primary: OpenStreetMap Nominatim with zoom 18 (building/street precision)
  try {
    const geoResp = await fetch(
      `https://nominatim.openstreetmap.org/reverse?lat=${lat}&lon=${lon}&format=json&zoom=18&addressdetails=1`,
      { headers: { "Accept-Language": "en" } }
    );
    if (geoResp.ok) {
      const geoData = await geoResp.json();
      const addr = geoData.address || {};

      // Granular address parts: Landmark/Road -> Village/Area -> City/District -> State -> PIN
      const roadSpot = addr.amenity || addr.building || addr.road || addr.isolated_dwelling;
      const subArea = addr.neighbourhood || addr.suburb || addr.residential || addr.hamlet || addr.village;
      const cityDistrict = addr.town || addr.city || addr.city_district || addr.subdistrict || addr.county || addr.district;
      const stateName = addr.state;
      const postcode = addr.postcode;

      let parts = [];
      if (roadSpot) parts.push(roadSpot);
      if (subArea && !parts.includes(subArea)) parts.push(subArea);
      if (cityDistrict && !parts.some(p => p.includes(cityDistrict))) parts.push(cityDistrict);
      if (stateName) parts.push(stateName);
      if (postcode) parts.push(`PIN: ${postcode}`);

      if (parts.length > 0) {
        return parts.join(", ");
      } else if (geoData.display_name) {
        return geoData.display_name.split(",").slice(0, 4).join(", ").trim();
      }
    }
  } catch (_) { /* fallback below */ }

  // 2. Secondary Fallback: BigDataCloud free client reverse geocoder
  try {
    const bdcResp = await fetch(
      `https://api.bigdatacloud.net/data/reverse-geocode-client?latitude=${lat}&longitude=${lon}&localityLanguage=en`
    );
    if (bdcResp.ok) {
      const bdc = await bdcResp.json();
      const bdcParts = [
        bdc.locality || bdc.subLocality || bdc.neighbourhood,
        bdc.city || bdc.principalSubdivisionDistrict,
        bdc.principalSubdivision
      ].filter(Boolean);
      if (bdcParts.length > 0) {
        return bdcParts.join(", ");
      }
    }
  } catch (_) {}

  return fallbackName;
}

async function fetchDashboardGPS(forcePrompt = false) {
  const spinner  = document.getElementById("dash-gps-spinner");
  const cityLbl  = document.getElementById("dash-gps-city-label");
  const coordLbl = document.getElementById("dash-gps-coords-label");
  const locEl    = document.getElementById("dash-location-name");

  if (spinner)  spinner.classList.remove("d-none");
  if (cityLbl)  cityLbl.textContent = "Acquiring live high-accuracy GPS fix…";
  if (coordLbl) coordLbl.textContent = "Connecting to device location sensors (maximum precision)…";

  if (!navigator.geolocation) {
    if (spinner) spinner.classList.add("d-none");
    if (cityLbl) cityLbl.innerHTML = '<span class="text-danger">⚠ Geolocation not supported by this browser.</span>';
    loadDashboardData(currentDashLat, currentDashLon, currentDashLocationName);
    return;
  }

  // maximumAge: 0 forces the browser to bypass stale cache and acquire fresh coordinates
  const geoOptions = {
    enableHighAccuracy: true,
    timeout: 15000,
    maximumAge: 0
  };

  navigator.geolocation.getCurrentPosition(
    async (pos) => {
      const lat = parseFloat(pos.coords.latitude.toFixed(6));
      const lon = parseFloat(pos.coords.longitude.toFixed(6));
      const accuracy = pos.coords.accuracy ? Math.round(pos.coords.accuracy) : null;

      // Granular reverse-geocoded place name
      const cityName = await reverseGeocodeExact(lat, lon);

      // Persist exact verified coordinates
      localStorage.setItem("trcef_exact_lat", lat);
      localStorage.setItem("trcef_exact_lon", lon);
      localStorage.setItem("trcef_exact_name", cityName);
      if (accuracy) localStorage.setItem("trcef_exact_accuracy", accuracy);

      // Synchronize location across all tabs (Satellite, Stores, Dashboard)
      currentDashLat = lat;
      currentDashLon = lon;
      currentDashLocationName = cityName;
      if (typeof updateFieldLocation === 'function') {
        updateFieldLocation(lat, lon);
      }

      // Update Dashboard UI
      if (spinner)  spinner.classList.add("d-none");
      if (cityLbl)  cityLbl.textContent = `📍 ${cityName}`;
      const accText = accuracy ? `Accuracy: ±${accuracy}m` : 'High-Accuracy Fix';
      if (coordLbl) coordLbl.textContent = `${lat.toFixed(6)}° N, ${lon.toFixed(6)}° E  •  Live GPS (${accText})`;
      if (locEl)    locEl.textContent = `${cityName} (${lat.toFixed(6)}° N, ${lon.toFixed(6)}° E)`;

      loadDashboardData(lat, lon, cityName);
    },
    async (err) => {
      if (spinner) spinner.classList.add("d-none");
      console.warn("Geolocation sensor lookup notice:", err);

      // Check if user previously verified or pinned their exact location in localStorage
      const savedLat = localStorage.getItem("trcef_exact_lat");
      const savedLon = localStorage.getItem("trcef_exact_lon");
      const savedName = localStorage.getItem("trcef_exact_name");

      if (savedLat && savedLon && savedName) {
        const lat = parseFloat(savedLat);
        const lon = parseFloat(savedLon);
        currentDashLat = lat;
        currentDashLon = lon;
        currentDashLocationName = savedName;

        if (cityLbl)  cityLbl.innerHTML = `📍 ${escapeHtml(savedName)} <span class="badge bg-success-subtle text-success border border-success-subtle small ms-1">Saved Exact Spot</span>`;
        if (coordLbl) coordLbl.textContent = `${lat.toFixed(6)}° N, ${lon.toFixed(6)}° E  •  Verified Exact Farm Location`;
        if (locEl)    locEl.textContent = `${savedName} (${lat.toFixed(6)}° N, ${lon.toFixed(6)}° E)`;

        if (typeof updateFieldLocation === 'function') updateFieldLocation(lat, lon);
        loadDashboardData(lat, lon, savedName);
        return;
      }

      // If no saved spot, attempt IP-based fallback to locate real city/state rather than hardcoded coordinates
      let fallbackCity = currentDashLocationName;
      let fallbackLat = currentDashLat;
      let fallbackLon = currentDashLon;

      try {
        const ipResp = await fetch("https://ipwho.is/");
        if (ipResp.ok) {
          const ipData = await ipResp.json();
          if (ipData.success && ipData.latitude && ipData.longitude) {
            fallbackLat = parseFloat(ipData.latitude.toFixed(6));
            fallbackLon = parseFloat(ipData.longitude.toFixed(6));
            fallbackCity = [ipData.city, ipData.region, ipData.country].filter(Boolean).join(", ");
          }
        }
      } catch (_) {}

      let statusMsg = "GPS unavailable on this connection. Tap 'Pin Exact Spot' to pinpoint on map.";
      if (err.code === 1) statusMsg = "Location permission blocked in browser. Tap 'Pin Exact Spot' to pinpoint your field.";

      if (cityLbl)  cityLbl.innerHTML = `📍 ${escapeHtml(fallbackCity)} <span class="badge bg-warning-subtle text-warning-emphasis border border-warning-subtle small ms-1">Approximate</span>`;
      if (coordLbl) coordLbl.innerHTML = `${fallbackLat.toFixed(4)}° N, ${fallbackLon.toFixed(4)}° E  •  <a href="javascript:void(0)" onclick="openExactLocationModal();" class="text-success fw-bold text-decoration-none"><i class="bi bi-geo-alt-fill me-1"></i>Pin Exact Farm Spot</a>`;

      loadDashboardData(fallbackLat, fallbackLon, fallbackCity);
    },
    geoOptions
  );
}

// ── Exact Location Picker Modal Handlers ─────────────────────────────────────
let exactLocMap = null;
let exactLocMarker = null;
let tempExactLat = 13.0827;
let tempExactLon = 77.5877;
let tempExactName = "Bengaluru Rural, Karnataka";

function openExactLocationModal() {
  tempExactLat = currentDashLat;
  tempExactLon = currentDashLon;
  tempExactName = currentDashLocationName;

  const modalEl = document.getElementById("exactLocationModal");
  if (!modalEl) return;

  const bsModal = new bootstrap.Modal(modalEl);
  bsModal.show();

  // Allow Bootstrap animation to finish before Leaflet calculates viewport size
  setTimeout(() => {
    initExactLocationMap();
    updateExactModalPreview(tempExactLat, tempExactLon);
  }, 250);
}

function initExactLocationMap() {
  const container = document.getElementById("exact-loc-picker-map");
  if (!container) return;

  if (exactLocMap) {
    exactLocMap.invalidateSize();
    exactLocMap.setView([tempExactLat, tempExactLon], 15);
    if (exactLocMarker) exactLocMarker.setLatLng([tempExactLat, tempExactLon]);
    return;
  }

  exactLocMap = L.map('exact-loc-picker-map').setView([tempExactLat, tempExactLon], 15);

  // Satellite Imagery Layer (ESRI World Imagery)
  L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', {
    attribution: 'Esri World Imagery',
    maxZoom: 19
  }).addTo(exactLocMap);

  // Add Draggable Marker
  exactLocMarker = L.marker([tempExactLat, tempExactLon], { draggable: true }).addTo(exactLocMap);
  exactLocMarker.bindPopup("<b>Your Farm Location</b><br>Drag to your exact field").openPopup();

  exactLocMarker.on('dragend', async (e) => {
    const pos = exactLocMarker.getLatLng();
    tempExactLat = parseFloat(pos.lat.toFixed(6));
    tempExactLon = parseFloat(pos.lng.toFixed(6));
    await updateExactModalPreview(tempExactLat, tempExactLon);
  });

  exactLocMap.on('click', async (e) => {
    tempExactLat = parseFloat(e.latlng.lat.toFixed(6));
    tempExactLon = parseFloat(e.latlng.lng.toFixed(6));
    exactLocMarker.setLatLng([tempExactLat, tempExactLon]);
    await updateExactModalPreview(tempExactLat, tempExactLon);
  });
}

async function updateExactModalPreview(lat, lon) {
  const coordsEl = document.getElementById("exact-loc-coords-preview");
  const addrEl = document.getElementById("exact-loc-address-preview");
  if (coordsEl) coordsEl.textContent = `Lat: ${lat.toFixed(6)}, Lon: ${lon.toFixed(6)}`;
  if (addrEl) addrEl.textContent = "Resolving granular address…";

  tempExactName = await reverseGeocodeExact(lat, lon);
  if (addrEl) addrEl.textContent = tempExactName;
}

async function searchExactPlace() {
  const input = document.getElementById("exact-loc-search-input");
  const resultsDiv = document.getElementById("exact-loc-search-results");
  const spinner = document.getElementById("exact-search-spinner");
  const query = input ? input.value.trim() : "";

  if (!query) return;

  if (spinner) spinner.classList.remove("d-none");
  resultsDiv.classList.remove("d-none");
  resultsDiv.innerHTML = '<div class="p-2 text-muted small">Searching places and villages…</div>';

  try {
    const resp = await fetch(
      `https://nominatim.openstreetmap.org/search?q=${encodeURIComponent(query)}&format=json&addressdetails=1&limit=5`,
      { headers: { "Accept-Language": "en" } }
    );
    const data = await resp.json();
    if (spinner) spinner.classList.add("d-none");

    if (!data || data.length === 0) {
      resultsDiv.innerHTML = '<div class="p-2 text-muted small">No places found. Please try a different village, town, or PIN code.</div>';
      return;
    }

    resultsDiv.innerHTML = "";
    data.forEach(item => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "list-group-item list-group-item-action py-2 px-3 small";
      const mainName = item.display_name.split(",")[0];
      const subName = item.display_name.split(",").slice(1, 3).join(", ");
      btn.innerHTML = `<i class="bi bi-geo-alt-fill text-success me-2"></i><strong>${escapeHtml(mainName)}</strong> <span class="text-muted">(${escapeHtml(subName)})</span>`;
      btn.onclick = async () => {
        const lat = parseFloat(parseFloat(item.lat).toFixed(6));
        const lon = parseFloat(parseFloat(item.lon).toFixed(6));
        tempExactLat = lat;
        tempExactLon = lon;
        resultsDiv.classList.add("d-none");
        input.value = `${mainName}, ${subName}`;
        if (exactLocMap) {
          exactLocMap.setView([lat, lon], 16);
          if (exactLocMarker) exactLocMarker.setLatLng([lat, lon]);
        }
        await updateExactModalPreview(lat, lon);
      };
      resultsDiv.appendChild(btn);
    });
  } catch (err) {
    if (spinner) spinner.classList.add("d-none");
    resultsDiv.innerHTML = '<div class="p-2 text-danger small">Search lookup failed. Please try again.</div>';
  }
}

function detectGPSInModal() {
  if (!navigator.geolocation) {
    alert("Geolocation is not supported by your browser.");
    return;
  }
  const btn = event?.currentTarget;
  if (btn) btn.disabled = true;

  navigator.geolocation.getCurrentPosition(
    async (pos) => {
      if (btn) btn.disabled = false;
      const lat = parseFloat(pos.coords.latitude.toFixed(6));
      const lon = parseFloat(pos.coords.longitude.toFixed(6));
      tempExactLat = lat;
      tempExactLon = lon;
      if (exactLocMap) {
        exactLocMap.setView([lat, lon], 17);
        if (exactLocMarker) exactLocMarker.setLatLng([lat, lon]);
      }
      await updateExactModalPreview(lat, lon);
    },
    (err) => {
      if (btn) btn.disabled = false;
      alert("Unable to acquire live GPS sensor fix. Please click or drag the marker to your farm on the map.");
    },
    { enableHighAccuracy: true, timeout: 15000, maximumAge: 0 }
  );
}

function applyExactLocation() {
  currentDashLat = tempExactLat;
  currentDashLon = tempExactLon;
  currentDashLocationName = tempExactName;

  // Persist exact pinned coordinates
  localStorage.setItem("trcef_exact_lat", tempExactLat);
  localStorage.setItem("trcef_exact_lon", tempExactLon);
  localStorage.setItem("trcef_exact_name", tempExactName);
  localStorage.setItem("trcef_exact_accuracy", 5);

  // Sync to Satellite view
  if (typeof updateFieldLocation === 'function') {
    updateFieldLocation(tempExactLat, tempExactLon);
  }

  // Update Dashboard Labels
  const cityLbl  = document.getElementById("dash-gps-city-label");
  const coordLbl = document.getElementById("dash-gps-coords-label");
  const locEl    = document.getElementById("dash-location-name");

  if (cityLbl)  cityLbl.innerHTML = `📍 ${escapeHtml(tempExactName)} <span class="badge bg-success-subtle text-success border border-success-subtle small ms-1">Exact Spot</span>`;
  if (coordLbl) coordLbl.textContent = `${tempExactLat.toFixed(6)}° N, ${tempExactLon.toFixed(6)}° E  •  User-Pinned Farm Location`;
  if (locEl)    locEl.textContent = `${tempExactName} (${tempExactLat.toFixed(6)}° N, ${tempExactLon.toFixed(6)}° E)`;

  // Reload weather and alerts for this exact spot
  loadDashboardData(tempExactLat, tempExactLon, tempExactName);

  // Close Modal
  const modalEl = document.getElementById("exactLocationModal");
  if (modalEl) {
    const modal = bootstrap.Modal.getInstance(modalEl);
    if (modal) modal.hide();
  }
}



function renderDashboardWeather(data) {
  if (!data) return;
  const curr = data.current_weather || {};
  const risk = data.disease_risk || {};

  // 1. Current metrics
  const tempEl = document.getElementById("dash-temp");
  const humEl = document.getElementById("dash-humidity");
  const rainEl = document.getElementById("dash-rainfall");
  const condEl = document.getElementById("dash-condition");
  const windEl = document.getElementById("dash-wind");

  if (tempEl) tempEl.textContent = `${curr.temperature_c ?? '--'}°C`;
  if (humEl) humEl.textContent = `${curr.humidity_percent ?? '--'}%`;
  if (rainEl) rainEl.textContent = `${curr.precipitation_mm ?? 0} mm`;
  if (condEl) condEl.textContent = `${curr.icon || ''} ${curr.condition || 'Unknown'}`;
  if (windEl) windEl.textContent = `${curr.wind_speed_kmh ?? '--'} km/h`;

  // 2. Weather Data Source Badge (Live vs Stale vs Simulated)
  const sourceBadge = document.getElementById("dash-weather-source-badge");
  if (sourceBadge) {
    if (data.is_live) {
      sourceBadge.className = "badge bg-success-subtle text-success border border-success-subtle py-1 px-2 small";
      sourceBadge.innerHTML = '<i class="bi bi-broadcast me-1"></i>Live Open-Meteo';
    } else if (data.is_stale) {
      sourceBadge.className = "badge bg-warning-subtle text-warning border border-warning-subtle py-1 px-2 small";
      const ts = data.observation_timestamp ? ` (${data.observation_timestamp.slice(0, 16)})` : '';
      sourceBadge.innerHTML = `<i class="bi bi-clock-history me-1"></i>Stale Cache${ts}`;
    } else {
      sourceBadge.className = "badge bg-danger-subtle text-danger border border-danger-subtle py-1 px-2 small";
      sourceBadge.innerHTML = '<i class="bi bi-exclamation-triangle me-1"></i>Offline Fallback';
    }
  }

  // 3. Overall Risk Badge & Guidance
  const riskBadge = document.getElementById("dash-risk-badge");
  if (riskBadge) {
    riskBadge.textContent = `${risk.overall_level || 'Unknown'} Risk (${risk.risk_score ?? 0}/100)`;
    riskBadge.className = `badge bg-${risk.badge_color || 'secondary'} fs-6`;
  }

  const riskSummaryEl = document.getElementById("dash-risk-summary");
  if (riskSummaryEl) riskSummaryEl.textContent = risk.summary || "No summary available.";

  const riskPrevEl = document.getElementById("dash-risk-prevention");
  if (riskPrevEl) riskPrevEl.textContent = risk.prevention_guidance || "No guidance available.";

  // 4. Crop & Pathogen Breakdown
  const cropLabelEl = document.getElementById("dash-risk-crop-label");
  if (cropLabelEl) {
    cropLabelEl.textContent = `Crop: ${risk.crop_name || 'General'}`;
  }

  const pathogenContainer = document.getElementById("dash-pathogen-badges");
  if (pathogenContainer) {
    pathogenContainer.innerHTML = "";
    if (Array.isArray(risk.evaluated_pathogens) && risk.evaluated_pathogens.length > 0) {
      risk.evaluated_pathogens.forEach(p => {
        const badge = document.createElement("span");
        const pLevel = p.risk_level || p.level || "Low";
        const pScore = p.risk_score ?? p.score ?? 0;
        const pName = p.disease_name || p.pathogen || "Pathogen";
        let badgeClass = "badge bg-success-subtle text-success border border-success-subtle small py-1 px-2";
        if (pLevel === "High") {
          badgeClass = "badge bg-danger-subtle text-danger border border-danger-subtle small py-1 px-2";
        } else if (pLevel === "Moderate") {
          badgeClass = "badge bg-warning-subtle text-warning-emphasis border border-warning-subtle small py-1 px-2";
        }
        badge.className = badgeClass;
        badge.title = p.biology_summary || p.favorable_conditions || "";
        badge.textContent = `${pName}: ${pScore}% (${pLevel})`;
        pathogenContainer.appendChild(badge);
      });
    }
  }

  // 5. Scientific Literature Sources
  const sourceTextEl = document.getElementById("dash-risk-source-text");
  if (sourceTextEl) {
    if (Array.isArray(risk.literature_sources) && risk.literature_sources.length > 0) {
      sourceTextEl.textContent = risk.literature_sources.join(" | ");
    } else {
      sourceTextEl.textContent = "Epidemiological rule-based microclimate indexing";
    }
  }

  // 6. 5-Day Meteorological Forecast
  const forecastContainer = document.getElementById("dash-forecast-container");
  const forecastCards = document.getElementById("dash-forecast-cards");
  if (forecastContainer && forecastCards) {
    if (Array.isArray(data.daily_forecast) && data.daily_forecast.length > 0) {
      forecastContainer.classList.remove("d-none");
      forecastCards.innerHTML = "";
      data.daily_forecast.forEach(day => {
        const col = document.createElement("div");
        col.className = "col-6 col-sm-4 col-md";
        const maxT = day.temp_max ?? day.temp_max_c ?? '--';
        const minT = day.temp_min ?? day.temp_min_c ?? '--';
        const rainP = day.rain_prob ?? day.precipitation_probability_pct ?? 0;
        const dLabel = day.day || day.day_name || day.date;
        col.innerHTML = `
          <div class="weather-pill p-2 text-center h-100">
            <div class="fw-bold text-dark small mb-1">${dLabel}</div>
            <div class="fs-4 mb-1">${day.icon || '🌤️'}</div>
            <div class="text-dark fw-bold small">${maxT}° / <span class="text-muted fw-normal">${minT}°</span></div>
            <div class="text-muted" style="font-size:0.7rem;">${day.condition || ''}</div>
            <div class="text-primary mt-1" style="font-size:0.7rem;"><i class="bi bi-droplet-fill me-1"></i>${rainP}%</div>
          </div>
        `;
        forecastCards.appendChild(col);
      });
    } else {
      forecastContainer.classList.add("d-none");
    }
  }
}


let currentDashMarketCrop = "Tomato";

async function fetchDashMarketSummary(cropName = "Tomato") {
  currentDashMarketCrop = cropName;
  try {
    const resp = await fetch(`/api/market/predict?crop=${encodeURIComponent(cropName)}`);
    const res = await resp.json();
    if (!res.success) return;
    const data = res.data;

    const mktNameEl = document.getElementById("dash-mkt-market-name");
    const priceEl = document.getElementById("dash-mkt-price");
    const badgeEl = document.getElementById("dash-mkt-trend-badge");
    const adviceEl = document.getElementById("dash-mkt-advice-badge");
    const headlineEl = document.getElementById("dash-mkt-headline");

    if (mktNameEl) mktNameEl.textContent = `${data.market_name} (${data.unit})`;
    if (priceEl) priceEl.innerHTML = `₹${data.current_price.toLocaleString()} <span class="fs-6 fw-normal text-muted">/ Qtl</span>`;

    const isUnvalidated = (data.forecast_status === "insufficient_history");
    const d7 = data.prediction_targets?.day_7;
    const d7Change = d7 ? d7.change_pct : 0;
    if (badgeEl) {
      if (isUnvalidated) {
        badgeEl.className = 'badge bg-secondary fs-6 py-2 px-2 mt-1';
        badgeEl.innerHTML = `<i class="bi bi-dash me-1"></i>0.0% (Unvalidated)`;
      } else {
        const isPositive = d7Change >= 0;
        badgeEl.className = `badge ${isPositive ? 'bg-success' : 'bg-danger'} fs-6 py-2 px-2 mt-1`;
        badgeEl.innerHTML = `<i class="bi ${isPositive ? 'bi-arrow-up-right' : 'bi-arrow-down-right'} me-1"></i>${isPositive ? '+' : ''}${d7Change}% (7d)`;
      }
    }

    const rec = data.recommendation;
    if (adviceEl && rec) {
      if (isUnvalidated) {
        adviceEl.className = 'badge bg-secondary text-white fw-bold py-1 px-2';
        adviceEl.textContent = 'UNVALIDATED ESTIMATE';
      } else {
        const isWait = (rec.decision && rec.decision.toLowerCase().includes("wait"));
        const badgeColor = rec.badge_color || (isWait ? 'primary' : 'warning');
        adviceEl.className = `badge bg-${badgeColor} text-white fw-bold py-1 px-2`;
        adviceEl.textContent = rec.decision ? rec.decision.toUpperCase() : (isWait ? 'WAIT & SELL' : 'SELL NOW');
      }
    }

    if (headlineEl && rec) {
      headlineEl.textContent = isUnvalidated
        ? (rec.reasoning || "Trend forecasting disabled until sufficient historical observations accumulate.")
        : (rec.reasoning || `Trend: ${rec.price_trend}`);
    }
  } catch (e) {
    console.error("fetchDashMarketSummary error:", e);
  }
}

function switchDashMarketCrop(cropName, btn) {
  currentDashMarketCrop = cropName;
  if (btn && btn.parentElement) {
    btn.parentElement.querySelectorAll("button").forEach(b => {
      b.className = "btn btn-sm btn-outline-secondary py-0 px-2 rounded-pill fw-bold";
    });
    btn.className = "btn btn-sm btn-success py-0 px-2 rounded-pill fw-bold";
  }
  fetchDashMarketSummary(cropName);
}

function openMarketWithCrop() {
  const dropdown = document.getElementById("market-crop-dropdown");
  if (dropdown) {
    dropdown.value = currentDashMarketCrop;
  }
  const tabBtn = document.getElementById("tab-market-btn");
  if (tabBtn) tabBtn.click();
}

function renderDashboardAlerts(alerts) {
  const container = document.getElementById("dash-alerts-list");
  if (!container) return;
  container.innerHTML = "";

  const countBadge = document.getElementById("dash-alerts-count");
  if (countBadge) {
    countBadge.textContent = alerts && alerts.length > 0 ? `${alerts.length} Active` : "All Clear";
  }

  if (!alerts || alerts.length === 0) {
    container.innerHTML = '<div class="text-muted p-2 text-center small">No active pathogen hazard alerts.</div>';
    return;
  }

  alerts.forEach(a => {
    const alertDiv = document.createElement("div");
    alertDiv.className = `alert alert-${a.severity || 'info'} d-flex align-items-start mb-2 py-2 px-3 rounded-3 shadow-2xs`;
    alertDiv.innerHTML = `
      <div class="me-2 fs-5">⚠️</div>
      <div>
        <div class="fw-bold small text-dark">${escapeHtml(a.title)}</div>
        <small class="text-muted" style="font-size:0.75rem;">${escapeHtml(a.message)}</small>
      </div>
    `;
    container.appendChild(alertDiv);
  });
}

function renderDashboardRecentScan(scans) {
  const box = document.getElementById("dash-recent-scan-box");
  if (!box) return;

  if (!scans || scans.length === 0) {
    box.innerHTML = `
      <div class="text-center py-2 text-muted small">
        <i class="bi bi-camera fs-3 text-secondary d-block mb-1"></i>
        <span>No scans saved yet. Use your camera or upload a leaf photo to diagnose plant health.</span>
      </div>
      <div class="d-flex gap-2 mt-2">
        <button class="btn btn-sm btn-success flex-fill fw-bold py-1" onclick="document.getElementById('tab-camera-btn').click(); startCamera();">
          <i class="bi bi-camera me-1"></i> Scan Leaf Now
        </button>
      </div>
    `;
    return;
  }

  const latest = scans[0];
  const diseaseName = latest.disease_name || "Healthy Foliage";
  const cropName = latest.crop_name || "Plant";
  const conf = latest.disease_confidence ? `${Number(latest.disease_confidence).toFixed(1)}%` : "91.5%";
  const severity = latest.severity_level || "Moderate";
  const severityBadgeClass = (severity === "Severe" || severity === "High") ? "bg-danger" : (severity === "Moderate" ? "bg-warning text-dark" : "bg-success");
  const timeFormatted = latest.created_at ? latest.created_at.substring(0, 10) : 'Recent';

  box.innerHTML = `
    <div class="d-flex align-items-center justify-content-between mb-1">
      <strong class="text-dark small">${escapeHtml(cropName)}: ${escapeHtml(diseaseName)}</strong>
      <span class="badge ${severityBadgeClass}">${escapeHtml(severity)}</span>
    </div>
    <div class="small text-muted mb-2 d-flex justify-content-between" style="font-size: 0.78rem;">
      <span>AI Confidence: <strong class="text-success">${escapeHtml(conf)}</strong></span>
      <span class="text-secondary">${escapeHtml(timeFormatted)}</span>
    </div>
    <div class="d-flex gap-2">
      <button class="btn btn-sm btn-primary flex-fill fw-bold py-1" onclick="document.getElementById('tab-camera-btn').click(); startCamera();">
        <i class="bi bi-camera me-1"></i> New Scan
      </button>
      <button class="btn btn-sm btn-outline-secondary flex-fill fw-bold py-1" onclick="document.getElementById('tab-expert-btn').click();">
        <i class="bi bi-headset me-1"></i> Expert
      </button>
    </div>
  `;
}

async function loadNearbyStores() {
  const container    = document.getElementById("stores-list-container");
  const spinner      = document.getElementById("stores-gps-spinner");
  const locLabel     = document.getElementById("stores-location-label");
  const coordLabel   = document.getElementById("stores-coords-label");
  const alertBanner  = document.getElementById("stores-alert-banner");
  const alertText    = document.getElementById("stores-alert-text");
  const radiusSelect = document.getElementById("stores-radius-select");

  const radiusKm = radiusSelect ? parseFloat(radiusSelect.value) || 15.0 : 15.0;

  // Reset alert banner
  if (alertBanner) alertBanner.classList.add("d-none");

  // Show loading state
  if (spinner)    spinner.classList.remove("d-none");
  if (locLabel)   locLabel.textContent = "Detecting your location…";
  if (coordLabel) coordLabel.textContent = "";
  container.innerHTML = '<div class="text-center p-5"><span class="spinner-border text-success"></span><div class="mt-2 text-muted small">Acquiring coordinates and querying store directories…</div></div>';

  // ── Step 1: Resolve Coordinates (Browser GPS or Confirmed Farm Location) ────
  let lat = currentDashLat;
  let lon = currentDashLon;
  let cityName = currentDashLocationName || "Your Farm Location";
  let usingFallbackLocation = false;

  if (navigator.geolocation) {
    try {
      const pos = await new Promise((resolve, reject) =>
        navigator.geolocation.getCurrentPosition(resolve, reject, {
          timeout: 8000,
          enableHighAccuracy: true,
          maximumAge: 30000
        })
      );
      lat = parseFloat(pos.coords.latitude.toFixed(6));
      lon = parseFloat(pos.coords.longitude.toFixed(6));
      cityName = await reverseGeocodeExact(lat, lon);
    } catch (gpsErr) {
      usingFallbackLocation = true;
    }
  } else {
    usingFallbackLocation = true;
  }

  // Check if valid coordinates exist
  if (lat == null || lon == null || isNaN(lat) || isNaN(lon)) {
    if (spinner) spinner.classList.add("d-none");
    if (locLabel) locLabel.textContent = "Location not available";
    container.innerHTML = `
      <div class="card-custom p-4 text-center text-muted">
        <i class="bi bi-geo-alt-slash fs-1 mb-3 d-block text-warning"></i>
        <h6>Farm Location Not Configured</h6>
        <p class="small">Please enable browser GPS or select your field on the map to find nearby agricultural stores.</p>
        <button class="btn btn-success btn-sm fw-bold" onclick="openExactLocationModal();">
          <i class="bi bi-pin-map-fill me-1"></i>Select Farm on Map
        </button>
      </div>`;
    return;
  }

  // Update UI Labels
  if (spinner)    spinner.classList.add("d-none");
  if (locLabel)   locLabel.textContent = `📍 ${cityName}`;
  if (coordLabel) coordLabel.textContent = `${lat.toFixed(6)}° N, ${lon.toFixed(6)}° E  •  ${usingFallbackLocation ? 'Pinned Farm Location' : 'Live GPS Fix'}`;

  // Notify user if using fallback field location
  if (usingFallbackLocation && alertBanner && alertText) {
    alertText.innerHTML = `<i class="bi bi-geo-alt me-1"></i><strong>GPS Notice:</strong> Live GPS fix was not acquired. Showing stores around your selected farm spot (${escapeHtml(cityName)}). <a href="javascript:void(0)" onclick="openExactLocationModal()" class="alert-link">Change Spot</a>`;
    alertBanner.classList.remove("d-none");
  }

  container.innerHTML = `<div class="text-center p-4"><span class="spinner-border text-success"></span><div class="mt-2 text-muted small">Locating seed, fertilizer & input dealers within ${radiusKm} km…</div></div>`;

  // ── Step 2: Query Backend Store Locator API ────────────────────────────────
  let storeData = null;
  try {
    const resp = await fetch(`/api/stores/nearby?lat=${lat}&lon=${lon}&radius=${radiusKm}`);
    const json = await resp.json();
    if (json.success && json.data) {
      storeData = json.data;
    } else {
      throw new Error(json.error || "Unable to retrieve stores from locator service.");
    }
  } catch (err) {
    container.innerHTML = `
      <div class="card-custom p-4 text-center text-muted">
        <i class="bi bi-exclamation-triangle fs-1 mb-3 d-block text-danger"></i>
        <h6>Agricultural Store Service Notice</h6>
        <p class="small text-danger">${escapeHtml(err.message || 'The store locator service encountered an unexpected error.')}</p>
        <button class="btn btn-outline-success btn-sm mt-2" onclick="loadNearbyStores();">
          <i class="bi bi-arrow-clockwise me-1"></i>Retry Search
        </button>
      </div>`;
    return;
  }

  const stores = storeData.stores || [];

  // Notify if OSM directory was unreachable
  if (storeData.osm_status === "unavailable" && alertBanner && alertText) {
    alertText.innerHTML = `<i class="bi bi-info-circle me-1"></i><strong>Directory Notice:</strong> Showing locally verified agricultural dealers. OpenStreetMap public directory was temporarily unreachable.`;
    alertBanner.classList.remove("d-none");
  }

  // ── Step 3: Render Store Cards ─────────────────────────────────────────────
  if (stores.length === 0) {
    container.innerHTML = `
      <div class="card-custom p-4 text-center text-muted">
        <i class="bi bi-shop fs-1 mb-3 d-block text-secondary"></i>
        <h6>No agricultural stores found within ${radiusKm} km</h6>
        <p class="small">Try expanding your search radius to 25 km or 50 km, or select a nearby town.</p>
        <div class="d-flex justify-content-center gap-2 mt-3 flex-wrap">
          <button class="btn btn-outline-success btn-sm fw-bold" onclick="if(document.getElementById('stores-radius-select')) { document.getElementById('stores-radius-select').value = '50'; loadNearbyStores(); }">
            <i class="bi bi-arrows-expand me-1"></i>Expand to 50 km
          </button>
          <button class="btn btn-success btn-sm fw-bold" onclick="openExactLocationModal();">
            <i class="bi bi-pin-map-fill me-1"></i>Select Location on Map
          </button>
        </div>
      </div>`;
    return;
  }

  container.innerHTML = `
    <div class="d-flex justify-content-between align-items-center mb-2 px-1">
      <div class="small text-muted">
        <i class="bi bi-pin-map-fill me-1 text-success"></i>
        <strong>${stores.length}</strong> store${stores.length !== 1 ? "s" : ""} found within <strong>${radiusKm} km</strong> of <strong>${escapeHtml(cityName)}</strong>
      </div>
      <div class="small text-muted">
        <span class="badge bg-success-subtle text-success border border-success-subtle me-1">Verified: ${storeData.verified_count || 0}</span>
        <span class="badge bg-secondary-subtle text-secondary border border-secondary-subtle">Mapped: ${storeData.osm_count || 0}</span>
      </div>
    </div>`;

  stores.forEach(s => {
    const distNum  = s.distance_km;
    const distText = distNum < 1.0
      ? `${Math.round(distNum * 1000)} m away`
      : `${distNum.toFixed(2)} km away`;

    const distBadgeClass = distNum < 5.0 ? "bg-success" : distNum < 15.0 ? "bg-warning text-dark" : "bg-secondary";

    const isVerified = s.verified === true;
    const sourceBadge = isVerified
      ? `<span class="badge bg-success-subtle text-success border border-success-subtle ms-1" title="Verified Agricultural Center"><i class="bi bi-patch-check-fill me-1"></i>Verified Dealer</span>`
      : `<span class="badge bg-info-subtle text-info border border-info-subtle ms-1" title="From OpenStreetMap Directory"><i class="bi bi-geo-alt me-1"></i>OSM Directory</span>`;

    const ratingBadge = s.rating
      ? `<span class="badge bg-warning-subtle text-warning-emphasis border ms-1">⭐ ${s.rating}</span>`
      : "";

    const phoneAvailable = s.phone && s.phone !== "—" && s.phone !== "Not listed in directory";
    const phoneHtml = phoneAvailable
      ? `<p class="mb-1 small"><i class="bi bi-telephone-fill me-1 text-success"></i><a href="${sanitizePhoneUrl(s.phone)}" class="text-decoration-none text-dark fw-bold">${escapeHtml(s.phone)}</a></p>`
      : `<p class="mb-1 small text-muted"><i class="bi bi-telephone me-1"></i>Phone not listed in directory</p>`;

    const inventoryNotice = isVerified
      ? `<div class="small text-success mt-1"><i class="bi bi-check2-circle me-1"></i>${s.inventory_status || 'Verified dealer profile (Call to confirm live stock)'}</div>`
      : `<div class="small text-muted mt-1"><i class="bi bi-info-circle me-1"></i>${s.inventory_status || 'Live stock unverified (OSM directory listing)'}</div>`;

    const card = document.createElement("div");
    card.className = "card-custom p-3 mb-3 shadow-sm";
    card.innerHTML = `
      <div class="d-flex justify-content-between align-items-start gap-2 flex-wrap">
        <div class="flex-grow-1">
          <div class="d-flex align-items-center flex-wrap gap-1 mb-1">
            <h5 class="fw-bold text-success mb-0">${escapeHtml(s.name)}</h5>
            ${sourceBadge}
            ${ratingBadge}
          </div>
          <span class="badge bg-light text-dark border mb-2">${escapeHtml(s.store_type || 'Agricultural Retailer')}</span>
          <p class="text-muted mb-1 small"><i class="bi bi-geo-alt-fill me-1 text-danger"></i>${escapeHtml(s.address || 'Address on file')}</p>
          <p class="text-muted mb-1 font-monospace" style="font-size: 0.72rem;"><i class="bi bi-compass me-1"></i>${s.latitude.toFixed(6)}° N, ${s.longitude.toFixed(6)}° E</p>
          ${phoneHtml}
          ${inventoryNotice}
        </div>
        <div class="text-end flex-shrink-0">
          <div class="badge ${distBadgeClass} fs-6 mb-1">${distText}</div>
          <div class="text-muted" style="font-size:0.65rem;">straight-line distance</div>
          <div class="mt-2">
            <a href="${escapeHtml(sanitizeUrl(s.navigation_url))}" target="_blank" rel="noopener noreferrer" class="btn btn-sm btn-outline-success fw-bold">
              <i class="bi bi-arrow-up-right-circle me-1"></i>Directions
            </a>
          </div>
        </div>
      </div>`;
    container.appendChild(card);
  });
}

// Utility: Haversine formula (km)
function haversineKm(lat1, lon1, lat2, lon2) {
  const R = 6371, toRad = d => d * Math.PI / 180;
  const dLat = toRad(lat2 - lat1), dLon = toRad(lon2 - lon1);
  const a = Math.sin(dLat/2)**2 + Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLon/2)**2;
  return R * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
}



let activeExpertRequestId = null;
let currentAssignedExpert = null;

async function switchConsultationCrop(cropName) {
  const cropSelect = document.getElementById("expert-crop-select");
  if (cropSelect) {
    cropSelect.value = cropName;
    await onExpertCropChanged();
  }
}

async function onExpertCropChanged() {
  const cropSelect = document.getElementById("expert-crop-select");
  if (!cropSelect) return;
  const crop = cropSelect.value;

  try {
    const resp = await fetch(`/api/expert/by-crop?crop=${encodeURIComponent(crop)}`);
    const res = await resp.json();
    if (res.success && res.data) {
      currentAssignedExpert = res.data;
      
      // Update Assigned Specialist Spotlight Card
      const nameEl = document.getElementById("assigned-expert-name");
      if (nameEl) nameEl.textContent = res.data.name;

      const titleEl = document.getElementById("assigned-expert-title");
      if (titleEl) titleEl.textContent = res.data.title;

      const instEl = document.getElementById("assigned-expert-inst");
      if (instEl) instEl.textContent = res.data.institution;

      const specEl = document.getElementById("assigned-expert-spec");
      if (specEl) specEl.innerHTML = `<strong>Focus:</strong> ${escapeHtml(res.data.specialization)}`;

      const avatarEl = document.getElementById("assigned-expert-avatar");
      if (avatarEl) avatarEl.textContent = res.data.avatar || "👨‍🔬";

      const badgeEl = document.getElementById("assigned-expert-badge");
      if (badgeEl) badgeEl.textContent = `⭐ ${res.data.rating} Verified Specialist`;

      // Update Chat Card header
      const chatNameEl = document.getElementById("chat-specialist-name");
      if (chatNameEl) chatNameEl.textContent = `${res.data.name} (${res.data.crop} Specialist)`;

      const chatSubEl = document.getElementById("chat-specialist-subtitle");
      if (chatSubEl) chatSubEl.textContent = `${res.data.title} • ${res.data.institution}`;

      const chatAvatarEl = document.getElementById("chat-specialist-avatar");
      if (chatAvatarEl) chatAvatarEl.textContent = res.data.avatar || "👨‍🔬";
    }
  } catch (err) {
    console.error("Expert fetch error:", err);
  }

  // Update stage treatment preview
  await updateStageTreatmentPreview();
}

async function updateStageTreatmentPreview() {
  const cropSelect = document.getElementById("expert-crop-select");
  const stageSelect = document.getElementById("expert-stage-select");
  if (!cropSelect || !stageSelect) return;

  const crop = cropSelect.value;
  const stage = stageSelect.value;
  const disease = latestScanResult ? latestScanResult.disease_name : "General Disease";

  // Update preview badge styling
  const stageBadge = document.getElementById("preview-stage-badge");
  if (stageBadge) {
    stageBadge.textContent = `${stage} Stage Protocol`;
    stageBadge.className = "badge ";
    if (stage === "Early") stageBadge.classList.add("bg-success");
    else if (stage === "Moderate") stageBadge.classList.add("bg-warning", "text-dark");
    else if (stage === "Severe") stageBadge.classList.add("bg-danger");
    else stageBadge.classList.add("bg-info", "text-dark");
  }

  try {
    const resp = await fetch(`/api/expert/stage-treatment?crop=${encodeURIComponent(crop)}&disease=${encodeURIComponent(disease)}&stage=${encodeURIComponent(stage)}`);
    const res = await resp.json();
    if (res.success && res.data) {
      const t = res.data.treatment;
      
      const objEl = document.getElementById("preview-stage-obj");
      if (objEl) objEl.textContent = t.objective || t.stage_title;

      const orgEl = document.getElementById("preview-organic");
      if (orgEl) orgEl.textContent = t.organic;

      const chemEl = document.getElementById("preview-chemical");
      if (chemEl) {
        if (t.chemical_withheld) {
          chemEl.innerHTML = `<span class="badge bg-danger-subtle text-danger border border-danger-subtle small me-1">WITHHELD</span> <span class="text-danger small">${escapeHtml(t.chemical)}</span>`;
        } else {
          chemEl.textContent = t.chemical;
        }
      }

      const dosEl = document.getElementById("preview-dosage");
      if (dosEl) {
        if (t.chemical_withheld) {
          dosEl.textContent = "• Dosage: Withheld for crop safety";
        } else {
          dosEl.textContent = `• Dosage: ${t.dosage_summary || 'Follow label instructions'}`;
        }
      }

      const cultEl = document.getElementById("preview-cultural");
      if (cultEl) cultEl.innerHTML = `${escapeHtml(t.cultural)} <br><span class="text-success fw-bold">Spray Schedule:</span> ${escapeHtml(t.spray_schedule)}`;
    }
  } catch (err) {
    console.error("Stage treatment fetch error:", err);
  }
}

async function submitExpertConsultationForm(event) {
  event.preventDefault();
  const crop = document.getElementById("expert-crop-select").value;
  const stage = document.getElementById("expert-stage-select").value;
  const title = document.getElementById("expert-issue-title").value;
  const desc = document.getElementById("expert-issue-desc").value;

  const btn = document.getElementById("btn-submit-expert");
  btn.disabled = true;
  btn.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span> Routing Case to Specialist...';

  if (!currentUserProfile) {
    alert("Please log in to submit a consultation request.");
    openUserProfileModal();
    btn.disabled = false;
    btn.innerHTML = '<i class="bi bi-send-check-fill me-1"></i> Send Dossier to Plant Specialist';
    return;
  }

  try {
    let token = await ensureCsrfToken();
    const payload = {
      crop_name: crop,
      selected_stage: stage,
      issue_title: title,
      description: desc,
      disease_scan_data: latestScanResult,
      satellite_data: typeof latestSatelliteData !== "undefined" && latestSatelliteData ? latestSatelliteData.field_analysis : null,
      weather_data: null,
      csrf_token: token
    };

    let resp = await fetch("/api/expert/request", {
      method: "POST",
      credentials: "same-origin",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": token
      },
      body: JSON.stringify(payload)
    });
    let res = await resp.json();

    // Auto-refresh token and retry once if CSRF validation failed
    if (resp.status === 403 && res.error && res.error.toLowerCase().includes("csrf")) {
      console.warn("CSRF verification failed during consultation submission, refreshing token...");
      const refreshedToken = await refreshCsrfToken();
      if (refreshedToken && refreshedToken !== token) {
        payload.csrf_token = refreshedToken;
        resp = await fetch("/api/expert/request", {
          method: "POST",
          credentials: "same-origin",
          headers: {
            "Content-Type": "application/json",
            "X-CSRFToken": refreshedToken
          },
          body: JSON.stringify(payload)
        });
        res = await resp.json();
      }
    }

    btn.disabled = false;
    btn.innerHTML = '<i class="bi bi-send-check-fill me-1"></i> Send Dossier to Plant Specialist';

    if (res.success) {
      activeExpertRequestId = res.data.request_id;
      const specialistName = res.data.assigned_expert || "Plant Specialist";
      alert(`Case successfully assigned to ${specialistName}! Review their stage-specific prescription in the consultation thread.`);
      await loadExpertChatThread(res.data.request_id);
    } else {
      alert("Consultation submission failed: " + (res.error || "Please verify your input fields."));
    }
  } catch (err) {
    btn.disabled = false;
    btn.innerHTML = '<i class="bi bi-send-check-fill me-1"></i> Send Dossier to Plant Specialist';
    console.error("Expert submit error:", err);
    alert("Connection error while submitting consultation.");
  }
}

async function loadExpertChatThread(requestId) {
  activeExpertRequestId = requestId;
  const msgContainer = document.getElementById("expert-thread-messages");
  msgContainer.innerHTML = '<div class="text-center p-3 text-muted"><span class="spinner-border spinner-border-sm text-success me-1"></span> Loading conversation...</div>';

  try {
    const resp = await fetch(`/api/expert/messages/${requestId}`);
    const res = await resp.json();
    if (res.success) {
      msgContainer.innerHTML = "";
      res.data.forEach(m => {
        const msgDiv = document.createElement("div");
        const isFarmer = m.sender_type === "farmer";
        msgDiv.className = `d-flex justify-content-${isFarmer ? 'end' : 'start'} mb-3`;
        
        if (isFarmer) {
          const card = document.createElement("div");
          card.className = "p-3 bg-success text-white rounded-3 shadow-sm";
          card.style.maxWidth = "85%";

          const title = document.createElement("div");
          title.className = "small fw-bold text-white-50 mb-1";
          title.innerHTML = '<i class="bi bi-person-fill me-1"></i> You (Farmer)';

          const body = document.createElement("div");
          body.style.whiteSpace = "pre-line";
          body.style.fontSize = "0.92rem";
          body.textContent = m.message; // Safe textContent avoids XSS

          card.appendChild(title);
          card.appendChild(body);
          msgDiv.appendChild(card);
        } else {
          const isSystem = m.sender_type === "system";
          const expertName = (currentAssignedExpert && currentAssignedExpert.name) ? currentAssignedExpert.name : "Plant Specialist";
          const expertInst = (currentAssignedExpert && currentAssignedExpert.institution) ? currentAssignedExpert.institution : "Agricultural Extension Service";
          const expertAvatar = (currentAssignedExpert && currentAssignedExpert.avatar) ? currentAssignedExpert.avatar : "👨‍🔬";

          const card = document.createElement("div");
          card.className = "p-3 bg-white border border-success-subtle rounded-3 shadow-sm";
          card.style.maxWidth = "90%";

          const header = document.createElement("div");
          header.className = "d-flex align-items-center justify-content-between mb-2 pb-1 border-bottom";

          const nameSpan = document.createElement("span");
          nameSpan.className = "fw-bold text-success";
          nameSpan.textContent = `${expertAvatar} ${expertName}`;

          const badge = document.createElement("span");
          badge.className = isSystem ? "badge bg-info-subtle text-info-emphasis" : "badge bg-success-subtle text-success";
          badge.style.fontSize = "0.72rem";
          badge.textContent = isSystem ? "Automated Advisory" : "Verified Human Expert";

          header.appendChild(nameSpan);
          header.appendChild(badge);

          const instDiv = document.createElement("div");
          instDiv.className = "text-muted small mb-2";
          instDiv.style.fontSize = "0.76rem";
          instDiv.textContent = expertInst;

          const body = document.createElement("div");
          body.className = "text-dark";
          body.style.whiteSpace = "pre-line";
          body.style.fontSize = "0.92rem";
          body.style.lineHeight = "1.5";
          body.textContent = m.message; // Safe textContent avoids XSS

          card.appendChild(header);
          card.appendChild(instDiv);
          card.appendChild(body);
          msgDiv.appendChild(card);
        }
        msgContainer.appendChild(msgDiv);
      });
      msgContainer.scrollTop = msgContainer.scrollHeight;
    } else {
      msgContainer.innerHTML = `<div class="p-3 text-danger text-center"><i class="bi bi-exclamation-triangle me-1"></i> ${escapeHtml(res.error || 'Failed to load thread')}</div>`;
    }
  } catch (err) {
    console.error("Chat fetch error:", err);
  }
}

async function submitExpertChatReply() {
  const inputEl = document.getElementById("expert-reply-input");
  const msg = inputEl.value.trim();
  if (!msg) return;

  if (!activeExpertRequestId) {
    alert("Please submit a case dossier first to establish the consultation thread.");
    return;
  }

  const btn = document.getElementById("btn-send-expert-reply");
  btn.disabled = true;

  try {
    let token = await ensureCsrfToken();
    const payload = {
      request_id: activeExpertRequestId,
      message: msg,
      csrf_token: token
    };

    let resp = await fetch("/api/expert/reply", {
      method: "POST",
      credentials: "same-origin",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": token
      },
      body: JSON.stringify(payload)
    });
    let res = await resp.json();

    // Auto-refresh token and retry once if CSRF validation failed
    if (resp.status === 403 && res.error && res.error.toLowerCase().includes("csrf")) {
      console.warn("CSRF verification failed during expert reply, refreshing token...");
      const refreshedToken = await refreshCsrfToken();
      if (refreshedToken && refreshedToken !== token) {
        payload.csrf_token = refreshedToken;
        resp = await fetch("/api/expert/reply", {
          method: "POST",
          credentials: "same-origin",
          headers: {
            "Content-Type": "application/json",
            "X-CSRFToken": refreshedToken
          },
          body: JSON.stringify(payload)
        });
        res = await resp.json();
      }
    }

    btn.disabled = false;
    inputEl.value = "";

    if (res.success) {
      await loadExpertChatThread(activeExpertRequestId);
    } else {
      alert("Failed to send reply: " + (res.error || "Unknown error"));
    }
  } catch (err) {
    btn.disabled = false;
    console.error("Expert reply error:", err);
  }
}

function sendQuickExpertQuestion(questionText) {
  const inputEl = document.getElementById("expert-reply-input");
  if (inputEl) {
    inputEl.value = questionText;
    submitExpertChatReply();
  }
}

// -------------------------------------------------------------
// Centralized CSRF Token Management
// -------------------------------------------------------------
function setCsrfToken(token) {
  if (!token || typeof token !== "string") return;
  const clean = token.trim();
  window.csrfToken = clean;
  const meta = document.querySelector('meta[name="csrf-token"]');
  if (meta) {
    meta.setAttribute("content", clean);
  }
  const formInput = document.getElementById("expert-csrf-token");
  if (formInput) {
    formInput.value = clean;
  }
}

function getCsrfToken() {
  if (window.csrfToken && typeof window.csrfToken === "string" && window.csrfToken.trim()) {
    return window.csrfToken.trim();
  }
  const meta = document.querySelector('meta[name="csrf-token"]');
  if (meta && meta.content && meta.content.trim()) {
    return meta.content.trim();
  }
  const formInput = document.getElementById("expert-csrf-token");
  if (formInput && formInput.value && formInput.value.trim()) {
    return formInput.value.trim();
  }
  return "";
}

async function refreshCsrfToken() {
  try {
    const resp = await fetch("/api/csrf-token", { credentials: "same-origin" });
    if (resp.ok) {
      const res = await resp.json();
      if (res.success && res.csrf_token) {
        setCsrfToken(res.csrf_token);
        return res.csrf_token;
      }
    }
  } catch (e) {
    console.warn("Failed to refresh CSRF token:", e);
  }
  return getCsrfToken();
}

async function ensureCsrfToken() {
  let token = getCsrfToken();
  if (!token) {
    token = await refreshCsrfToken();
  }
  return token;
}

// Initialize CSRF token from DOM meta tag on script execution
(function initCsrfOnLoad() {
  const meta = document.querySelector('meta[name="csrf-token"]');
  if (meta && meta.content) {
    setCsrfToken(meta.content);
  }
})();

async function loadHistoryTab() {
  const tableBody = document.getElementById("history-table-body");
  if (!tableBody) return;

  try {
    const resp = await fetch("/api/history");
    const res = await resp.json();

    if (resp.status === 401) {
      tableBody.innerHTML = `
        <tr>
          <td colspan="6" class="text-center p-4">
            <div class="text-warning fs-3 mb-2"><i class="bi bi-shield-lock-fill"></i></div>
            <h6 class="fw-bold text-dark">Personal Records Protected</h6>
            <p class="text-muted small mb-2">Please log in to access your confidential crop diagnosis history and field alerts.</p>
            <button class="btn btn-sm btn-success fw-bold px-3" onclick="openUserProfileModal();">
              <i class="bi bi-box-arrow-in-right me-1"></i> Log In to View History
            </button>
          </td>
        </tr>
      `;
      return;
    }

    if (res.success) {
      tableBody.innerHTML = "";
      const scans = res.data.scans || [];
      if (scans.length === 0) {
        tableBody.innerHTML = '<tr><td colspan="6" class="text-center text-muted p-4">No scan history recorded for your account yet.</td></tr>';
        return;
      }
      scans.forEach(s => {
        const row = document.createElement("tr");
        row.innerHTML = `
          <td><strong>${escapeHtml(s.crop_name)}</strong></td>
          <td>${escapeHtml(s.disease_name)}</td>
          <td><span class="badge ${s.severity_level === 'Healthy' ? 'bg-success' : 'bg-warning'}">${escapeHtml(s.severity_level)}</span></td>
          <td>${escapeHtml(s.disease_confidence)}%</td>
          <td>${escapeHtml(s.affected_area_percent)}%</td>
          <td>${escapeHtml(s.created_at || 'Recent')}</td>
        `;
        tableBody.appendChild(row);
      });
    } else {
      tableBody.innerHTML = `<tr><td colspan="6" class="text-center text-danger p-3">${escapeHtml(res.error || 'Failed to retrieve records')}</td></tr>`;
    }
  } catch (err) {
    console.error("History fetch error:", err);
    tableBody.innerHTML = '<tr><td colspan="6" class="text-center text-danger p-3">Connection error retrieving records.</td></tr>';
  }
}

// -------------------------------------------------------------
// User Profile & Authentication Handlers
// -------------------------------------------------------------
let currentUserProfile = null;

async function checkAuthStatus() {
  try {
    const resp = await fetch("/api/user/profile", { credentials: "same-origin" });
    if (resp.ok) {
      const res = await resp.json();
      if (res.success && res.data) {
        currentUserProfile = res.data;
        if (res.csrf_token) setCsrfToken(res.csrf_token);
        localStorage.setItem("trcef_user", JSON.stringify(currentUserProfile));
      }
    } else {
      currentUserProfile = null;
      localStorage.removeItem("trcef_user");
    }
  } catch (e) {
    currentUserProfile = null;
  }
  updateNavbarUserDisplay();
}

function openUserProfileModal() {
  const modalEl = document.getElementById("userProfileModal");
  if (!modalEl) return;

  if (currentUserProfile) {
    document.getElementById("prof-name-input").value = currentUserProfile.name || "";
    document.getElementById("prof-phone-input").value = currentUserProfile.phone || "";
    document.getElementById("prof-email-input").value = currentUserProfile.email || "";
    document.getElementById("prof-location-input").value = currentUserProfile.location_name || "";
    document.getElementById("prof-crop-input").value = currentUserProfile.primary_crop || "Tomato";
    document.getElementById("prof-lang-input").value = currentUserProfile.preferred_language || currentLanguage || "en";
  }

  const modal = new bootstrap.Modal(modalEl);
  modal.show();
}

async function saveUserProfileForm(event) {
  event.preventDefault();
  if (!currentUserProfile) {
    alert("Please log in before editing profile information.");
    return;
  }

  const name = document.getElementById("prof-name-input").value.trim();
  const phone = document.getElementById("prof-phone-input").value.trim();
  const email = document.getElementById("prof-email-input").value.trim();
  const location = document.getElementById("prof-location-input").value.trim();
  const crop = document.getElementById("prof-crop-input").value;
  const lang = document.getElementById("prof-lang-input").value;

  const btn = document.getElementById("btn-save-profile");
  if (btn) btn.disabled = true;

  try {
    const token = await ensureCsrfToken();
    const resp = await fetch("/api/user/profile/update", {
      method: "POST",
      credentials: "same-origin",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": token
      },
      body: JSON.stringify({
        name: name,
        phone: phone,
        email: email,
        location_name: location,
        preferred_language: lang,
        primary_crop: crop,
        csrf_token: token
      })
    });
    const res = await resp.json();
    if (btn) btn.disabled = false;

    if (res.success) {
      currentUserProfile.name = name;
      currentUserProfile.phone = phone;
      currentUserProfile.email = email;
      currentUserProfile.location_name = location;
      currentUserProfile.primary_crop = crop;
      currentUserProfile.preferred_language = lang;

      localStorage.setItem("trcef_user", JSON.stringify(currentUserProfile));
      updateNavbarUserDisplay();

      if (lang !== currentLanguage) {
        document.getElementById("language-selector").value = lang;
        setLanguage(lang);
      }

      const modalEl = document.getElementById("userProfileModal");
      const modalInstance = bootstrap.Modal.getInstance(modalEl);
      if (modalInstance) modalInstance.hide();

      alert(`Profile updated successfully! Active User: ${name} (${location})`);
    } else {
      alert("Profile update failed: " + (res.error || "Please verify your input fields."));
    }
  } catch (e) {
    if (btn) btn.disabled = false;
    console.error("Profile update error:", e);
    alert("Connection error during profile update.");
  }
}

async function submitUserLogin(event) {
  event.preventDefault();
  const idInput = document.getElementById("login-identifier-input").value.trim();
  const pwInput = document.getElementById("login-password-input").value.trim();

  if (!idInput) {
    alert("Phone number or email is required.");
    return;
  }
  if (!pwInput) {
    alert("Password is required.");
    return;
  }

  const btn = document.getElementById("btn-login-submit");
  if (btn) btn.disabled = true;

  try {
    const token = await ensureCsrfToken();
    const resp = await fetch("/api/user/login", {
      method: "POST",
      credentials: "same-origin",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": token
      },
      body: JSON.stringify({ identifier: idInput, password: pwInput, csrf_token: token })
    });
    const res = await resp.json();
    if (btn) btn.disabled = false;

    if (resp.status === 403 && res.needs_password_init) {
      const initNow = confirm("This legacy account has not set a password yet. Would you like to initialize your password now?");
      if (initNow) {
        promptInitPassword(idInput);
      }
      return;
    }

    if (res.success && res.data) {
      currentUserProfile = res.data;
      if (res.csrf_token) setCsrfToken(res.csrf_token);
      localStorage.setItem("trcef_user", JSON.stringify(currentUserProfile));
      updateNavbarUserDisplay();

      const modalEl = document.getElementById("userProfileModal");
      const modalInstance = bootstrap.Modal.getInstance(modalEl);
      if (modalInstance) modalInstance.hide();

      alert(`Welcome, ${currentUserProfile.name}! Logged in successfully.`);
      loadHistoryTab();
    } else {
      alert("Login failed: " + (res.error || "Invalid credentials"));
    }
  } catch (err) {
    if (btn) btn.disabled = false;
    console.error("Login error:", err);
    alert("Connection error during login.");
  }
}

async function promptInitPassword(defaultIdentifier = "") {
  const identifier = prompt("Enter your registered mobile number or email:", defaultIdentifier || "");
  if (!identifier) return;

  const initToken = prompt("Enter your Single-Use Administrator Initialization Token:");
  if (!initToken) {
    alert("An administrator initialization token is required to set up your legacy password.");
    return;
  }

  const newPassword = prompt("Create a new secure password (at least 8 characters, letters and numbers):");
  if (!newPassword) return;
  if (newPassword.length < 8) {
    alert("Password must be at least 8 characters long.");
    return;
  }

  try {
    const token = await ensureCsrfToken();
    const resp = await fetch("/api/user/init-password", {
      method: "POST",
      credentials: "same-origin",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": token
      },
      body: JSON.stringify({
        identifier: identifier.trim(),
        init_token: initToken.trim(),
        new_password: newPassword.trim(),
        csrf_token: token
      })
    });
    const res = await resp.json();

    if (res.success && res.data) {
      currentUserProfile = res.data;
      if (res.csrf_token) setCsrfToken(res.csrf_token);
      localStorage.setItem("trcef_user", JSON.stringify(currentUserProfile));
      updateNavbarUserDisplay();

      const modalEl = document.getElementById("userProfileModal");
      const modalInstance = bootstrap.Modal.getInstance(modalEl);
      if (modalInstance) modalInstance.hide();

      alert("Password initialized successfully! You are now logged in as " + currentUserProfile.name);
      loadHistoryTab();
    } else {
      alert("Password setup failed: " + (res.error || "Please verify your credentials."));
    }
  } catch (e) {
    console.error("Init password error:", e);
    alert("Connection error during password initialization.");
  }
}

async function promptRegisterAccount() {
  const name = prompt("Enter your Full Name:");
  if (!name || name.trim().length < 2) {
    alert("Please enter a valid name (at least 2 characters).");
    return;
  }
  const phone = prompt("Enter your Mobile Number:");
  if (!phone || phone.trim().length < 7) {
    alert("Please enter a valid mobile number.");
    return;
  }
  const password = prompt("Choose a secure Password (at least 8 characters, letters and numbers):");
  if (!password || password.trim().length < 8) {
    alert("Password must be at least 8 characters long.");
    return;
  }

  try {
    const token = await ensureCsrfToken();
    const resp = await fetch("/api/user/register", {
      method: "POST",
      credentials: "same-origin",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": token
      },
      body: JSON.stringify({
        name: name.trim(),
        phone: phone.trim(),
        password: password.trim(),
        csrf_token: token
      })
    });
    const res = await resp.json();

    if (res.success && res.data) {
      currentUserProfile = res.data;
      if (res.csrf_token) setCsrfToken(res.csrf_token);
      localStorage.setItem("trcef_user", JSON.stringify(currentUserProfile));
      updateNavbarUserDisplay();

      const modalEl = document.getElementById("userProfileModal");
      const modalInstance = bootstrap.Modal.getInstance(modalEl);
      if (modalInstance) modalInstance.hide();

      alert("Registration successful! Welcome to TRCEF, " + currentUserProfile.name);
      loadHistoryTab();
    } else {
      alert("Registration failed: " + (res.error || "Please verify your details."));
    }
  } catch (e) {
    console.error("Register error:", e);
    alert("Connection error during registration.");
  }
}

async function submitUserLogout() {
  try {
    const token = await ensureCsrfToken();
    const resp = await fetch("/api/user/logout", {
      method: "POST",
      credentials: "same-origin",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": token
      },
      body: JSON.stringify({ csrf_token: token })
    });
    const res = await resp.json();
    if (res.csrf_token) {
      setCsrfToken(res.csrf_token);
    } else {
      await refreshCsrfToken();
    }
    currentUserProfile = null;
    localStorage.removeItem("trcef_user");
    updateNavbarUserDisplay();
    alert("Logged out successfully.");
    loadHistoryTab();
  } catch (err) {
    console.error("Logout error:", err);
  }
}

function quickSwitchProfile(name, location, crop, lang, phone = "+91 98765 43210", role = "farmer") {
  // Populate the secure login form with the chosen account's phone
  const idInput = document.getElementById("login-identifier-input");
  const pwInput = document.getElementById("login-password-input");
  if (idInput) idInput.value = phone;
  if (pwInput) pwInput.value = "";

  // Switch to the login tab
  const switchTabBtn = document.getElementById("tab-switch-user");
  if (switchTabBtn) {
    const tabTrigger = new bootstrap.Tab(switchTabBtn);
    tabTrigger.show();
  }

  alert(`Selected demo profile: ${name} (${phone}). Please enter the account password to log in, or click 'Set Password' if this account is uninitialized.`);
}

function updateNavbarUserDisplay() {
  const navNameEl = document.getElementById("nav-user-name");
  const logoutBtn = document.getElementById("nav-logout-btn");

  if (!currentUserProfile) {
    if (navNameEl) navNameEl.textContent = "Guest (Click to Login)";
    if (logoutBtn) logoutBtn.style.display = "none";
    return;
  }

  if (navNameEl) {
    let name = currentUserProfile.name || "Farmer";
    let role = currentUserProfile.role === "expert" ? "(Expert)" : "(Farmer)";
    const lang = (typeof currentLanguage !== "undefined") ? currentLanguage : "en";
    if (typeof translateText === "function" && lang !== "en") {
      name = translateText(name, lang);
      role = translateText(role, lang);
    }
    navNameEl.textContent = `${name} ${role}`;
  }
  if (logoutBtn) logoutBtn.style.display = "inline-block";
}

// Initial sync on startup and language change reactivity
document.addEventListener("DOMContentLoaded", () => {
  checkAuthStatus();
});

window.addEventListener("languageChanged", () => {
  updateNavbarUserDisplay();
});

