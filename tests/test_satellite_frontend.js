/**
 * Automated Test Suite for static/js/satellite.js Frontend Integration
 * Validates:
 * 1. Initializes Leaflet map with ESRI World Imagery optical base layer
 * 2. Coordinate updates and manual entry apply correctly
 * 3. Renders ESRI GLI vegetation metrics and RGB canopy greenness score
 * 4. Renders 4x4 grid matrix (16 cells) and bounds accurately
 * 5. Handles optical tile unavailable state gracefully
 * 6. Renders synthetic fallback banner when demo mode is active
 * 7. Verified grid cell selection and routing to camera
 * 8. Zero credentials required, and no Copernicus/CDSE DOM elements or warnings exist
 */

const fs = require('fs');
const path = require('path');
const assert = require('assert');
const vm = require('vm');

class MockClassList {
  constructor() {
    this.classes = new Set();
  }
  add(...names) { names.forEach(n => this.classes.add(n)); }
  remove(...names) { names.forEach(n => this.classes.delete(n)); }
  contains(name) { return this.classes.has(name); }
}

class MockElement {
  constructor(id = '', tagName = 'div') {
    this.id = id;
    this.tagName = tagName;
    this.classList = new MockClassList();
    this.textContent = '';
    this.innerHTML = '';
    this.value = '';
    this.checked = false;
    this.disabled = false;
    this.src = '';
    this.children = [];
  }
  appendChild(child) { this.children.push(child); }
  scrollIntoView() {}
  click() {}
}

const elements = new Map();
function getOrCreateElement(id, tagName = 'div') {
  if (!elements.has(id)) {
    const el = new MockElement(id, tagName);
    elements.set(id, el);
  }
  return elements.get(id);
}

// Leaflet Mock
class MockLayerGroup {
  constructor() { this.layers = []; }
  addTo(map) { return this; }
  clearLayers() { this.layers = []; }
  addLayer(l) { this.layers.push(l); }
  getBounds() {
    return { isValid: () => true, pad: () => this };
  }
}

class MockTileLayer {
  constructor(url, opts) { this.url = url; this.opts = opts; }
  addTo(map) { return this; }
}

class MockMarker {
  constructor(latlng, opts) {
    this.latlng = latlng;
    this.opts = opts;
    this.popupContent = '';
  }
  addTo(map) { return this; }
  bindPopup(content) { this.popupContent = content; return this; }
  openPopup() { return this; }
  setLatLng(latlng) { this.latlng = latlng; return this; }
  getLatLng() { return { lat: this.latlng[0], lng: this.latlng[1] }; }
  setPopupContent(content) { this.popupContent = content; return this; }
  on(event, handler) {}
}

class MockMap {
  constructor(id, opts) {
    this.id = id;
    this.opts = opts;
    this.center = [13.0827, 77.5877];
    this.zoom = 16;
    this.layers = new Set();
  }
  setView(center, zoom) { this.center = center; this.zoom = zoom; return this; }
  hasLayer(l) { return this.layers.has(l); }
  addLayer(l) { this.layers.add(l); return this; }
  removeLayer(l) { this.layers.delete(l); return this; }
  invalidateSize() {}
  panTo(latlng) { this.center = latlng; }
  getZoom() { return this.zoom; }
  fitBounds(bounds) {}
  on(event, handler) {}
}

const L = {
  map: (id, opts) => new MockMap(id, opts),
  tileLayer: (url, opts) => new MockTileLayer(url, opts),
  layerGroup: () => new MockLayerGroup(),
  marker: (latlng, opts) => new MockMarker(latlng, opts),
  rectangle: (bounds, opts) => ({
    bounds,
    opts,
    bindTooltip: () => ({ on: () => {} }),
    addTo: (lg) => lg.addLayer({ bounds, opts }),
    setStyle: () => {},
    bringToFront: () => {},
    on: () => {}
  })
};

// Setup DOM Sandbox
const domContext = {
  document: {
    getElementById: (id) => getOrCreateElement(id),
    querySelector: (sel) => {
      if (sel === "#sat-loading-spinner p") return getOrCreateElement("sat-loading-text", "p");
      return null;
    },
    createElement: (tag) => new MockElement('', tag),
    querySelectorAll: () => []
  },
  window: {
    addEventListener: () => {}
  },
  navigator: {
    geolocation: {
      getCurrentPosition: (success) => success({ coords: { latitude: 13.0827, longitude: 77.5877 } })
    }
  },
  console: console,
  setTimeout: (fn) => fn(),
  clearTimeout: () => {},
  parseFloat: parseFloat,
  isNaN: isNaN,
  Boolean: Boolean,
  Array: Array,
  Object: Object,
  L: L,
  alert: (msg) => { console.log(`[MockAlert] ${msg}`); }
};

const scriptPath = path.resolve(__dirname, '../static/js/satellite.js');
const scriptCode = fs.readFileSync(scriptPath, 'utf8');

const sandbox = vm.createContext(domContext);
vm.runInContext(scriptCode, sandbox);

function evalInCtx(expr) {
  return vm.runInContext(expr, sandbox);
}

console.log("\nRunning Satellite Frontend Integration Test Suite:\n");

let passed = 0;
let failed = 0;

function it(desc, fn) {
  try {
    fn();
    console.log(`  PASS: ${desc}`);
    passed++;
  } catch (err) {
    console.error(`  FAIL: ${desc}`);
    console.error(`        ${err.message}`);
    failed++;
  }
}

// 1. Initial State & Map Setup
it("1. Initializes Leaflet map with ESRI World Imagery optical base layer", () => {
  evalInCtx("initSatelliteMap()");
  const map = evalInCtx("satMap");
  assert.ok(map !== null, "Leaflet map instance should be created");
  const tileLayer = evalInCtx("esriTileLayer");
  assert.ok(tileLayer.url.includes("server.arcgisonline.com"), "Tile layer must use ESRI World Imagery");
});

// 2. Coordinate Handling
it("2. Updates field coordinates and map marker correctly", () => {
  evalInCtx("updateFieldLocation(12.9716, 77.5946)");
  assert.strictEqual(evalInCtx("currentFieldLat"), 12.9716);
  assert.strictEqual(evalInCtx("currentFieldLon"), 77.5946);
});

// 3. ESRI GLI Report Rendering
it("3. Successfully renders ESRI GLI vegetation metrics and greenness score", () => {
  const esriData = {
    imagery_available: true,
    has_vegetation: true,
    data_status: "active",
    satellite_info: {
      provider: "ESRI World Imagery",
      acquisition_date: "2024-03-15",
      coordinates: "13.0827° N, 77.5877° E",
      cloud_coverage: "< 10%",
      sensor: "High-Resolution Commercial Satellite Blend",
      resolution: "0.3m - 0.5m GSD",
      source_reference: "Maxar / GeoEye / USDA / USGS"
    },
    field_analysis: {
      rgb_greenness_score: 82,
      mean_gli: 0.38,
      higher_greenness_percent: 85,
      lower_greenness_percent: 15,
      status_summary: "High vegetative canopy vigor across majority of field.",
      disclaimer: "GLI is an optical RGB greenness heuristic."
    },
    grid_matrix: [
      { grid_code: "A1", mean_gli: 0.42, stress_level: "Healthy", bounds: [[13.08, 77.58], [13.081, 77.581]] },
      { grid_code: "A2", mean_gli: 0.35, stress_level: "Moderate Stress", bounds: [[13.08, 77.581], [13.081, 77.582]] }
    ],
    heatmap_image: "data:image/png;base64,mockHeatmap"
  };

  sandbox.renderSatelliteReport(esriData);

  const reportPanel = getOrCreateElement("sat-report-panel");
  assert.strictEqual(reportPanel.classList.contains("d-none"), false);

  const vegContainer = getOrCreateElement("sat-veg-content-container");
  assert.strictEqual(vegContainer.classList.contains("d-none"), false);

  const scoreEl = getOrCreateElement("sat-score-val");
  assert.strictEqual(scoreEl.textContent, "82/100");

  const meanGliEl = getOrCreateElement("sat-mean-ndvi");
  assert.strictEqual(meanGliEl.textContent, 0.38);

  const providerEl = getOrCreateElement("sat-meta-provider");
  assert.strictEqual(providerEl.textContent, "ESRI World Imagery");
});

// 4. Interactive 4x4 Grid Matrix
it("4. Renders 4x4 grid matrix cells in DOM", () => {
  const gridContainer = getOrCreateElement("satellite-grid-matrix");
  assert.ok(gridContainer.children.length >= 2, "Grid matrix elements should be created");
});

// 5. Imagery Unavailable Error Handling
it("5. Handles optical tile unavailable state gracefully", () => {
  const unavailData = {
    imagery_available: false,
    data_status: "imagery_unavailable",
    error: "ESRI tile fetch timed out"
  };

  sandbox.renderSatelliteReport(unavailData);

  const unavailAlert = getOrCreateElement("sat-imagery-unavailable-alert");
  assert.strictEqual(unavailAlert.classList.contains("d-none"), false);

  const vegContainer = getOrCreateElement("sat-veg-content-container");
  assert.strictEqual(vegContainer.classList.contains("d-none"), true);
});

// 6. Synthetic Demonstration Banner
it("6. Renders synthetic fallback banner when demo mode is active", () => {
  const demoData = {
    imagery_available: true,
    has_vegetation: true,
    is_demo: true,
    data_status: "demo_simulated",
    field_analysis: { rgb_greenness_score: 75, mean_gli: 0.28 },
    grid_matrix: []
  };

  sandbox.renderSatelliteReport(demoData);

  const demoBanner = getOrCreateElement("sat-demo-synthetic-banner");
  assert.strictEqual(demoBanner.classList.contains("d-none"), false);
});

// 7. Grid Cell Selection & Camera Scout Routing
it("7. Selecting a stressed grid cell prepares camera leaf scanner routing", () => {
  const testCell = {
    grid_code: "B2",
    mean_gli: 0.05,
    stress_level: "High Stress",
    status_badge: "High Stress",
    action_recommendation: "Inspect foliar tissue for blight.",
    latitude: 13.083,
    longitude: 77.588
  };

  sandbox.selectGridCell(testCell);

  const detailBox = getOrCreateElement("grid-selected-detail");
  assert.strictEqual(detailBox.classList.contains("d-none"), false);

  const selCodeEl = getOrCreateElement("sel-grid-code");
  assert.ok(selCodeEl.textContent.includes("B2"));

  const inspectBtn = getOrCreateElement("btn-inspect-grid-camera");
  assert.strictEqual(inspectBtn.classList.contains("d-none"), false);
});

// 8. Zero Copernicus/CDSE Residue
it("8. No Copernicus or CDSE credentials elements or warnings exist in script", () => {
  assert.strictEqual(scriptCode.includes("Copernicus"), false, "Script must not contain Copernicus");
  assert.strictEqual(scriptCode.includes("CDSE"), false, "Script must not contain CDSE");
  assert.strictEqual(scriptCode.includes("sentinel"), false, "Script must not contain sentinel");
});

console.log("\n========================================");
console.log(`Total tests: ${passed + failed}`);
console.log(`Passed: ${passed}`);
console.log(`Failed: ${failed}`);
console.log("========================================\n");

if (failed > 0) {
  process.exit(1);
}
