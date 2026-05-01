document.addEventListener('DOMContentLoaded', function() {
    initFileUpload();
    initImagePreview();
});

function initFileUpload() {
    const uploadArea = document.getElementById('upload-area');
    const fileInput = document.getElementById('image-input');
    
    if (!uploadArea || !fileInput) return;
    
    uploadArea.addEventListener('click', function() {
        fileInput.click();
    });
    
    uploadArea.addEventListener('dragover', function(e) {
        e.preventDefault();
        uploadArea.classList.add('dragover');
    });
    
    uploadArea.addEventListener('dragleave', function() {
        uploadArea.classList.remove('dragover');
    });
    
    uploadArea.addEventListener('drop', function(e) {
        e.preventDefault();
        uploadArea.classList.remove('dragover');
        
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            fileInput.files = files;
            handleFileSelect(files[0]);
        }
    });
    
    fileInput.addEventListener('change', function() {
        if (this.files.length > 0) {
            handleFileSelect(this.files[0]);
        }
    });
}

function handleFileSelect(file) {
    const previewContainer = document.getElementById('preview-container');
    const previewImage = document.getElementById('preview-image');
    const uploadArea = document.getElementById('upload-area');
    const recognitionResult = document.getElementById('recognition-result');
    
    if (!previewContainer || !previewImage) return;
    
    if (!file.type.startsWith('image/')) {
        alert('请选择图片文件');
        return;
    }
    
    const reader = new FileReader();
    reader.onload = function(e) {
        previewImage.src = e.target.result;
        previewContainer.style.display = 'block';
        if (uploadArea) {
            uploadArea.style.display = 'none';
        }
        
        if (recognitionResult) {
            autoRecognize(file);
        }
    };
    reader.readAsDataURL(file);
}

function autoRecognize(file) {
    const formData = new FormData();
    formData.append('image', file);
    
    const resultContainer = document.getElementById('recognition-result');
    if (!resultContainer) return;
    
    resultContainer.innerHTML = `
        <div class="text-center py-3">
            <div class="loading-spinner mx-auto mb-2"></div>
            <p class="text-muted small mb-0">正在识别衣物...</p>
        </div>
    `;
    
    fetch('/clothes/api/recognize', {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        if (data.error) {
            resultContainer.innerHTML = `
                <div class="alert alert-warning">
                    <i class="bi bi-exclamation-triangle me-2"></i>
                    识别失败: ${data.error}
                </div>
            `;
        } else {
            resultContainer.innerHTML = `
                <div class="card bg-light">
                    <div class="card-body">
                        <h6 class="card-title mb-3">
                            <i class="bi bi-check-circle text-success me-2"></i>
                            识别结果
                        </h6>
                        <div class="row">
                            <div class="col-md-6 mb-2">
                                <small class="text-muted">衣物类型</small>
                                <p class="mb-0 fw-bold">${data.type}</p>
                            </div>
                            <div class="col-md-6 mb-2">
                                <small class="text-muted">主颜色</small>
                                <p class="mb-0 fw-bold">${data.color}</p>
                            </div>
                            <div class="col-md-6 mb-2">
                                <small class="text-muted">风格</small>
                                <p class="mb-0 fw-bold">${data.style}</p>
                            </div>
                            <div class="col-md-6 mb-2">
                                <small class="text-muted">适合季节</small>
                                <p class="mb-0 fw-bold">${data.season}</p>
                            </div>
                        </div>
                        <hr class="my-2">
                        <p class="small text-muted mb-0">
                            <i class="bi bi-info-circle me-1"></i>
                            您可以在下方修改识别结果
                        </p>
                    </div>
                </div>
            `;
            
            fillFormFields(data);
        }
    })
    .catch(error => {
        resultContainer.innerHTML = `
            <div class="alert alert-danger">
                <i class="bi bi-x-circle me-2"></i>
                识别过程出错，请手动填写信息
            </div>
        `;
    });
}

function fillFormFields(data) {
    const typeSelect = document.querySelector('select[name="type"]');
    const colorSelect = document.querySelector('select[name="color"]');
    const styleSelect = document.querySelector('select[name="style"]');
    const seasonSelect = document.querySelector('select[name="season"]');
    const nameInput = document.querySelector('input[name="name"]');
    
    if (typeSelect && data.type) {
        for (let option of typeSelect.options) {
            if (option.value === data.type) {
                option.selected = true;
                break;
            }
        }
    }
    
    if (colorSelect && data.color) {
        for (let option of colorSelect.options) {
            if (option.value === data.color) {
                option.selected = true;
                break;
            }
        }
    }
    
    if (styleSelect && data.style) {
        for (let option of styleSelect.options) {
            if (option.value === data.style) {
                option.selected = true;
                break;
            }
        }
    }
    
    if (seasonSelect && data.season) {
        for (let option of seasonSelect.options) {
            if (option.value === data.season) {
                option.selected = true;
                break;
            }
        }
    }
    
    if (nameInput && data.type && !nameInput.value) {
        nameInput.value = data.type;
    }
}

function initImagePreview() {
    const removeBtn = document.getElementById('remove-preview');
    const previewContainer = document.getElementById('preview-container');
    const uploadArea = document.getElementById('upload-area');
    const fileInput = document.getElementById('image-input');
    const recognitionResult = document.getElementById('recognition-result');
    
    if (!removeBtn) return;
    
    removeBtn.addEventListener('click', function() {
        if (previewContainer) {
            previewContainer.style.display = 'none';
        }
        if (uploadArea) {
            uploadArea.style.display = 'block';
        }
        if (fileInput) {
            fileInput.value = '';
        }
        if (recognitionResult) {
            recognitionResult.innerHTML = '';
        }
    });
}

function toggleFavorite(clothingId) {
    const icon = document.getElementById(`favorite-${clothingId}`);
    if (!icon) return;
    
    const isFavorite = icon.classList.contains('bi-heart-fill');
    
    fetch(`/clothes/${clothingId}/toggle-favorite`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            if (data.is_favorite) {
                icon.classList.remove('bi-heart');
                icon.classList.add('bi-heart-fill');
                icon.classList.add('text-danger');
            } else {
                icon.classList.remove('bi-heart-fill');
                icon.classList.remove('text-danger');
                icon.classList.add('bi-heart');
            }
        }
    })
    .catch(error => {
        console.error('Error:', error);
    });
}

function confirmDelete(message) {
    return confirm(message || '确定要删除吗？此操作不可撤销。');
}

function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(function() {
        showToast('已复制到剪贴板');
    });
}

function showToast(message, type = 'info') {
    const toastContainer = document.createElement('div');
    toastContainer.className = 'fixed-top p-3';
    toastContainer.style.zIndex = '9999';
    
    const bgClass = type === 'success' ? 'bg-success' : 
                     type === 'error' ? 'bg-danger' : 
                     type === 'warning' ? 'bg-warning' : 'bg-info';
    
    toastContainer.innerHTML = `
        <div class="toast show ${bgClass} text-white" role="alert">
            <div class="toast-body">
                <i class="bi bi-${type === 'success' ? 'check-circle' : type === 'error' ? 'x-circle' : 'info-circle'} me-2"></i>
                ${message}
            </div>
        </div>
    `;
    
    document.body.appendChild(toastContainer);
    
    setTimeout(() => {
        toastContainer.remove();
    }, 3000);
}

function formatDate(date) {
    const year = date.getFullYear();
    const month = String(date.getMonth() + 1).padStart(2, '0');
    const day = String(date.getDate()).padStart(2, '0');
    return `${year}-${month}-${day}`;
}

function getToday() {
    return formatDate(new Date());
}

function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

if (typeof jQuery !== 'undefined') {
    $(function () {
        $('[data-toggle="tooltip"]').tooltip();
        $('[data-toggle="popover"]').popover();
    });
}
