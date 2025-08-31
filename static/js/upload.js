// Document Upload JavaScript functionality

document.addEventListener('DOMContentLoaded', function() {
    const dropZone = document.getElementById('dropZone');
    const fileInput = document.getElementById('file');
    const uploadForm = document.getElementById('uploadForm');
    const submitBtn = document.getElementById('submitBtn');
    const submitText = document.getElementById('submitText');
    const loadingText = document.getElementById('loadingText');
    const dropZoneContent = document.getElementById('dropZoneContent');
    const filePreview = document.getElementById('filePreview');
    const fileName = document.getElementById('fileName');
    const removeFileBtn = document.getElementById('removeFile');

    // Drag and drop functionality
    dropZone.addEventListener('dragover', function(e) {
        e.preventDefault();
        e.stopPropagation();
        dropZone.classList.add('dragover');
    });

    dropZone.addEventListener('dragleave', function(e) {
        e.preventDefault();
        e.stopPropagation();
        dropZone.classList.remove('dragover');
    });

    dropZone.addEventListener('drop', function(e) {
        e.preventDefault();
        e.stopPropagation();
        dropZone.classList.remove('dragover');
        
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            const file = files[0];
            if (validateFile(file)) {
                fileInput.files = files;
                showFilePreview(file);
            }
        }
    });

    // File input change handler
    fileInput.addEventListener('change', function(e) {
        const file = e.target.files[0];
        if (file) {
            if (validateFile(file)) {
                showFilePreview(file);
            } else {
                clearFilePreview();
            }
        } else {
            clearFilePreview();
        }
    });

    // Remove file handler
    removeFileBtn.addEventListener('click', function() {
        fileInput.value = '';
        clearFilePreview();
    });

    // Form submission handler
    uploadForm.addEventListener('submit', function(e) {
        const file = fileInput.files[0];
        
        if (!file) {
            e.preventDefault();
            showAlert('Please select a file to upload.', 'error');
            return;
        }

        if (!validateFile(file)) {
            e.preventDefault();
            return;
        }

        // Show loading state
        showLoadingState();
    });

    // File validation
    function validateFile(file) {
        const allowedTypes = ['application/pdf', 'image/png', 'image/jpeg', 'image/jpg', 'image/tiff', 'image/bmp'];
        const maxSize = 16 * 1024 * 1024; // 16MB

        if (!allowedTypes.includes(file.type)) {
            showAlert('Please upload a valid file type (PDF, PNG, JPG, JPEG, TIFF, BMP).', 'error');
            return false;
        }

        if (file.size > maxSize) {
            showAlert('File size must be less than 16MB.', 'error');
            return false;
        }

        return true;
    }

    // Show file preview
    function showFilePreview(file) {
        fileName.textContent = file.name;
        dropZoneContent.classList.add('d-none');
        filePreview.classList.remove('d-none');
        
        // Update drop zone styling
        dropZone.style.borderColor = 'var(--bs-success)';
        dropZone.style.backgroundColor = 'var(--bs-success-bg-subtle)';
    }

    // Clear file preview
    function clearFilePreview() {
        dropZoneContent.classList.remove('d-none');
        filePreview.classList.add('d-none');
        fileName.textContent = '';
        
        // Reset drop zone styling
        dropZone.style.borderColor = '';
        dropZone.style.backgroundColor = '';
    }

    // Show loading state
    function showLoadingState() {
        submitBtn.disabled = true;
        submitText.classList.add('d-none');
        loadingText.classList.remove('d-none');
        
        // Add progress indication
        let progress = 0;
        const progressInterval = setInterval(() => {
            progress += 1;
            if (progress >= 100) {
                clearInterval(progressInterval);
            }
        }, 100);
    }

    // Show alert messages
    function showAlert(message, type) {
        // Create alert element
        const alert = document.createElement('div');
        alert.className = `alert alert-${type === 'error' ? 'danger' : 'info'} alert-dismissible fade show`;
        
        // Create icon element safely
        const icon = document.createElement('i');
        icon.setAttribute('data-feather', type === 'error' ? 'alert-circle' : 'info');
        icon.className = 'me-2';
        
        // Create message text safely
        const messageText = document.createTextNode(message);
        
        // Create close button safely
        const closeBtn = document.createElement('button');
        closeBtn.type = 'button';
        closeBtn.className = 'btn-close';
        closeBtn.setAttribute('data-bs-dismiss', 'alert');
        closeBtn.setAttribute('aria-label', 'Close');
        
        // Append elements safely
        alert.appendChild(icon);
        alert.appendChild(messageText);
        alert.appendChild(closeBtn);

        // Insert alert before the upload form
        const container = document.querySelector('.container');
        const uploadCard = document.querySelector('.card');
        container.insertBefore(alert, uploadCard);

        // Initialize feather icons for the new alert
        feather.replace();

        // Auto-remove alert after 5 seconds
        setTimeout(() => {
            if (alert.parentNode) {
                alert.remove();
            }
        }, 5000);
    }

    // File size formatter
    function formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }

    // Add file size to preview
    function updateFilePreview(file) {
        const sizeText = formatFileSize(file.size);
        
        // Clear existing content safely
        fileName.textContent = '';
        
        // Create filename text safely
        const fileNameText = document.createTextNode(file.name);
        fileName.appendChild(fileNameText);
        
        // Create size element safely
        const sizeElement = document.createElement('small');
        sizeElement.className = 'text-muted';
        sizeElement.textContent = ` (${sizeText})`;
        fileName.appendChild(sizeElement);
    }

    // Enhanced file preview with size
    function showFilePreview(file) {
        updateFilePreview(file);
        dropZoneContent.classList.add('d-none');
        filePreview.classList.remove('d-none');
        
        // Update drop zone styling
        dropZone.style.borderColor = 'var(--bs-success)';
        dropZone.style.backgroundColor = 'var(--bs-success-bg-subtle)';
    }

    // Click handler for drop zone
    dropZone.addEventListener('click', function(e) {
        if (e.target === dropZone || e.target === dropZoneContent || dropZoneContent.contains(e.target)) {
            fileInput.click();
        }
    });

    // Prevent default drag behaviors on document
    document.addEventListener('dragover', function(e) {
        e.preventDefault();
    });

    document.addEventListener('drop', function(e) {
        e.preventDefault();
    });
});

// Additional utility functions

// Copy text to clipboard function
function copyToClipboard(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
        return navigator.clipboard.writeText(text);
    } else {
        // Fallback for older browsers
        const textArea = document.createElement('textarea');
        textArea.value = text;
        textArea.style.position = 'fixed';
        textArea.style.left = '-999999px';
        textArea.style.top = '-999999px';
        document.body.appendChild(textArea);
        textArea.focus();
        textArea.select();
        
        return new Promise((resolve, reject) => {
            if (document.execCommand('copy')) {
                resolve();
            } else {
                reject(new Error('Copy command failed'));
            }
            document.body.removeChild(textArea);
        });
    }
}

// Show toast notification
function showToast(message, type = 'success') {
    const toastContainer = document.querySelector('.toast-container') || createToastContainer();
    
    const toast = document.createElement('div');
    toast.className = 'toast';
    toast.setAttribute('role', 'alert');
    toast.setAttribute('aria-live', 'assertive');
    toast.setAttribute('aria-atomic', 'true');
    
    // Create toast body safely
    const toastBody = document.createElement('div');
    toastBody.className = 'toast-body';
    
    // Create icon element safely  
    const icon = document.createElement('i');
    icon.setAttribute('data-feather', type === 'success' ? 'check' : 'alert-circle');
    icon.className = `me-2 text-${type}`;
    
    // Create message text safely
    const messageText = document.createTextNode(message);
    
    // Append elements safely
    toastBody.appendChild(icon);
    toastBody.appendChild(messageText);
    toast.appendChild(toastBody);
    
    toastContainer.appendChild(toast);
    
    // Initialize feather icons
    feather.replace();
    
    const bsToast = new bootstrap.Toast(toast);
    bsToast.show();
    
    // Remove toast element after it's hidden
    toast.addEventListener('hidden.bs.toast', () => {
        toast.remove();
    });
}

// Create toast container if it doesn't exist
function createToastContainer() {
    const container = document.createElement('div');
    container.className = 'toast-container position-fixed bottom-0 end-0 p-3';
    document.body.appendChild(container);
    return container;
}
