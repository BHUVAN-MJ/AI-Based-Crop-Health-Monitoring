/**
 * Automated Test Suite for static/js/camera.js Frontend Integration
 * Tests all 16 requirements defined in the Phase 2 specification.
 */

const fs = require('fs');
const path = require('path');
const assert = require('assert');
const vm = require('vm');

// Create mock browser DOM environment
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
    this.disabled = false;
    this.src = '';
    this.srcObject = null;
    this.videoWidth = 640;
    this.videoHeight = 480;
    this.readyState = 4;
    this.children = [];
    this.options = [];
  }
  appendChild(child) { this.children.push(child); }
  scrollIntoView() {}
  click() {}
  getBoundingClientRect() {
    return { top: 0, left: 0, width: 200, height: 200 };
  }
}

const elements = new Map();
function getOrCreateElement(id, tagName = 'div') {
  if (!elements.has(id)) {
    const el = new MockElement(id, tagName);
    elements.set(id, el);
  }
  return elements.get(id);
}

class MockFileReader {
  constructor() {
    this.onload = null;
    this.onerror = null;
  }
  readAsDataURL(file) {
    if (file && file.corrupt) {
      if (this.onerror) this.onerror(new Error('Corrupt file'));
    } else {
      setTimeout(() => {
        if (this.onload) {
          this.onload({ target: { result: 'data:image/jpeg;base64,mockValidBase64Data' } });
        }
      }, 5);
    }
  }
}

let localStorageStore = {};
let lastAlert = null;
let stoppedTracks = [];

const mockMediaStream = {
  getTracks: () => [
    { stop: () => { stoppedTracks.push('track-stopped'); } }
  ]
};

const sandbox = {
  console: console,
  setTimeout: setTimeout,
  clearTimeout: clearTimeout,
  setInterval: setInterval,
  clearInterval: clearInterval,
  Promise: Promise,
  FileReader: MockFileReader,
  mockMediaStream: mockMediaStream,
  document: {
    getElementById: (id) => getOrCreateElement(id),
    querySelector: (sel) => {
      if (sel.startsWith('#')) return getOrCreateElement(sel.slice(1));
      if (sel.includes('guide')) return getOrCreateElement('cam-permission-guide');
      if (sel.includes('reticle')) return getOrCreateElement('camera-reticle');
      if (sel.includes('container')) return getOrCreateElement('camera-container');
      return new MockElement('', 'div');
    },
    querySelectorAll: () => [],
    createElement: (tagName) => new MockElement('', tagName),
    addEventListener: () => {}
  },
  window: {
    addEventListener: () => {}
  },
  navigator: {
    mediaDevices: {
      getUserMedia: async (constraints) => {
        if (constraints && constraints.failPermission) {
          const err = new Error('Permission denied');
          err.name = 'NotAllowedError';
          throw err;
        }
        return mockMediaStream;
      }
    }
  },
  localStorage: {
    getItem: (key) => localStorageStore[key] || null,
    setItem: (key, val) => { localStorageStore[key] = String(val); },
    removeItem: (key) => { delete localStorageStore[key]; },
    clear: () => { localStorageStore = {}; }
  },
  alert: (msg) => { lastAlert = msg; },
  currentUserProfile: null
};

// Create VM context and load camera.js
vm.createContext(sandbox);
const cameraJsCode = fs.readFileSync(path.join(__dirname, '../static/js/camera.js'), 'utf8');
vm.runInContext(cameraJsCode, sandbox);

function evalInCtx(expr) {
  return vm.runInContext(expr, sandbox);
}

let passedTests = 0;
let failedTests = 0;

function runTest(name, fn) {
  try {
    fn();
    console.log(`  PASS: ${name}`);
    passedTests++;
  } catch (err) {
    console.error(`  FAIL: ${name}\n        ${err.message}`);
    failedTests++;
  }
}

async function runAsyncTest(name, fn) {
  try {
    await fn();
    console.log(`  PASS: ${name}`);
    passedTests++;
  } catch (err) {
    console.error(`  FAIL: ${name}\n        ${err.message}`);
    failedTests++;
  }
}

async function main() {
  console.log('\nRunning Camera.js Frontend Test Suite (Node/VM Simulated Browser):\n');

  // 1. Test webcam startup and shutdown
  await runAsyncTest('1. Webcam startup and shutdown lifecycle', async () => {
    stoppedTracks = [];
    await evalInCtx('startCamera()');
    assert.strictEqual(evalInCtx('cameraStream'), mockMediaStream);
    const stopBtn = getOrCreateElement('btn-stop-camera');
    assert.strictEqual(stopBtn.classList.contains('d-none'), false);

    evalInCtx('stopCamera()');
    assert.strictEqual(evalInCtx('cameraStream'), null);
    assert.strictEqual(stoppedTracks.length > 0, true);
    assert.strictEqual(stopBtn.classList.contains('d-none'), true);
  });

  // 2. Test mobile camera switching where supported
  await runAsyncTest('2. Camera source toggling (user <-> environment)', async () => {
    stoppedTracks = [];
    assert.strictEqual(evalInCtx('currentFacingMode'), 'user');
    await evalInCtx('toggleCameraSource()');
    assert.strictEqual(evalInCtx('currentFacingMode'), 'environment');
    assert.strictEqual(evalInCtx('cameraStream'), mockMediaStream);
    await evalInCtx('toggleCameraSource()');
    assert.strictEqual(evalInCtx('currentFacingMode'), 'user');
    evalInCtx('stopCamera()');
  });

  // 3. Test image upload validation
  runTest('3. Image upload format and size validation', () => {
    lastAlert = null;
    const badMimeEvent = { target: { files: [{ type: 'application/pdf', size: 1024 }] } };
    evalInCtx('handleImageUpload')(badMimeEvent);
    assert.strictEqual(lastAlert.includes('Unsupported file format'), true);

    lastAlert = null;
    const oversizedEvent = { target: { files: [{ type: 'image/jpeg', size: 25 * 1024 * 1024 }] } };
    evalInCtx('handleImageUpload')(oversizedEvent);
    assert.strictEqual(lastAlert.includes('too large'), true);
  });

  // 4. Test same image uploaded twice (input value reset)
  runTest('4. Same image uploaded twice (fileInput value reset)', () => {
    const inputObj = { value: 'C:\\fakepath\\leaf.jpg', files: [{ type: 'image/jpeg', size: 50000 }] };
    evalInCtx('handleImageUpload')({ target: inputObj });
    assert.strictEqual(inputObj.value, '', 'FileInput value must be cleared immediately to allow re-upload');
  });

  // 5. Test successful disease prediction rendering
  await runAsyncTest('5. Successful disease prediction rendering', async () => {
    const mockSuccessResponse = {
      success: true,
      data: {
        status: 'success',
        plant_detected: true,
        crop_name: 'Tomato',
        crop_confidence: null,
        farmer_selected_crop: 'Tomato',
        disease_name: 'Tomato Early Blight',
        model_score: 0.942,
        pathogen: 'Alternaria solani',
        disease_pattern: 'Concentric necrotic rings',
        visual_damage_level: 'Moderate',
        affected_area_percent: 18.5,
        chemical_withheld: false,
        treatment: {
          stage_title: 'Moderate Stage Protocol',
          organic: 'Bio-fungicide Trichoderma',
          chemical: 'Spray Metalaxyl + Mancozeb',
          dosage: '2.5 g/L',
          preventive: 'Ensure drip irrigation',
          safety: 'Wear PPE gloves',
          application_instructions: 'Dilute in clean water, spray morning',
          expert_name: 'Dr. K. Rao',
          corroborated_expert: 'Dr. K. Rao (UAS)'
        }
      }
    };

    sandbox.fetch = async () => ({
      ok: true,
      status: 200,
      json: async () => mockSuccessResponse
    });

    await evalInCtx('processLeafImage("data:image/jpeg;base64,mock", "Tomato", false)');

    assert.notStrictEqual(evalInCtx('latestScanResult'), null);
    assert.strictEqual(getOrCreateElement('res-crop-name').textContent, 'Tomato');
    assert.strictEqual(getOrCreateElement('res-crop-conf').textContent, 'Manually selected');
    assert.strictEqual(getOrCreateElement('res-disease-name').textContent, 'Tomato Early Blight');
    assert.strictEqual(getOrCreateElement('res-disease-conf').textContent, '94.2% (Model score)');
    assert.strictEqual(getOrCreateElement('res-severity-badge').textContent, 'Moderate Damage');
    assert.strictEqual(getOrCreateElement('treat-expert-badge').classList.contains('d-none'), false);
    assert.strictEqual(getOrCreateElement('treat-app-guide').textContent, 'Dilute in clean water, spray morning');
  });

  // 6. Test unsupported crop handling
  await runAsyncTest('6. Unsupported crop response handling', async () => {
    const mockUnsupported = {
      success: true,
      data: {
        status: 'unsupported_crop',
        plant_detected: true,
        status_message: 'Rice (Paddy) is not in the 14 PlantVillage deep learning crop species.'
      }
    };

    sandbox.fetch = async () => ({
      ok: true,
      status: 200,
      json: async () => mockUnsupported
    });

    lastAlert = null;
    await evalInCtx('processLeafImage("data:image/jpeg;base64,mock", "Rice (Paddy)", false)');

    assert.strictEqual(evalInCtx('latestScanResult'), null, 'latestScanResult must be null on unsupported crop');
    assert.strictEqual(getOrCreateElement('camera-results-panel').classList.contains('d-none'), true);
    assert.strictEqual(getOrCreateElement('camera-status-hud').textContent.includes('not in the 14 PlantVillage'), true);
    assert.strictEqual(lastAlert.includes('not in the 14 PlantVillage'), true);
  });

  // 7. Test model unavailable response
  await runAsyncTest('7. Model unavailable response handling', async () => {
    const mockUnavailable = {
      success: true,
      data: {
        status: 'model_unavailable',
        plant_detected: true,
        message: 'Foliar disease diagnostic model is temporarily unavailable.'
      }
    };

    sandbox.fetch = async () => ({
      ok: true,
      status: 200,
      json: async () => mockUnavailable
    });

    lastAlert = null;
    await evalInCtx('processLeafImage("data:image/jpeg;base64,mock", null, false)');

    assert.strictEqual(evalInCtx('latestScanResult'), null);
    assert.strictEqual(getOrCreateElement('camera-results-panel').classList.contains('d-none'), true);
    assert.strictEqual(getOrCreateElement('camera-status-hud').textContent.includes('temporarily unavailable'), true);
  });

  // 8. Test inference error response
  await runAsyncTest('8. Inference error response handling', async () => {
    const mockErr = {
      success: true,
      data: {
        status: 'inference_error',
        plant_detected: true,
        message: 'Diagnostic inference failed due to invalid tensor.'
      }
    };

    sandbox.fetch = async () => ({
      ok: true,
      status: 200,
      json: async () => mockErr
    });

    lastAlert = null;
    await evalInCtx('processLeafImage("data:image/jpeg;base64,mock", null, false)');

    assert.strictEqual(evalInCtx('latestScanResult'), null);
    assert.strictEqual(getOrCreateElement('camera-results-panel').classList.contains('d-none'), true);
    assert.strictEqual(getOrCreateElement('camera-status-hud').textContent.includes('failed'), true);
  });

  // 9. Test no-leaf detection response
  await runAsyncTest('9. No-leaf detection response handling', async () => {
    const mockNoLeaf = {
      success: true,
      data: {
        plant_detected: false,
        message: 'No leaf or vegetation detected in the frame.'
      }
    };

    sandbox.fetch = async () => ({
      ok: true,
      status: 200,
      json: async () => mockNoLeaf
    });

    lastAlert = null;
    await evalInCtx('processLeafImage("data:image/jpeg;base64,mock", null, false)');

    assert.strictEqual(evalInCtx('latestScanResult'), null);
    assert.strictEqual(getOrCreateElement('camera-results-panel').classList.contains('d-none'), true);
    assert.strictEqual(getOrCreateElement('camera-status-hud').textContent.includes('No leaf or vegetation'), true);
  });

  // 10. Test missing crop confidence display in auto mode
  runTest('10. Missing crop confidence displays "Not independently assessed"', () => {
    evalInCtx('renderScanResults')({
      status: 'success',
      crop_name: 'Potato',
      crop_confidence: null,
      farmer_selected_crop: null, // Auto-mode
      disease_name: 'Potato Healthy',
      model_score: 0.98,
      visual_damage_level: 'Minimal'
    });

    assert.strictEqual(getOrCreateElement('res-crop-conf').textContent, 'Not independently assessed');
  });

  // 11. Test missing treatment instructions fallback
  runTest('11. Missing treatment instructions displays authoritative label fallback', () => {
    evalInCtx('renderScanResults')({
      status: 'success',
      crop_name: 'Tomato',
      crop_confidence: null,
      farmer_selected_crop: 'Tomato',
      disease_name: 'Tomato Target Spot',
      model_score: 0.85,
      visual_damage_level: 'Low',
      treatment: {
        organic: 'Neem spray',
        chemical: 'Copper fungicide',
        application_instructions: '' // Missing instructions
      }
    });

    const appGuide = getOrCreateElement('treat-app-guide').textContent;
    assert.strictEqual(appGuide.includes('Follow the registered product label and consult a qualified agricultural expert'), true);
    assert.strictEqual(appGuide.includes('APSA-80'), false, 'Generic fixed APSA-80 fallback must not exist');
  });

  // 12. Test chemical-withheld response display
  runTest('12. Chemical-withheld response display and expert badge reset', () => {
    evalInCtx('renderScanResults')({
      status: 'success',
      crop_name: 'Blueberry',
      crop_confidence: null,
      disease_name: 'Blueberry Healthy',
      model_score: 0.88,
      visual_damage_level: 'Minimal',
      chemical_withheld: true,
      treatment: {
        chemical_withheld: true,
        chemical: 'Chemical fungicide recommendations are WITHHELD for crop safety.',
        dosage: 'Withheld for crop safety',
        expert_name: null // No expert corroboration
      }
    });

    assert.strictEqual(getOrCreateElement('treat-chemical').textContent.includes('WITHHELD'), true);
    assert.strictEqual(getOrCreateElement('treat-dosage').textContent.includes('Withheld'), true);
    assert.strictEqual(getOrCreateElement('treat-expert-badge').classList.contains('d-none'), true);
  });

  // 13. Test continuous scanning without overlapping requests
  await runAsyncTest('13. Continuous scanning request protection (concurrency guard)', async () => {
    evalInCtx('isScanInProgress = false');
    let fetchCalls = 0;

    // Slow fetch
    sandbox.fetch = () => new Promise(resolve => {
      fetchCalls++;
      setTimeout(() => {
        resolve({
          ok: true,
          json: async () => ({ success: true, data: { status: 'success', plant_detected: true, crop_name: 'Tomato', disease_name: 'Early Blight' } })
        });
      }, 50);
    });

    const p1 = evalInCtx('processLeafImage("img1", null, true)');
    const p2 = evalInCtx('processLeafImage("img2", null, true)'); // Should be blocked by concurrency guard!

    await Promise.all([p1, p2]);
    assert.strictEqual(fetchCalls, 1, 'Overlapping second request must be blocked while first request is in flight');
  });

  // 14. Test stopping automatic scanning
  runTest('14. Stopping automatic scanning terminates timer and resets UI', () => {
    evalInCtx('continuousScanTimer = 12345; isAutoScanActive = true; cameraStream = mockMediaStream;');

    evalInCtx('stopCamera()');
    assert.strictEqual(evalInCtx('continuousScanTimer'), null);
    assert.strictEqual(evalInCtx('isAutoScanActive'), false);
    assert.strictEqual(getOrCreateElement('btn-auto-scan').classList.contains('btn-success'), false);
  });

  // 15. Test scan history saving with authenticated farmer identity
  await runAsyncTest('15. Scan history saving requires genuine farmer identity and valid scan', async () => {
    evalInCtx('latestScanResult = null');
    lastAlert = null;
    await evalInCtx('saveCurrentScanToHistory()');
    assert.strictEqual(lastAlert.includes('No valid diagnostic result'), true);

    // Set valid scan but no user profile
    evalInCtx(`latestScanResult = {
      status: 'success',
      plant_detected: true,
      crop_name: 'Tomato',
      crop_confidence: null,
      disease_name: 'Tomato Early Blight',
      disease_confidence: 90.0,
      visual_damage_level: 'Moderate',
      affected_area_percent: 15.0
    };`);
    sandbox.currentUserProfile = null;
    localStorageStore = {};

    lastAlert = null;
    await evalInCtx('saveCurrentScanToHistory()');
    assert.strictEqual(lastAlert.includes('Active farmer profile not identified'), true);

    // Now set genuine farmer profile in localStorage
    localStorageStore['trcef_user'] = JSON.stringify({ id: 2, name: 'Suresh Gowda' });
    let savedPayload = null;
    sandbox.fetch = async (url, opts) => {
      savedPayload = JSON.parse(opts.body);
      return {
        ok: true,
        json: async () => ({ success: true, data: { scan_id: 10 } })
      };
    };

    lastAlert = null;
    await evalInCtx('saveCurrentScanToHistory()');
    assert.strictEqual(savedPayload.user_id, 2);
    assert.strictEqual(lastAlert.includes('successfully recorded in farmer history'), true);
  });

  // 16. Test expert consultation stage decoupling
  runTest('16. Expert consultation form decouples visual damage from clinical stage', () => {
    // Setup select options
    const stageSelect = getOrCreateElement('expert-stage-select', 'select');
    stageSelect.options = [
      { value: 'Early' }, { value: 'Moderate' }, { value: 'Severe' }, { value: 'Healthy' }
    ];
    stageSelect.value = 'Moderate';

    const descInput = getOrCreateElement('expert-issue-desc', 'textarea');

    // Case A: Minimal visual damage must NOT be forced into Early!
    evalInCtx(`latestScanResult = {
      status: 'success',
      plant_detected: true,
      crop_name: 'Potato',
      disease_name: 'Potato Early Blight',
      visual_damage_level: 'Minimal',
      is_healthy: false,
      affected_area_percent: 2.1
    };`);
    evalInCtx('openExpertConsultWithReport()');
    assert.strictEqual(descInput.value.includes('Stage pending specialist confirmation'), true);
    assert.notStrictEqual(stageSelect.value, 'Early', 'Minimal visual damage must not automatically select Early stage');

    // Case B: Confirmed Healthy foliage maps to Healthy
    evalInCtx(`latestScanResult = {
      status: 'success',
      plant_detected: true,
      crop_name: 'Tomato',
      disease_name: 'Tomato Healthy',
      visual_damage_level: 'Minimal',
      is_healthy: true,
      affected_area_percent: 0.0
    };`);
    evalInCtx('openExpertConsultWithReport()');
    assert.strictEqual(stageSelect.value, 'Healthy');
  });

  console.log(`\n========================================`);
  console.log(`Total tests: ${passedTests + failedTests}`);
  console.log(`Passed: ${passedTests}`);
  console.log(`Failed: ${failedTests}`);
  console.log(`========================================\n`);

  if (failedTests > 0) {
    process.exit(1);
  }
}

main().catch(err => {
  console.error('Fatal test error:', err);
  process.exit(1);
});
