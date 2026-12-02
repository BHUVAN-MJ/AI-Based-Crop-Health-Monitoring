/**
 * Real-Time Leaf Disease Camera Scanner & AI Diagnostic Integration
 * Frontend controller for video capture, frame extraction, image upload,
 * asynchronous inference communication, safe diagnostic rendering, and history archiving.
 */

let cameraStream = null;
let currentCropChoice = null;
let latestScanResult = null;
let currentFacingMode = "user"; // "user" for Laptop Webcam, "environment" for Mobile Rear Camera
let continuousScanTimer = null;
let isAutoScanActive = false;
let isReticleCropEnabled = true; // When true, crops strictly to leaf region inside the green frame

// Request concurrency protection & sequence tracking
let isScanInProgress = false;
let currentScanRequestId = 0;

document.addEventListener("DOMContentLoaded", () => {
  const cropSelect = document.getElementById("camera-crop-mode-select");
  if (cropSelect) {
    cropSelect.addEventListener("change", onCropModeChanged);
  }

  // Update privacy notice to accurately reflect secure server analysis
  const guidePrivacy = document.querySelector("#cam-permission-guide .text-muted");
  if (guidePrivacy) {
    guidePrivacy.innerHTML = '<i class="bi bi-shield-check me-1 text-success"></i> Images are transmitted securely to the backend server for AI foliar analysis and are only archived permanently when you click "Save Scan to History".';
  }
});

/**
 * Handles crop selection changes.
 * Immediately re-scans active camera feed or existing uploaded image with new crop context.
 */
async function onCropModeChanged() {
  const modeSelect = document.getElementById("camera-crop-mode-select");
  const selectedMode = modeSelect ? modeSelect.value : "auto";
  const manualCrop = selectedMode === "auto" ? null : selectedMode;
  currentCropChoice = manualCrop;
  
  const hud = document.getElementById("camera-status-hud");
  if (hud) {
    hud.textContent = manualCrop ? `Crop locked: ${manualCrop}. Scanning...` : "Auto-Detecting crop species & disease...";
  }

  // 1. If camera is live and video has active metadata, capture fresh live frame and re-scan
  const video = document.getElementById("camera-stream");
  if (cameraStream && video && video.readyState >= 2 && video.videoWidth > 0) {
    const frameB64 = captureCurrentFrame();
    if (frameB64) {
      await processLeafImage(frameB64, manualCrop);
      return;
    }
  }

  // 2. If there is an existing scanned/uploaded leaf image, re-scan that image
  if (latestScanResult && latestScanResult.raw_image) {
    await processLeafImage(latestScanResult.raw_image, manualCrop);
    return;
  }

  // 3. Otherwise, update status HUD
  if (hud) {
    hud.textContent = manualCrop ? `Crop set to: ${manualCrop}. Start webcam or upload photo.` : "Align crop leaf within green frame";
  }
}

/**
 * Starts device camera stream (webcam or mobile camera).
 */
async function startCamera(preferredMode = null) {
  if (preferredMode) {
    currentFacingMode = preferredMode;
  }

  const video = document.getElementById("camera-stream");
  const startBtn = document.getElementById("btn-start-camera");
  const stopBtn = document.getElementById("btn-stop-camera");
  const scanBtn = document.getElementById("btn-scan-leaf");
  const flipBtn = document.getElementById("btn-flip-camera");
  const autoScanBtn = document.getElementById("btn-auto-scan");
  const permGuide = document.getElementById("cam-permission-guide");
  const errBanner = document.getElementById("cam-error-banner");
  const hud = document.getElementById("camera-status-hud");

  if (!video) {
    console.error("Camera stream video element not found in DOM.");
    return;
  }

  // Check browser MediaDevices API availability
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
    if (hud) hud.textContent = "❌ Camera API not supported in this browser. Please upload a photo instead.";
    if (errBanner) errBanner.classList.remove("d-none");
    return;
  }

  // Stop any active stream and reset timers before starting new session
  if (continuousScanTimer) {
    clearInterval(continuousScanTimer);
    continuousScanTimer = null;
    isAutoScanActive = false;
    if (autoScanBtn) {
      autoScanBtn.innerHTML = '<i class="bi bi-lightning-charge"></i> <span id="lbl-auto-scan">Auto-Scan: OFF</span>';
      autoScanBtn.classList.remove("btn-success");
      autoScanBtn.classList.add("btn-outline-secondary");
    }
  }

  if (cameraStream) {
    cameraStream.getTracks().forEach(track => track.stop());
    cameraStream = null;
  }

  if (hud) hud.textContent = "⏳ Waiting for camera permission... Click 'Allow' in your browser popup.";

  try {
    const constraints = {
      video: {
        facingMode: { ideal: currentFacingMode },
        width: { ideal: 640 },
        height: { ideal: 480 }
      }
    };
    cameraStream = await navigator.mediaDevices.getUserMedia(constraints);
    video.srcObject = cameraStream;

    // Wait for video metadata to load so dimensions are available
    await new Promise((resolve) => {
      if (video.readyState >= 1) {
        resolve();
      } else {
        video.onloadedmetadata = () => resolve();
      }
    });

    // Hide permission guide & error banner; show active controls
    if (permGuide) permGuide.classList.add("d-none");
    if (errBanner) errBanner.classList.add("d-none");

    if (startBtn) startBtn.classList.add("d-none");
    if (stopBtn) stopBtn.classList.remove("d-none");
    if (scanBtn) scanBtn.disabled = false;
    if (flipBtn) flipBtn.classList.remove("d-none");
    if (autoScanBtn) autoScanBtn.disabled = false;

    const camType = currentFacingMode === "user" ? "💻 Laptop Webcam" : "📱 Mobile Camera";
    if (hud) hud.textContent = `${camType} live! Hold a leaf in frame, then click Scan Leaf.`;

  } catch (err) {
    console.error("Camera access error:", err);

    if (permGuide) permGuide.classList.add("d-none");
    if (errBanner) errBanner.classList.remove("d-none");

    if (hud) {
      if (err.name === "NotAllowedError" || err.name === "PermissionDeniedError") {
        hud.textContent = "❌ Camera access denied. Click the lock icon in your address bar to allow camera access.";
      } else if (err.name === "NotFoundError" || err.name === "DevicesNotFoundError") {
        hud.textContent = "❌ No camera device detected. Please use the 'Upload Leaf Photo' button above.";
      } else if (err.name === "NotReadableError" || err.name === "TrackStartError") {
        hud.textContent = "❌ Camera is in use by another application. Please close other camera apps and retry.";
      } else if (err.name === "OverconstrainedError") {
        hud.textContent = "❌ Camera does not meet resolution constraints. Switching to default camera...";
        // Fallback retry without facingMode constraint
        try {
          cameraStream = await navigator.mediaDevices.getUserMedia({ video: true });
          video.srcObject = cameraStream;
          if (startBtn) startBtn.classList.add("d-none");
          if (stopBtn) stopBtn.classList.remove("d-none");
          if (scanBtn) scanBtn.disabled = false;
          if (errBanner) errBanner.classList.add("d-none");
          hud.textContent = "💻 Fallback Camera live! Center a leaf in the frame.";
        } catch (_) {
          hud.textContent = `❌ Camera error: ${err.message}`;
        }
      } else {
        hud.textContent = `❌ Camera error: ${err.message}`;
      }
    }
  }
}

/**
 * Stops camera stream, releases media tracks, and terminates continuous scanning timers.
 */
function stopCamera() {
  if (continuousScanTimer) {
    clearInterval(continuousScanTimer);
    continuousScanTimer = null;
    isAutoScanActive = false;
    const autoBtn = document.getElementById("btn-auto-scan");
    if (autoBtn) {
      autoBtn.innerHTML = '<i class="bi bi-lightning-charge"></i> <span id="lbl-auto-scan">Auto-Scan: OFF</span>';
      autoBtn.classList.remove("btn-success");
      autoBtn.classList.add("btn-outline-secondary");
    }
  }

  if (cameraStream) {
    cameraStream.getTracks().forEach(track => track.stop());
    cameraStream = null;
  }

  const video = document.getElementById("camera-stream");
  if (video) {
    video.srcObject = null;
  }

  const startBtn = document.getElementById("btn-start-camera");
  const stopBtn = document.getElementById("btn-stop-camera");
  const scanBtn = document.getElementById("btn-scan-leaf");
  const flipBtn = document.getElementById("btn-flip-camera");
  const autoScanBtn = document.getElementById("btn-auto-scan");
  const hud = document.getElementById("camera-status-hud");

  if (startBtn) startBtn.classList.remove("d-none");
  if (stopBtn) stopBtn.classList.add("d-none");
  if (scanBtn) scanBtn.disabled = true;
  if (flipBtn) flipBtn.classList.add("d-none");
  if (autoScanBtn) autoScanBtn.disabled = true;

  if (hud) hud.textContent = "Camera / Webcam stopped";
}

/**
 * Toggles camera source between front (laptop webcam) and rear (environment mobile camera).
 */
function toggleCameraSource() {
  currentFacingMode = (currentFacingMode === "user") ? "environment" : "user";
  return startCamera(currentFacingMode);
}

/**
 * Toggles continuous automated scanning every 2.5 seconds with request overlapping prevention.
 */
function toggleContinuousAutoScan() {
  const autoBtn = document.getElementById("btn-auto-scan");
  const video = document.getElementById("camera-stream");

  if (!cameraStream || !video || video.readyState < 2) {
    alert("Please start the webcam or camera first to enable Continuous Auto-Scan.");
    return;
  }

  if (isAutoScanActive) {
    // Turn OFF
    if (continuousScanTimer) {
      clearInterval(continuousScanTimer);
      continuousScanTimer = null;
    }
    isAutoScanActive = false;
    if (autoBtn) {
      autoBtn.innerHTML = '<i class="bi bi-lightning-charge"></i> <span id="lbl-auto-scan">Auto-Scan: OFF</span>';
      autoBtn.classList.remove("btn-success");
      autoBtn.classList.add("btn-outline-secondary");
    }
    const hud = document.getElementById("camera-status-hud");
    if (hud) hud.textContent = "Continuous auto-scan paused.";
  } else {
    // Turn ON
    isAutoScanActive = true;
    if (autoBtn) {
      autoBtn.innerHTML = '<i class="bi bi-lightning-charge-fill"></i> <span id="lbl-auto-scan">Auto-Scan: ON (2.5s)</span>';
      autoBtn.classList.remove("btn-outline-secondary");
      autoBtn.classList.add("btn-success");
    }
    const hud = document.getElementById("camera-status-hud");
    if (hud) hud.textContent = "⚡ Continuous Auto-Scan active (sampling every 2.5s)...";

    // Immediate initial scan if not already scanning
    if (!isScanInProgress) {
      triggerLeafScan(true);
    }

    // Schedule periodic loop, skipping ticks when an existing request is still in flight
    continuousScanTimer = setInterval(() => {
      if (cameraStream && isAutoScanActive) {
        if (!isScanInProgress) {
          triggerLeafScan(true);
        }
      }
    }, 2500);
  }
}

/**
 * Toggles reticle-only leaf focus cropping.
 */
function toggleReticleCrop() {
  isReticleCropEnabled = !isReticleCropEnabled;
  const btn = document.getElementById("btn-toggle-reticle-crop");
  const mask = document.getElementById("camera-viewfinder-mask");
  const hud = document.getElementById("camera-status-hud");
  
  if (isReticleCropEnabled) {
    if (btn) {
      btn.classList.remove("btn-outline-secondary");
      btn.classList.add("btn-success");
      btn.innerHTML = '<i class="bi bi-crop"></i> <span id="lbl-toggle-reticle-crop">Leaf Focus: ON</span>';
    }
    if (mask) mask.classList.remove("d-none");
    if (hud) hud.textContent = "🌿 Leaf-Focus ON: Capturing strictly inside green frame";
  } else {
    if (btn) {
      btn.classList.remove("btn-success");
      btn.classList.add("btn-outline-secondary");
      btn.innerHTML = '<i class="bi bi-aspect-ratio"></i> <span id="lbl-toggle-reticle-crop">Leaf Focus: OFF</span>';
    }
    if (mask) mask.classList.add("d-none");
    if (hud) hud.textContent = "Full-frame mode: all camera content captured";
  }
}

/**
 * Captures current frame from active video element.
 * Safely crops to the green reticle coordinates when reticle crop is enabled.
 */
function captureCurrentFrame() {
  const video = document.getElementById("camera-stream");
  if (!video || video.readyState < 2 || !video.videoWidth || !video.videoHeight) {
    return null;
  }

  const canvas = document.createElement("canvas");
  const ctx = canvas.getContext("2d");
  if (!ctx) return null;

  const reticle = document.querySelector(".camera-reticle");
  const container = document.querySelector(".camera-container");

  if (isReticleCropEnabled && reticle && container) {
    const cRect = container.getBoundingClientRect();
    const rRect = reticle.getBoundingClientRect();

    if (cRect.width > 0 && cRect.height > 0 && rRect.width > 0 && rRect.height > 0) {
      const scale = Math.max(cRect.width / video.videoWidth, cRect.height / video.videoHeight);
      const renderedWidth = video.videoWidth * scale;
      const renderedHeight = video.videoHeight * scale;
      const offsetX = (cRect.width - renderedWidth) / 2;
      const offsetY = (cRect.height - renderedHeight) / 2;

      const reticleRelX = (rRect.left - cRect.left) - offsetX;
      const reticleRelY = (rRect.top - cRect.top) - offsetY;

      let srcX = reticleRelX / scale;
      let srcY = reticleRelY / scale;
      let srcW = rRect.width / scale;
      let srcH = rRect.height / scale;

      srcX = Math.max(0, Math.min(srcX, video.videoWidth - 10));
      srcY = Math.max(0, Math.min(srcY, video.videoHeight - 10));
      srcW = Math.min(srcW, video.videoWidth - srcX);
      srcH = Math.min(srcH, video.videoHeight - srcY);

      if (srcW > 20 && srcH > 20) {
        canvas.width = Math.round(srcW);
        canvas.height = Math.round(srcH);
        ctx.drawImage(video, srcX, srcY, srcW, srcH, 0, 0, canvas.width, canvas.height);
        return canvas.toDataURL("image/jpeg", 0.92);
      }
    }
  }

  // Full-frame capture
  canvas.width = video.videoWidth;
  canvas.height = video.videoHeight;
  ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
  return canvas.toDataURL("image/jpeg", 0.90);
}

/**
 * Triggers leaf scan from live video stream.
 */
async function triggerLeafScan(isSilent = false) {
  if (isScanInProgress) {
    if (!isSilent) {
      const hud = document.getElementById("camera-status-hud");
      if (hud) hud.textContent = "Diagnostic scan already in progress...";
    }
    return;
  }

  const frameB64 = captureCurrentFrame();
  if (!frameB64) {
    if (!isSilent) alert("Please start the camera stream first, or upload a leaf photo.");
    return;
  }
  
  const modeSelect = document.getElementById("camera-crop-mode-select");
  const selectedMode = modeSelect ? modeSelect.value : "auto";
  const manualCrop = selectedMode === "auto" ? null : selectedMode;
  
  await processLeafImage(frameB64, manualCrop, isSilent);
}

/**
 * Handles leaf photo upload with format and size validation.
 * Clears input value after selection to allow uploading the same image again.
 */
async function handleImageUpload(event) {
  const fileInput = event.target;
  const file = fileInput && fileInput.files ? fileInput.files[0] : null;
  if (!file) return;

  // Clear file input value immediately so user can select the same file again
  fileInput.value = "";

  // Validate supported image formats (JPEG, PNG, WebP)
  const validMimeTypes = ["image/jpeg", "image/png", "image/webp", "image/jpg"];
  if (file.type && !validMimeTypes.includes(file.type.toLowerCase())) {
    alert("Unsupported file format. Please upload a standard leaf image (JPEG, PNG, or WebP).");
    return;
  }

  // Validate upload file size against backend 20 MB Base64 payload limit (15 MB raw file max)
  const maxBytes = 15 * 1024 * 1024; // 15 MB
  if (file.size > maxBytes) {
    alert("Image file is too large (maximum 15 MB). Please select a compressed or smaller photo.");
    return;
  }

  const modeSelect = document.getElementById("camera-crop-mode-select");
  const selectedMode = modeSelect ? modeSelect.value : "auto";
  const manualCrop = selectedMode === "auto" ? null : selectedMode;

  const reader = new FileReader();
  reader.onerror = () => {
    alert("Failed to read image file. The file may be corrupt or inaccessible.");
  };
  reader.onload = async (e) => {
    const b64 = e.target.result;
    if (!b64 || typeof b64 !== "string") {
      alert("Invalid image data read from file.");
      return;
    }
    await processLeafImage(b64, manualCrop, false);
  };
  reader.readAsDataURL(file);
}

/**
 * Transmits leaf image to Flask backend `/api/camera/detect` endpoint.
 * Enforces single-request concurrency protection, sequence ordering, and granular status inspection.
 */
async function processLeafImage(imageB64, manualCrop = null, isSilent = false) {
  // Concurrency guard: do not allow overlapping scan requests
  if (isScanInProgress) {
    return;
  }
  isScanInProgress = true;
  const thisRequestId = ++currentScanRequestId;

  const resultsContainer = document.getElementById("camera-results-panel");
  const spinner = document.getElementById("camera-scan-spinner");
  const hud = document.getElementById("camera-status-hud");

  if (!isSilent) {
    if (spinner) spinner.classList.remove("d-none");
    if (resultsContainer) resultsContainer.classList.add("d-none");
  }

  try {
    const resp = await fetch("/api/camera/detect", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        image: imageB64,
        manual_crop: manualCrop
      })
    });

    // Handle HTTP-level errors (4xx, 5xx)
    if (!resp.ok) {
      let errorMsg = `Server error (HTTP ${resp.status})`;
      try {
        const errJson = await resp.json();
        if (errJson && errJson.error) errorMsg = errJson.error;
      } catch (_) {}

      // Reject stale out-of-order response
      if (thisRequestId !== currentScanRequestId) return;

      latestScanResult = null;
      if (resultsContainer) resultsContainer.classList.add("d-none");
      if (hud) hud.textContent = `❌ Scan failed: ${errorMsg}`;
      if (!isSilent) alert(`Diagnostic request failed: ${errorMsg}`);
      return;
    }

    const res = await resp.json();

    // Reject stale out-of-order response
    if (thisRequestId !== currentScanRequestId) return;

    if (!res || !res.success) {
      latestScanResult = null;
      if (resultsContainer) resultsContainer.classList.add("d-none");
      const errDetail = (res && res.error) ? res.error : "Unknown backend diagnostic error";
      if (hud) hud.textContent = `❌ Scan failed: ${errDetail}`;
      if (!isSilent) alert(`Scan failed: ${errDetail}`);
      return;
    }

    const data = res.data;

    // Check plant detection presence
    if (!data || !data.plant_detected) {
      latestScanResult = null;
      if (resultsContainer) resultsContainer.classList.add("d-none");
      const noPlantMsg = (data && data.message) ? data.message : "No plant leaf detected in the frame. Please align the leaf clearly inside the green reticle.";
      if (hud) hud.textContent = `⚠️ ${noPlantMsg}`;
      if (!isSilent) alert(noPlantMsg);
      return;
    }

    // Inspect granular backend diagnostic status
    const status = data.status;

    if (status === "unsupported_crop") {
      latestScanResult = data;
      latestScanResult.raw_image = imageB64;
      renderScanResults(data);
      const cropName = data.crop_name || "Selected Crop";
      const sevLevel = data.visual_damage_level || data.severity_level || "Assessed";
      if (hud) hud.textContent = `🟢 Captured for ${cropName} • Visual Scan (${sevLevel} Damage)`;
      return;
    }

    if (status === "model_unavailable") {
      latestScanResult = null;
      if (resultsContainer) resultsContainer.classList.add("d-none");
      const msg = data.message || "Foliar disease diagnostic model is temporarily unavailable. Please check backend model weights.";
      if (hud) hud.textContent = `⚠️ ${msg}`;
      if (!isSilent) alert(msg);
      return;
    }

    if (status === "inference_error") {
      latestScanResult = null;
      if (resultsContainer) resultsContainer.classList.add("d-none");
      const msg = data.message || data.error || "Diagnostic inference encountered an error.";
      if (hud) hud.textContent = `❌ ${msg}`;
      if (!isSilent) alert(`Diagnostic Inference Error: ${msg}`);
      return;
    }

    if (status === "crop_mismatch_warning") {
      latestScanResult = data;
      latestScanResult.raw_image = imageB64;
      renderScanResults(data);
      const cropName = data.crop_name || "Selected Crop";
      const diseaseName = (data.selected_crop_candidate && data.selected_crop_candidate.disease_name)
        ? data.selected_crop_candidate.disease_name
        : (data.disease_name || "Condition");
      const sevLevel = data.visual_damage_level || data.severity_level || "Assessed";
      if (hud) hud.textContent = `🟢 Scanned: ${cropName} • ${diseaseName} (${sevLevel} Damage)`;
      return;
    }

    // Only render when backend returned confirmed success diagnosis
    if (status === "success") {
      latestScanResult = data;
      latestScanResult.raw_image = imageB64;

      renderScanResults(data);

      if (hud) {
        const cropName = data.crop_name || "Plant";
        const diseaseName = data.disease_name || "Condition";
        const sevLevel = data.visual_damage_level || data.severity_level || "Assessed";
        hud.textContent = `🟢 Scanned: ${cropName} • ${diseaseName} (${sevLevel} Damage)`;
      }
    } else {
      latestScanResult = null;
      if (resultsContainer) resultsContainer.classList.add("d-none");
      if (hud) hud.textContent = `⚠️ Unrecognized diagnostic status: ${status}`;
    }

  } catch (err) {
    if (thisRequestId === currentScanRequestId) {
      latestScanResult = null;
      if (resultsContainer) resultsContainer.classList.add("d-none");
      if (hud) hud.textContent = "❌ Network connection error during diagnosis.";
      if (!isSilent) {
        console.error("Leaf inference error:", err);
        alert("Network or connection error while contacting diagnostic service.");
      }
    }
  } finally {
    if (thisRequestId === currentScanRequestId) {
      isScanInProgress = false;
      if (!isSilent && spinner) {
        spinner.classList.add("d-none");
      }
    }
  }
}

/**
 * Safely renders confirmed diagnostic results to the DOM.
 * Sanitizes outputs with textContent, resets previous treatment states, and respects chemical withholding.
 */
function renderScanResults(data) {
  if (!data) return;

  const panel = document.getElementById("camera-results-panel");
  if (!panel) return;
  panel.classList.remove("d-none");

  // 1. Crop Information
  const cropNameEl = document.getElementById("res-crop-name");
  if (cropNameEl) cropNameEl.textContent = data.crop_name || "Unknown Crop";

  const cropConfEl = document.getElementById("res-crop-conf");
  if (cropConfEl) {
    if (data.crop_confidence != null) {
      cropConfEl.textContent = `${data.crop_confidence}%`;
    } else if (data.farmer_selected_crop) {
      cropConfEl.textContent = "Manually selected";
    } else {
      cropConfEl.textContent = "Not independently assessed";
    }
  }
  
  const reasoningEl = document.getElementById("res-crop-reasoning");
  if (reasoningEl) {
    if (data.crop_probability_mass != null) {
      reasoningEl.textContent = `Crop probability mass: ${(data.crop_probability_mass * 100).toFixed(1)}%`;
    } else {
      reasoningEl.textContent = "";
    }
  }

  // 2. Candidate Crop Switch Chips (Safe DOM construction)
  const candidatesBox = document.getElementById("res-candidates-container");
  if (candidatesBox) {
    candidatesBox.innerHTML = "";
    const seenCrops = new Set();
    if (Array.isArray(data.top_candidates)) {
      data.top_candidates.forEach(cand => {
        if (cand && cand.crop && cand.crop !== data.crop_name && !seenCrops.has(cand.crop)) {
          seenCrops.add(cand.crop);
          const chip = document.createElement("button");
          chip.type = "button";
          chip.className = "btn btn-sm btn-outline-secondary py-0 px-2 me-1 mb-1";
          const scoreText = (cand.model_score != null) ? ` (score: ${(cand.model_score * 100).toFixed(0)}%)` : "";
          chip.textContent = `Switch to ${cand.crop}${scoreText}`;
          chip.onclick = () => {
            const modeSelect = document.getElementById("camera-crop-mode-select");
            if (modeSelect) modeSelect.value = cand.crop;
            if (latestScanResult && latestScanResult.raw_image) {
              processLeafImage(latestScanResult.raw_image, cand.crop);
            }
          };
          candidatesBox.appendChild(chip);
        }
      });
    }
    if (data.status === "crop_mismatch_warning") {
      const autoChip = document.createElement("button");
      autoChip.type = "button";
      autoChip.className = "btn btn-sm btn-outline-success py-0 px-2 me-1 mb-1";
      autoChip.textContent = "Switch to Auto-Detect";
      autoChip.onclick = () => {
        const modeSelect = document.getElementById("camera-crop-mode-select");
        if (modeSelect) modeSelect.value = "auto";
        if (latestScanResult && latestScanResult.raw_image) {
          processLeafImage(latestScanResult.raw_image, null);
        }
      };
      candidatesBox.appendChild(autoChip);
    }
  }

  // 3. Disease Identity & Model Score
  const diseaseEl = document.getElementById("res-disease-name");
  if (diseaseEl) {
    const displayDisease = (data.selected_crop_candidate && data.selected_crop_candidate.disease_name)
      ? data.selected_crop_candidate.disease_name
      : (data.disease_name || "Unspecified Diagnosis");
    diseaseEl.textContent = displayDisease;
  }
  
  const diseaseConfEl = document.getElementById("res-disease-conf");
  if (diseaseConfEl) {
    if (data.selected_crop_candidate && data.selected_crop_candidate.model_score != null) {
      diseaseConfEl.textContent = `${(data.selected_crop_candidate.model_score * 100).toFixed(1)}% (Model score)`;
    } else if (data.model_score != null) {
      diseaseConfEl.textContent = `${(data.model_score * 100).toFixed(1)}% (Model score)`;
    } else if (data.disease_confidence != null) {
      diseaseConfEl.textContent = `${Number(data.disease_confidence).toFixed(1)}% (Model score)`;
    } else {
      diseaseConfEl.textContent = "Score unavailable";
    }
  }

  const pathogenEl = document.getElementById("res-pathogen");
  if (pathogenEl) {
    pathogenEl.textContent = (data.selected_crop_candidate && data.selected_crop_candidate.pathogen)
      ? data.selected_crop_candidate.pathogen
      : (data.pathogen || "N/A");
  }

  const patternEl = document.getElementById("res-disease-pattern");
  if (patternEl) {
    if (data.selected_crop_candidate && data.selected_crop_candidate.raw_label != null) {
      const selCand = data.selected_crop_candidate;
      patternEl.textContent = `Pattern: MobileNetV2 PlantVillage class #${selCand.index}: ${selCand.raw_label}`;
    } else {
      patternEl.textContent = data.disease_pattern ? `Pattern: ${data.disease_pattern}` : "";
    }
  }

  // 4. Visual Damage Severity Badge
  const sevEl = document.getElementById("res-severity-badge");
  const visualLevel = data.visual_damage_level || data.severity_level || "Unknown";
  if (sevEl) {
    sevEl.textContent = `${visualLevel} Damage`;
    sevEl.className = "badge ";
    if (visualLevel === "Minimal") {
      sevEl.classList.add("bg-success-subtle", "text-success", "border", "border-success-subtle");
    } else if (visualLevel === "Low") {
      sevEl.classList.add("bg-info-subtle", "text-info-emphasis", "border", "border-info-subtle");
    } else if (visualLevel === "Moderate") {
      sevEl.classList.add("bg-warning-subtle", "text-warning-emphasis", "border", "border-warning-subtle");
    } else if (visualLevel === "Severe") {
      sevEl.classList.add("bg-danger-subtle", "text-danger", "border", "border-danger-subtle");
    } else {
      sevEl.classList.add("bg-secondary-subtle", "text-secondary");
    }
  }

  const affectedAreaEl = document.getElementById("res-affected-area");
  if (affectedAreaEl) {
    const areaVal = (data.affected_area_percent != null) ? data.affected_area_percent : data.estimated_affected_area_pct;
    affectedAreaEl.textContent = (areaVal != null) ? `${areaVal}%` : "N/A";
  }

  // 5. Previews: Isolated Bounding Box Leaf vs OpenCV Lesion Overlay
  const isolatedImg = document.getElementById("res-isolated-leaf-img");
  if (isolatedImg) {
    isolatedImg.src = data.isolated_leaf || (latestScanResult ? latestScanResult.raw_image : "") || "";
  }

  const maskImg = document.getElementById("res-segmentation-img");
  if (maskImg) {
    if (data.segmentation_mask) {
      maskImg.src = data.segmentation_mask;
      maskImg.classList.remove("d-none");
    } else {
      maskImg.src = "";
      maskImg.classList.add("d-none");
    }
  }

  // 6. Integrated Treatment Section (Clean reset and safe presentation)
  const treatmentBox = document.getElementById("treatment-details-box");
  const organicEl = document.getElementById("treat-organic");
  const chemicalEl = document.getElementById("treat-chemical");
  const preventiveEl = document.getElementById("treat-preventive");
  const safetyEl = document.getElementById("treat-safety");
  const stageTitleEl = document.getElementById("treat-stage-title");
  const expertBadge = document.getElementById("treat-expert-badge");
  const dosageEl = document.getElementById("treat-dosage");
  const appGuideEl = document.getElementById("treat-app-guide");
  const appGuideBox = document.getElementById("treat-app-guide-box");
  const expGuidanceBox = document.getElementById("treat-expert-guidance-box");
  const expGuidanceEl = document.getElementById("treat-expert-guidance");
  const refsBox = document.getElementById("treat-references-box");
  const refsList = document.getElementById("treat-references-list");

  // Reset all treatment fields first to ensure no stale data remains visible
  if (organicEl) organicEl.textContent = "";
  if (chemicalEl) chemicalEl.textContent = "";
  if (preventiveEl) preventiveEl.textContent = "";
  if (safetyEl) safetyEl.textContent = "";
  if (stageTitleEl) stageTitleEl.textContent = "";
  if (expertBadge) {
    expertBadge.textContent = "";
    expertBadge.classList.add("d-none");
  }
  if (dosageEl) {
    dosageEl.textContent = "";
    dosageEl.classList.add("d-none");
  }
  if (appGuideEl) appGuideEl.textContent = "";
  if (appGuideBox) appGuideBox.classList.add("d-none");
  if (expGuidanceEl) expGuidanceEl.textContent = "";
  if (expGuidanceBox) expGuidanceBox.classList.add("d-none");
  if (refsList) refsList.innerHTML = "";
  if (refsBox) refsBox.classList.add("d-none");

  if (treatmentBox) {
    if (data.treatment && typeof data.treatment === "object") {
      treatmentBox.classList.remove("d-none");

      if (stageTitleEl && data.treatment.stage_title) {
        stageTitleEl.textContent = `📋 ${data.treatment.stage_title}`;
      }

      if (organicEl) {
        organicEl.textContent = data.treatment.organic || "Consult certified agronomists for verified organic foliar practices.";
      }

      // Chemical intervention & withholding display
      const isChemicalWithheld = Boolean(data.chemical_withheld || data.treatment.chemical_withheld);
      if (chemicalEl) {
        if (isChemicalWithheld) {
          chemicalEl.textContent = data.treatment.chemical || "Chemical fungicide/bactericide recommendations are WITHHELD for crop safety.";
          if (dosageEl) {
            dosageEl.textContent = "• Dosage: Withheld for crop safety";
            dosageEl.classList.remove("d-none");
          }
        } else {
          chemicalEl.textContent = data.treatment.chemical || "No synthetic chemical indicated.";
          if (dosageEl && data.treatment.dosage && data.treatment.dosage !== "Withheld for crop safety") {
            dosageEl.textContent = `• Dosage: ${data.treatment.dosage}`;
            dosageEl.classList.remove("d-none");
          }
        }
      }

      // Application guide: only show backend-supplied instructions or authoritative label guidance
      if (appGuideBox && appGuideEl) {
        appGuideBox.classList.remove("d-none");
        if (data.treatment.application_instructions && data.treatment.application_instructions.trim()) {
          appGuideEl.textContent = data.treatment.application_instructions;
        } else {
          appGuideEl.textContent = "Follow the registered product label and consult a qualified agricultural expert.";
        }
      }

      if (preventiveEl) {
        preventiveEl.textContent = data.treatment.preventive || "Maintain field sanitation and inspect plants regularly.";
      }

      if (safetyEl) {
        const schedule = data.treatment.schedule || "";
        const safety = data.treatment.safety || "";
        const combinedSafety = `${schedule} ${safety}`.trim();
        safetyEl.textContent = combinedSafety || "Wear PPE and follow safety instructions.";
      }

      // Expert Guidance & Lab Consultation
      if (expGuidanceBox && expGuidanceEl) {
        const guidanceText = data.treatment.expert_consultation || data.treatment.expert_guidance;
        if (guidanceText && guidanceText.trim()) {
          expGuidanceBox.classList.remove("d-none");
          expGuidanceEl.textContent = guidanceText;
        } else {
          expGuidanceBox.classList.add("d-none");
        }
      }

      // Supporting Agricultural References
      if (refsBox && refsList) {
        refsList.innerHTML = "";
        const refItems = data.treatment.references || [];
        if (Array.isArray(refItems) && refItems.length > 0) {
          refsBox.classList.remove("d-none");
          refItems.forEach(r => {
            const li = document.createElement("li");
            li.className = "mb-1 text-muted";
            const inst = r.institution ? `<strong>${r.institution}</strong>: ` : "";
            const pub = r.publication || "";
            const safeRefUrl = (typeof window.sanitizeUrl === 'function') ? window.sanitizeUrl(r.url) : (r.url && !/^(javascript|data|vbscript|file|blob):/i.test(r.url.trim()) ? r.url.trim() : "#");
            const safeEscape = (typeof window.escapeHtml === 'function') ? window.escapeHtml : (s => s);
            const urlLink = (r.url && safeRefUrl !== "#") ? ` <a href="${safeEscape(safeRefUrl)}" target="_blank" rel="noopener noreferrer" class="text-success text-decoration-none"><i class="bi bi-box-arrow-up-right ms-1"></i></a>` : "";
            li.innerHTML = `• ${inst}${pub}${urlLink}`;
            refsList.appendChild(li);
          });
        } else {
          refsBox.classList.add("d-none");
        }
      }

      // Expert Corroboration Badge: Only render if valid corroboration info exists
      if (expertBadge) {
        const expertName = data.treatment.expert_name || data.treatment.corroborated_expert;
        if (expertName && expertName.trim() && expertName.toLowerCase() !== "none") {
          expertBadge.textContent = `✓ Extension Alignment: ${expertName}`;
          expertBadge.classList.remove("d-none");
        } else {
          expertBadge.classList.add("d-none");
        }
      }

    } else {
      // Hide treatment box entirely when no treatment object is returned
      treatmentBox.classList.add("d-none");
    }
  }

  panel.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

/**
 * Retrieves genuine authenticated or active farmer user ID.
 * Cross-references global `currentUserProfile` and `localStorage.getItem("trcef_user")`.
 */
function getActiveFarmerId() {
  if (typeof currentUserProfile !== "undefined" && currentUserProfile && currentUserProfile.id) {
    return currentUserProfile.id;
  }
  const saved = localStorage.getItem("trcef_user");
  if (saved) {
    try {
      const u = JSON.parse(saved);
      if (u && u.id) return u.id;
    } catch (_) {}
  }
  return null;
}

/**
 * Saves current valid scan to permanent farmer history.
 * Requires genuine farmer identity and valid diagnostic result.
 */
async function saveCurrentScanToHistory() {
  if (!latestScanResult || latestScanResult.status !== "success" || !latestScanResult.plant_detected) {
    alert("No valid diagnostic result available to record. Please perform a successful leaf scan first.");
    return;
  }

  const userId = getActiveFarmerId();
  if (!userId) {
    alert("Active farmer profile not identified. Please log in or set up your profile in the User Profile modal before saving scans.");
    return;
  }

  const payload = {
    user_id: userId,
    crop_name: latestScanResult.crop_name,
    crop_confidence: latestScanResult.crop_confidence, // null or float, not invented
    disease_name: latestScanResult.disease_name,
    disease_confidence: latestScanResult.disease_confidence != null 
      ? latestScanResult.disease_confidence 
      : (latestScanResult.model_score != null ? latestScanResult.model_score * 100 : null),
    severity_level: latestScanResult.visual_damage_level || latestScanResult.severity_level,
    affected_area_percent: latestScanResult.affected_area_percent != null 
      ? latestScanResult.affected_area_percent 
      : latestScanResult.estimated_affected_area_pct
  };

  const csrfToken = (typeof getCsrfToken === "function" ? getCsrfToken() : (window.csrfToken || ""));
  const reqHeaders = { "Content-Type": "application/json" };
  if (csrfToken) {
    reqHeaders["X-CSRFToken"] = csrfToken;
  }

  try {
    const resp = await fetch("/api/scan/save", {
      method: "POST",
      headers: reqHeaders,
      body: JSON.stringify(payload)
    });

    if (!resp.ok) {
      if (resp.status === 401) {
        alert("Authentication required. Please log in to record scans to your farming history archive.");
        return;
      }
      let errDetail = `Server error (HTTP ${resp.status})`;
      try {
        const errJson = await resp.json();
        if (errJson && errJson.error) errDetail = errJson.error;
      } catch (_) {}
      alert(`Failed to record scan in history: ${errDetail}`);
      return;
    }

    const res = await resp.json();
    if (res && res.success) {
      alert("Scan successfully recorded in farmer history archive!");
      if (typeof loadHistoryTab === "function") {
        loadHistoryTab();
      }
    } else {
      alert(`Save failed: ${(res && res.error) ? res.error : "Unknown server error"}`);
    }
  } catch (err) {
    console.error("Save scan error:", err);
    alert("Network error while recording scan to history archive.");
  }
}

/**
 * Bridges diagnostic report into the Agricultural Extension Specialist Consultation form.
 * Decouples visual surface damage from clinical pathogen stage.
 */
function openExpertConsultWithReport() {
  if (!latestScanResult || latestScanResult.status !== "success") {
    alert("Perform a successful leaf scan first to attach a verified diagnostic report.");
    return;
  }

  const expertTabBtn = document.getElementById("tab-expert-btn");
  if (expertTabBtn) expertTabBtn.click();

  // 1. Populate Crop Selection
  const cropSelect = document.getElementById("expert-crop-select");
  if (cropSelect && latestScanResult.crop_name) {
    for (const opt of cropSelect.options) {
      if (opt.value.toLowerCase() === latestScanResult.crop_name.toLowerCase()) {
        cropSelect.value = opt.value;
        break;
      }
    }
  }

  // 2. Severity Mapping:
  // Decouple visual surface damage (Minimal/Low/Moderate/Severe) from clinical infection stage (Early/Moderate/Severe/Healthy).
  // Only map stage when supported by backend clinical data; do not automatically map Minimal/Low to Early.
  const stageSelect = document.getElementById("expert-stage-select");
  const visualDamage = latestScanResult.visual_damage_level || latestScanResult.severity_level || "";
  let stageAssigned = false;

  if (stageSelect) {
    if (latestScanResult.is_healthy === true) {
      stageSelect.value = "Healthy";
      stageAssigned = true;
    } else if (visualDamage === "Moderate") {
      stageSelect.value = "Moderate";
      stageAssigned = true;
    } else if (visualDamage === "Severe") {
      stageSelect.value = "Severe";
      stageAssigned = true;
    } else {
      // For Minimal or Low visual damage, do NOT automatically force into "Early".
      // Leave stage for farmer/expert confirmation.
      stageAssigned = false;
    }
  }

  // 3. Populate Consultation Dossier
  const titleInput = document.getElementById("expert-issue-title");
  if (titleInput) {
    titleInput.value = `Consultation for ${latestScanResult.crop_name} - ${latestScanResult.disease_name}`;
  }

  const descInput = document.getElementById("expert-issue-desc");
  if (descInput) {
    const area = (latestScanResult.affected_area_percent != null) 
      ? `${latestScanResult.affected_area_percent}%` 
      : `${latestScanResult.estimated_affected_area_pct || 'N/A'}%`;
    const pathogen = latestScanResult.pathogen ? ` (Suspected: ${latestScanResult.pathogen})` : "";
    const stageNote = stageAssigned 
      ? `Visual damage: ${visualDamage}.` 
      : `Visual surface damage: ${visualDamage} (Stage pending specialist confirmation).`;

    descInput.value = `AI leaf scan diagnosed ${latestScanResult.crop_name} - ${latestScanResult.disease_name}${pathogen}. ${stageNote} Affected foliar area: ${area}. Requesting agronomic verification and verified spray schedule.`;
  }

  if (typeof onExpertCropChanged === "function") {
    setTimeout(onExpertCropChanged, 100);
  }
}

/**
 * Updates UI labels when multilingual language switch event fires.
 */
window.addEventListener("languageChanged", () => {
  if (latestScanResult && latestScanResult.status === "success") {
    renderScanResults(latestScanResult);
    const hud = document.getElementById("camera-status-hud");
    if (hud && (hud.textContent.includes("Scanned:") || hud.textContent.includes("ಸ್ಕ್ಯಾನ್") || hud.textContent.includes("स्कैन"))) {
      const lang = (typeof currentLanguage !== "undefined") ? currentLanguage : "en";
      const crop = (typeof translateText === "function" && lang !== "en") ? translateText(latestScanResult.crop_name, lang) : latestScanResult.crop_name;
      const disease = (typeof translateText === "function" && lang !== "en") ? translateText(latestScanResult.disease_name, lang) : latestScanResult.disease_name;
      const sev = latestScanResult.visual_damage_level || latestScanResult.severity_level || "Assessed";
      const prefix = lang === "kn" ? "🟢 ಸ್ಕ್ಯಾನ್ ಮಾಡಲಾಗಿದೆ:" : (lang === "hi" ? "🟢 स्कैन किया गया:" : "🟢 Scanned:");
      hud.textContent = `${prefix} ${crop} • ${disease} (${sev} Damage)`;
    }
  }
});
