// Main JavaScript for SMVEC Bus Pass System

document.addEventListener('DOMContentLoaded', function() {
    // Auto-dismiss alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.opacity = '0';
            setTimeout(() => {
                alert.remove();
            }, 300);
        }, 5000);
    });

    // File upload drag and drop functionality
    const fileUploadArea = document.querySelector('.file-upload-area');
    const fileInput = document.querySelector('#receipt');

    if (fileUploadArea && fileInput) {
        fileUploadArea.addEventListener('click', () => {
            fileInput.click();
        });

        fileUploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            fileUploadArea.classList.add('dragover');
        });

        fileUploadArea.addEventListener('dragleave', (e) => {
            e.preventDefault();
            fileUploadArea.classList.remove('dragover');
        });

        fileUploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            fileUploadArea.classList.remove('dragover');
            
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                fileInput.files = files;
                updateFileUploadDisplay(files[0].name);
            }
        });

        fileInput.addEventListener('change', (e) => {
            if (e.target.files.length > 0) {
                updateFileUploadDisplay(e.target.files[0].name);
            }
        });
    }

    // Form validation
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            const requiredFields = form.querySelectorAll('[required]');
            let isValid = true;

            requiredFields.forEach(field => {
                if (!field.value.trim()) {
                    isValid = false;
                    field.classList.add('is-invalid');
                } else {
                    field.classList.remove('is-invalid');
                }
            });

            if (!isValid) {
                e.preventDefault();
                showAlert('Please fill in all required fields', 'danger');
            }
        });
    });

    // Password strength indicator
    const passwordInputs = document.querySelectorAll('input[type="password"]');
    passwordInputs.forEach(input => {
        if (input.name === 'password' && input.closest('form').querySelector('#register-form')) {
            const strengthIndicator = document.createElement('div');
            strengthIndicator.className = 'password-strength mt-2';
            input.parentNode.appendChild(strengthIndicator);

            input.addEventListener('input', function() {
                const strength = calculatePasswordStrength(this.value);
                updatePasswordStrength(strengthIndicator, strength);
            });
        }
    });

    // Modal handling for reject reason
    const rejectModal = document.querySelector('#rejectModal');
    if (rejectModal) {
        const rejectButtons = document.querySelectorAll('[data-bs-target="#rejectModal"]');
        const rejectForm = rejectModal.querySelector('form');
        
        rejectButtons.forEach(button => {
            button.addEventListener('click', function() {
                const appId = this.getAttribute('data-app-id');
                rejectForm.action = `/admin/reject/${appId}`;
            });
        });
    }

    // Auto-refresh status for pending applications
    const statusCards = document.querySelectorAll('.status-pending');
    if (statusCards.length > 0) {
        setInterval(() => {
            // Only refresh if user is on dashboard and has pending applications
            if (window.location.pathname.includes('dashboard')) {
                location.reload();
            }
        }, 30000); // Refresh every 30 seconds
    }
});

function updateFileUploadDisplay(filename) {
    const uploadArea = document.querySelector('.file-upload-area');
    if (uploadArea) {
        uploadArea.innerHTML = `
            <div class="text-success">
                <i class="fas fa-check-circle fa-2x mb-2"></i>
                <h5>File Selected</h5>
                <p class="mb-0">${filename}</p>
                <small class="text-muted">Click to change file</small>
            </div>
        `;
    }
}

function calculatePasswordStrength(password) {
    let score = 0;
    
    // Length check
    if (password.length >= 8) score += 25;
    if (password.length >= 12) score += 25;
    
    // Character variety checks
    if (/[a-z]/.test(password)) score += 10;
    if (/[A-Z]/.test(password)) score += 10;
    if (/[0-9]/.test(password)) score += 15;
    if (/[^A-Za-z0-9]/.test(password)) score += 15;
    
    return Math.min(score, 100);
}

function updatePasswordStrength(indicator, strength) {
    let strengthText = '';
    let strengthClass = '';
    
    if (strength < 30) {
        strengthText = 'Weak';
        strengthClass = 'text-danger';
    } else if (strength < 60) {
        strengthText = 'Fair';
        strengthClass = 'text-warning';
    } else if (strength < 80) {
        strengthText = 'Good';
        strengthClass = 'text-info';
    } else {
        strengthText = 'Strong';
        strengthClass = 'text-success';
    }
    
    indicator.innerHTML = `
        <div class="progress" style="height: 5px;">
            <div class="progress-bar ${strengthClass.replace('text-', 'bg-')}" 
                 style="width: ${strength}%"></div>
        </div>
        <small class="${strengthClass}">Password strength: ${strengthText}</small>
    `;
}

function showAlert(message, type = 'info') {
    const alertContainer = document.querySelector('.container');
    if (alertContainer) {
        const alert = document.createElement('div');
        alert.className = `alert alert-${type} alert-dismissible fade show`;
        alert.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;
        
        alertContainer.insertBefore(alert, alertContainer.firstChild);
        
        // Auto-dismiss after 5 seconds
        setTimeout(() => {
            alert.remove();
        }, 5000);
    }
}

// Utility function to format dates
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-IN', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

// Copy QR code data to clipboard
function copyQRData(data) {
    navigator.clipboard.writeText(data).then(() => {
        showAlert('QR code data copied to clipboard!', 'success');
    }).catch(() => {
        showAlert('Failed to copy QR code data', 'danger');
    });
}

// Print bus pass
function printBusPass() {
    const printWindow = window.open('', '', 'height=600,width=800');
    const busPassContent = document.querySelector('.bus-pass').outerHTML;
    
    printWindow.document.write(`
        <html>
            <head>
                <title>SMVEC Digital Bus Pass</title>
                <style>
                    body { font-family: Arial, sans-serif; margin: 20px; }
                    .bus-pass { 
                        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                        color: white;
                        border-radius: 20px;
                        padding: 2rem;
                        margin: 2rem 0;
                    }
                    .bus-pass-header { text-align: center; margin-bottom: 1.5rem; }
                    .bus-pass-body { display: flex; justify-content: space-between; align-items: center; }
                    .student-info h5 { margin-bottom: 0.5rem; }
                    .student-info p { margin-bottom: 0.5rem; }
                </style>
            </head>
            <body>
                ${busPassContent}
            </body>
        </html>
    `);
    
    printWindow.document.close();
    printWindow.print();
}
