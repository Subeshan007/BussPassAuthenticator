// QR Code Scanner for Admin Interface

let html5QrCode = null;
let isScanning = false;

document.addEventListener('DOMContentLoaded', function() {
    initializeScanner();
    
    // Manual QR input
    const manualInput = document.getElementById('manualQrInput');
    const verifyButton = document.getElementById('verifyManualButton');
    
    if (manualInput && verifyButton) {
        verifyButton.addEventListener('click', function() {
            const qrData = manualInput.value.trim();
            if (qrData) {
                verifyQRCode(qrData);
            } else {
                showScannerResult('Please enter QR code data', false);
            }
        });
        
        manualInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                verifyButton.click();
            }
        });
    }
});

function initializeScanner() {
    // Check if we have the html5-qrcode library loaded
    if (typeof Html5Qrcode === 'undefined') {
        console.error('Html5Qrcode library not loaded');
        document.getElementById('scanner-error').style.display = 'block';
        return;
    }

    html5QrCode = new Html5Qrcode("reader");
    
    const startButton = document.getElementById('start-scanner');
    const stopButton = document.getElementById('stop-scanner');
    
    if (startButton) {
        startButton.addEventListener('click', startScanning);
    }
    
    if (stopButton) {
        stopButton.addEventListener('click', stopScanning);
    }
}

function startScanning() {
    if (isScanning) {
        console.log('Scanner already running');
        return;
    }

    const config = {
        fps: 10,
        qrbox: { width: 250, height: 250 },
        aspectRatio: 1.0
    };

    // Clear any previous results
    document.getElementById('scanner-result').innerHTML = '';
    
    Html5Qrcode.getCameras().then(devices => {
        if (devices && devices.length) {
            // Use the back camera if available, otherwise use the first camera
            const cameraId = devices.find(device => 
                device.label.toLowerCase().includes('back') || 
                device.label.toLowerCase().includes('rear')
            )?.id || devices[0].id;
            
            html5QrCode.start(
                cameraId,
                config,
                onScanSuccess,
                onScanFailure
            ).then(() => {
                isScanning = true;
                document.getElementById('start-scanner').style.display = 'none';
                document.getElementById('stop-scanner').style.display = 'inline-block';
                document.getElementById('scanner-status').textContent = 'Scanner active - Point camera at QR code';
                document.getElementById('scanner-status').className = 'alert alert-info';
            }).catch(err => {
                console.error('Error starting scanner:', err);
                showScannerError('Failed to start camera: ' + err);
            });
        } else {
            showScannerError('No cameras found on this device');
        }
    }).catch(err => {
        console.error('Error getting cameras:', err);
        showScannerError('Failed to access cameras: ' + err);
    });
}

function stopScanning() {
    if (!isScanning) {
        return;
    }

    html5QrCode.stop().then(() => {
        isScanning = false;
        document.getElementById('start-scanner').style.display = 'inline-block';
        document.getElementById('stop-scanner').style.display = 'none';
        document.getElementById('scanner-status').textContent = 'Scanner stopped';
        document.getElementById('scanner-status').className = 'alert alert-secondary';
    }).catch(err => {
        console.error('Error stopping scanner:', err);
    });
}

function onScanSuccess(decodedText, decodedResult) {
    console.log('QR Code scanned:', decodedText);
    
    // Stop scanning after successful scan
    stopScanning();
    
    // Verify the QR code
    verifyQRCode(decodedText);
}

function onScanFailure(error) {
    // This callback is called when scanning fails
    // We don't need to log every scan failure as it's normal
}

function verifyQRCode(qrData) {
    // Show loading state
    const resultDiv = document.getElementById('scanner-result');
    resultDiv.innerHTML = `
        <div class="text-center">
            <div class="loading-spinner"></div>
            <p class="mt-2">Verifying QR code...</p>
        </div>
    `;
    
    // Send verification request to server
    const formData = new FormData();
    formData.append('qr_data', qrData);
    
    fetch('/admin/verify_qr', {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        if (data.valid) {
            showScannerResult(`
                <div class="text-center">
                    <i class="fas fa-check-circle fa-3x text-success mb-3"></i>
                    <h4 class="text-success">Valid Bus Pass</h4>
                    <div class="mt-3">
                        <p><strong>Student:</strong> ${data.student_name}</p>
                        <p><strong>Roll Number:</strong> ${data.roll_number}</p>
                        <p><strong>Approved Date:</strong> ${data.approved_date}</p>
                    </div>
                </div>
            `, true);
        } else {
            showScannerResult(`
                <div class="text-center">
                    <i class="fas fa-times-circle fa-3x text-danger mb-3"></i>
                    <h4 class="text-danger">Invalid Bus Pass</h4>
                    <p class="mt-3">${data.message}</p>
                </div>
            `, false);
        }
    })
    .catch(error => {
        console.error('Error verifying QR code:', error);
        showScannerResult('Error verifying QR code. Please try again.', false);
    });
}

function showScannerResult(content, isValid) {
    const resultDiv = document.getElementById('scanner-result');
    resultDiv.innerHTML = content;
    resultDiv.className = `scanner-result ${isValid ? 'valid' : 'invalid'}`;
    resultDiv.style.display = 'block';
    
    // Auto-hide result after 10 seconds for successful scans
    if (isValid) {
        setTimeout(() => {
            resultDiv.style.display = 'none';
        }, 10000);
    }
}

function showScannerError(message) {
    const statusDiv = document.getElementById('scanner-status');
    statusDiv.textContent = message;
    statusDiv.className = 'alert alert-danger';
}

// Clean up on page unload
window.addEventListener('beforeunload', function() {
    if (isScanning && html5QrCode) {
        html5QrCode.stop();
    }
});
