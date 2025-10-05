console.log('--- THIS IS THE FINAL VERSION ---');

// Simple QR Code Scanner with Debug - Final Simplified Version

let html5QrCode = null;
let isScanning = false;

// Add some debugging info immediately
console.log('Scanner script loaded');
console.log('Current URL:', window.location.href);
console.log('Protocol:', window.location.protocol);

// Wait for DOM and libraries
document.addEventListener('DOMContentLoaded', function() {
    console.log('=== DOM LOADED ===');
    console.log('Html5Qrcode available:', typeof Html5Qrcode !== 'undefined');
    initializeScanner();
});

function initializeScanner() {
    console.log('=== INITIALIZING SCANNER ===');
    
    if (typeof Html5Qrcode === 'undefined') {
        console.error('Html5Qrcode library not loaded!');
        showError('QR Scanner library not loaded. Please refresh the page.');
        return;
    }
    
    try {
        html5QrCode = new Html5Qrcode("reader");
        console.log('✅ Html5Qrcode instance created successfully');
    } catch (error) {
        console.error('❌ Error creating Html5Qrcode:', error);
        showError('Failed to initialize scanner: ' + error.message);
        return;
    }
    
    setupButtons();
    setupManualInput();
    console.log('✅ Scanner initialized successfully');
}

function setupButtons() {
    const startBtn = document.getElementById('start-scanner');
    const stopBtn = document.getElementById('stop-scanner');
    
    if (!startBtn || !stopBtn) {
        console.error('❌ Start or Stop button not found');
        return;
    }

    startBtn.addEventListener('click', handleStartClick);
    stopBtn.addEventListener('click', handleStopClick);
    console.log('✅ Button listeners added');
}

function setupManualInput() {
    const manualInput = document.getElementById('manualQrInput');
    const verifyBtn = document.getElementById('verifyManualButton');
    
    if (manualInput && verifyBtn) {
        verifyBtn.addEventListener('click', function() {
            const qrData = manualInput.value.trim();
            if (qrData) {
                verifyQRCode(qrData);
            } else {
                showResult('Please enter QR code data', false);
            }
        });
        
        manualInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                verifyBtn.click();
            }
        });
        console.log('✅ Manual input setup complete');
    }
}

function handleStartClick(e) {
    if (e) e.preventDefault();
    if (isScanning) return;
    startScanning();
}

function handleStopClick(e) {
    if (e) e.preventDefault();
    stopScanning();
}

async function startScanning() {
    console.log('=== STARTING SCANNER ===');
    
    const isSecure = location.protocol === 'https:' || location.hostname === 'localhost' || location.hostname === '127.0.0.1';
    if (!isSecure) {
        showError('Camera requires HTTPS or localhost');
        return;
    }
    
    updateStatus('Requesting camera access...', 'info');
    
    try {
        const cameras = await Html5Qrcode.getCameras();
        if (!cameras || cameras.length === 0) {
            throw new Error('No cameras found');
        }
        
        // --- FINAL FIX: SELECTING CAMERA AT INDEX 1 ---
        console.log("Using the camera at index 1 ('GC21 Video').");
        const cameraId = cameras[1].id;
        
        const config = { fps: 10, qrbox: { width: 250, height: 250 } };
        
        await html5QrCode.start(cameraId, config, onScanSuccess, onScanFailure);
        
        console.log('✅ Scanner started successfully');
        isScanning = true;
        updateButtons(true);
        updateStatus('Scanner active - Point camera at QR code', 'success');
        
    } catch (error) {
        console.error('❌ Failed to start scanner:', error);
        isScanning = false;
        updateButtons(false);
        
        let message = 'Failed to start camera: ' + error.message;
        if (error.message.includes('Permission denied') || error.message.includes('NotAllowedError')) {
            message = 'Camera permission denied. Please allow camera access.';
        } else if (error.message.includes('NotFoundError')) {
            message = 'No camera found on device.';
        } else if (error.message.includes('NotReadableError')) {
            message = 'Camera already in use by another application.';
        }
        showError(message);
    }
}

async function stopScanning() {
    if (!isScanning) return;
    
    try {
        await html5QrCode.stop();
        isScanning = false;
        updateButtons(false);
        updateStatus('Scanner stopped', 'secondary');
    } catch (error) {
        console.error('❌ Error stopping scanner:', error);
        isScanning = false;
        updateButtons(false);
        showError('Error stopping scanner');
    }
}

function onScanSuccess(decodedText, decodedResult) {
    stopScanning();
    verifyQRCode(decodedText);
}

function onScanFailure(error) {
    // This is normal, so we don't log it to avoid spamming the console.
}

function updateButtons(scanning) {
    const startBtn = document.getElementById('start-scanner');
    const stopBtn = document.getElementById('stop-scanner');
    if (startBtn) startBtn.style.display = scanning ? 'none' : 'inline-block';
    if (stopBtn) stopBtn.style.display = scanning ? 'inline-block' : 'none';
}

function updateStatus(message, type) {
    const statusEl = document.getElementById('scanner-status');
    if (statusEl) {
        statusEl.innerHTML = `<i class="fas fa-info-circle me-2"></i>${message}`;
        statusEl.className = `alert alert-${type}`;
    }
}

function showError(message) {
    console.error('Error:', message);
    updateStatus(message, 'danger');
}

function showResult(content, isValid) {
    const resultDiv = document.getElementById('scanner-result');
    if (resultDiv) {
        resultDiv.innerHTML = content;
        resultDiv.className = `scanner-result ${isValid ? 'valid' : 'invalid'}`;
        resultDiv.style.display = 'block';
        if (isValid) {
            setTimeout(() => { resultDiv.style.display = 'none'; }, 10000);
        }
    }
}

function verifyQRCode(qrData) {
    showResult(`<div class="text-center"><div class="spinner-border text-primary" role="status"></div><p class="mt-2">Verifying QR code...</p></div>`, false);
    
    const csrfMeta = document.querySelector('meta[name="csrf-token"]');
    if (!csrfMeta) {
        showResult('Security token missing. Please refresh page.', false);
        return;
    }
    
    const formData = new FormData();
    formData.append('qr_data', qrData);
    
    fetch('/admin/verify_qr', {
        method: 'POST',
        headers: { 'X-CSRFToken': csrfMeta.getAttribute('content') },
        body: formData
    })
    .then(response => {
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        return response.json();
    })
    .then(data => {
        if (data.valid) {
            showResult(`<div class="text-center"><i class="fas fa-check-circle fa-3x text-success mb-3"></i><h4 class="text-success">Valid Bus Pass</h4><div class="mt-3"><p><strong>Student:</strong> ${data.student_name || 'N/A'}</p><p><strong>Roll Number:</strong> ${data.roll_number || 'N/A'}</p><p><strong>Approved Date:</strong> ${data.approved_date || 'N/A'}</p></div></div>`, true);
        } else {
            showResult(`<div class="text-center"><i class="fas fa-times-circle fa-3x text-danger mb-3"></i><h4 class="text-danger">Invalid Bus Pass</h4><p class="mt-3">${data.message || 'QR code is not valid'}</p></div>`, false);
        }
    })
    .catch(error => {
        console.error('Verification error:', error);
        showResult('Error verifying QR code. Please try again.', false);
    });
}