/**
 * FaceLock - JavaScript Module
 * Handles webcam access, image capture, and API communication
 */

// Global variables
let videoStream = null;
let capturedImages = [];
const MAX_IMAGES = 5;
const API_BASE_URL = window.location.origin;

/**
 * ENROLLMENT FUNCTIONS
 */

function startEnrollment() {
    const userId = document.getElementById('userId').value.trim();
    const userName = document.getElementById('userName').value.trim();
    
    if (!userId || !userName) {
        showAlert('Please enter both User ID and Name', 'error');
        return;
    }
    
    // Hide user info, show camera
    document.getElementById('userInfoSection').classList.add('hidden');
    document.getElementById('cameraSection').classList.remove('hidden');
    
    // Start webcam
    startWebcam('video');
}

function startWebcam(videoElementId) {
    const video = document.getElementById(videoElementId);
    
    // Check if browser supports getUserMedia
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        showAlert('❌ Your browser does not support camera access. Please use Chrome, Firefox, or Edge.', 'error');
        return;
    }
    
    // Request webcam access
    navigator.mediaDevices.getUserMedia({ 
        video: { 
            width: { ideal: 1280 },
            height: { ideal: 720 },
            facingMode: 'user'
        } 
    })
    .then(stream => {
        videoStream = stream;
        video.srcObject = stream;
        console.log('✅ Webcam started successfully');
        showAlert('✅ Camera connected successfully!', 'success');
    })
    .catch(err => {
        console.error('❌ Error accessing webcam:', err);
        
        let errorMessage = '';
        let helpText = '';
        
        // Provide specific error messages based on error type
        switch(err.name) {
            case 'NotAllowedError':
            case 'PermissionDeniedError':
                errorMessage = '❌ Camera permission denied!';
                helpText = '\n\n🔧 Fix: Click the camera icon (🎥) in the address bar → Select "Allow" → Refresh page';
                break;
                
            case 'NotFoundError':
            case 'DevicesNotFoundError':
                errorMessage = '❌ No camera found!';
                helpText = '\n\n🔧 Fix: Check if your camera is connected and enabled in Device Manager';
                break;
                
            case 'NotReadableError':
            case 'TrackStartError':
                errorMessage = '❌ Camera is already in use!';
                helpText = '\n\n🔧 Fix: Close other apps using the camera (Zoom, Teams, etc.) and try again';
                break;
                
            case 'OverconstrainedError':
                errorMessage = '❌ Camera resolution not supported!';
                helpText = '\n\n🔧 Trying with lower resolution...';
                // Try again with lower constraints
                fallbackWebcam(videoElementId);
                return;
                
            default:
                errorMessage = '❌ Could not access webcam!';
                helpText = '\n\n🔧 Fix: Make sure you\'re using http://localhost:5000 (not an IP address)';
        }
        
        showAlert(errorMessage + helpText, 'error');
        
        // Show detailed instructions
        console.log('📝 To fix camera permissions:');
        console.log('1. Click the lock icon (🔒) or info icon (ⓘ) in the address bar');
        console.log('2. Click "Site settings" or "Permissions"');
        console.log('3. Set Camera to "Allow"');
        console.log('4. Refresh the page (F5)');
        console.log('5. Try again');
    });
}

// Fallback function with lower camera constraints
function fallbackWebcam(videoElementId) {
    const video = document.getElementById(videoElementId);
    
    navigator.mediaDevices.getUserMedia({ 
        video: true  // No constraints - use default
    })
    .then(stream => {
        videoStream = stream;
        video.srcObject = stream;
        console.log('✅ Webcam started with default settings');
        showAlert('✅ Camera connected (using default resolution)', 'success');
    })
    .catch(err => {
        console.error('❌ Fallback also failed:', err);
        showAlert('❌ Camera access failed. Please check browser permissions and try again.', 'error');
    });
}

function captureImage() {
    const video = document.getElementById('video');
    const canvas = document.getElementById('canvas');
    const context = canvas.getContext('2d');
    
    // Set canvas size to video size
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    
    // Draw current video frame to canvas
    context.drawImage(video, 0, 0, canvas.width, canvas.height);
    
    // Get image as base64
    const imageData = canvas.toDataURL('image/jpeg', 0.9);
    
    // Add to captured images
    capturedImages.push(imageData);
    
    // Update UI
    updateCaptureProgress();
    
    // Show preview and stop camera if enough images captured
    if (capturedImages.length >= MAX_IMAGES) {
        stopWebcam();
        showPreview();
    }
}

function updateCaptureProgress() {
    const count = capturedImages.length;
    document.getElementById('captureCount').textContent = count;
    
    const progressFill = document.getElementById('progressFill');
    const percentage = (count / MAX_IMAGES) * 100;
    progressFill.style.width = percentage + '%';
    
    // Update instructions
    const remaining = MAX_IMAGES - count;
    if (remaining > 0) {
        document.getElementById('instructionText').textContent = 
            `Great! ${remaining} more photo${remaining > 1 ? 's' : ''} to go. Try different angles.`;
    } else {
        document.getElementById('instructionText').textContent = 
            'Perfect! All photos captured. Review and submit.';
    }
}

function showPreview() {
    document.getElementById('cameraSection').classList.add('hidden');
    document.getElementById('previewSection').classList.remove('hidden');
    
    const previewGrid = document.getElementById('previewGrid');
    previewGrid.innerHTML = '';
    
    capturedImages.forEach((imageData, index) => {
        const imgContainer = document.createElement('div');
        imgContainer.className = 'preview-item';
        
        const img = document.createElement('img');
        img.src = imageData;
        img.alt = `Captured image ${index + 1}`;
        
        const deleteBtn = document.createElement('button');
        deleteBtn.className = 'delete-btn';
        deleteBtn.innerHTML = '<i class="fas fa-trash"></i>';
        deleteBtn.onclick = () => deleteImage(index);
        
        imgContainer.appendChild(img);
        imgContainer.appendChild(deleteBtn);
        previewGrid.appendChild(imgContainer);
    });
}

function deleteImage(index) {
    capturedImages.splice(index, 1);
    
    if (capturedImages.length === 0) {
        retakeImages();
    } else {
        showPreview();
        updateCaptureProgress();
    }
}

function retakeImages() {
    capturedImages = [];
    document.getElementById('captureCount').textContent = '0';
    document.getElementById('progressFill').style.width = '0%';
    document.getElementById('instructionText').textContent = 
        'Position your face in the frame and click capture';
    
    document.getElementById('previewSection').classList.add('hidden');
    document.getElementById('cameraSection').classList.remove('hidden');
    
    startWebcam('video');
}

function cancelEnrollment() {
    stopWebcam();
    capturedImages = [];
    
    document.getElementById('cameraSection').classList.add('hidden');
    document.getElementById('previewSection').classList.add('hidden');
    document.getElementById('userInfoSection').classList.remove('hidden');
    
    // Reset progress
    document.getElementById('captureCount').textContent = '0';
    document.getElementById('progressFill').style.width = '0%';
}

async function submitEnrollment() {
    const userId = document.getElementById('userId').value.trim();
    const userName = document.getElementById('userName').value.trim();
    
    if (capturedImages.length < MAX_IMAGES) {
        showAlert(`Please capture all ${MAX_IMAGES} images`, 'error');
        return;
    }
    
    // Show loading status
    showStatus('Enrolling face... Please wait.', true);
    document.getElementById('previewSection').classList.add('hidden');
    
    try {
        // Prepare data - remove data URL prefix
        const images = capturedImages.map(img => img.split(',')[1]);
        
        const response = await fetch(`${API_BASE_URL}/api/enroll`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                user_id: userId,
                name: userName,
                images: images
            })
        });
        
        const data = await response.json();
        
        if (response.ok && data.status === 'success') {
            showAlert(`✅ ${data.message}`, 'success');
            
            // Reset form
            setTimeout(() => {
                resetEnrollmentForm();
                loadEnrolledUsers();
            }, 2000);
        } else {
            showAlert(`❌ ${data.message}`, 'error');
            document.getElementById('previewSection').classList.remove('hidden');
        }
    } catch (error) {
        console.error('Enrollment error:', error);
        showAlert('❌ Enrollment failed. Please try again.', 'error');
        document.getElementById('previewSection').classList.remove('hidden');
    } finally {
        hideStatus();
    }
}

function resetEnrollmentForm() {
    document.getElementById('userId').value = '';
    document.getElementById('userName').value = '';
    capturedImages = [];
    
    document.getElementById('statusMessage').classList.add('hidden');
    document.getElementById('userInfoSection').classList.remove('hidden');
    document.getElementById('captureCount').textContent = '0';
    document.getElementById('progressFill').style.width = '0%';
}

/**
 * UNLOCK FUNCTIONS
 */

function startUnlock() {
    document.getElementById('initialState').classList.add('hidden');
    document.getElementById('unlockCameraSection').classList.remove('hidden');
    
    startWebcam('unlockVideo');
}

async function verifyFace() {
    const video = document.getElementById('unlockVideo');
    const canvas = document.getElementById('unlockCanvas');
    const context = canvas.getContext('2d');
    
    // Capture current frame
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    context.drawImage(video, 0, 0);
    
    const imageData = canvas.toDataURL('image/jpeg', 0.9);
    
    // Show verifying status
    document.getElementById('verifyBtn').disabled = true;
    document.getElementById('unlockStatus').innerHTML = 
        '<i class="fas fa-spinner fa-spin"></i> Verifying...';
    
    try {
        // Verify face
        const response = await fetch(`${API_BASE_URL}/api/verify`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                image: imageData.split(',')[1]
            })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showVerificationResult(
                data.authenticated, 
                data.message, 
                data.similarity_score,
                null,  // No liveness score
                data.user_id
            );
            
            // Redirect to success page if authenticated
            if (data.authenticated) {
                setTimeout(() => {
                    window.location.href = `/success?user_id=${data.user_id}&score=${data.similarity_score.toFixed(2)}`;
                }, 2000);
            }
        } else {
            showAlert('❌ Verification failed. Please try again.', 'error');
        }
    } catch (error) {
        console.error('Verification error:', error);
        showAlert('❌ Verification failed. Please try again.', 'error');
    } finally {
        document.getElementById('verifyBtn').disabled = false;
    }
}

// Liveness detection removed for simplified verification

function showVerificationResult(success, message, similarityScore, livenessScore, userId) {
    stopWebcam();
    
    document.getElementById('unlockCameraSection').classList.add('hidden');
    document.getElementById('resultSection').classList.remove('hidden');
    
    const resultAnimation = document.getElementById('resultAnimation');
    const resultTitle = document.getElementById('resultTitle');
    const resultMessage = document.getElementById('resultMessage');
    
    if (success) {
        resultAnimation.innerHTML = '<i class="fas fa-check-circle fa-5x" style="color: #48bb78;"></i>';
        resultTitle.textContent = 'Access Granted ✅';
        resultTitle.style.color = '#48bb78';
    } else {
        resultAnimation.innerHTML = '<i class="fas fa-times-circle fa-5x" style="color: #f56565;"></i>';
        resultTitle.textContent = 'Access Denied ❌';
        resultTitle.style.color = '#f56565';
    }
    
    resultMessage.textContent = message;
    
    // Show details
    if (similarityScore !== null) {
        document.getElementById('resultDetails').classList.remove('hidden');
        document.getElementById('similarityScore').textContent = (similarityScore * 100).toFixed(1) + '%';
        document.getElementById('verifiedUserId').textContent = userId || 'Unknown';
        // Liveness result removed
    }
}

function cancelUnlock() {
    stopWebcam();
    
    document.getElementById('unlockCameraSection').classList.add('hidden');
    document.getElementById('initialState').classList.remove('hidden');
}

function tryAgain() {
    document.getElementById('resultSection').classList.add('hidden');
    document.getElementById('initialState').classList.remove('hidden');
}

function goToHome() {
    window.location.href = '/';
}

/**
 * UTILITY FUNCTIONS
 */

function stopWebcam() {
    if (videoStream) {
        videoStream.getTracks().forEach(track => track.stop());
        videoStream = null;
        console.log('Webcam stopped');
    }
}

function showStatus(message, loading = false) {
    const statusMessage = document.getElementById('statusMessage');
    const statusText = document.getElementById('statusText');
    
    statusText.textContent = message;
    statusMessage.classList.remove('hidden');
    
    if (!loading) {
        statusMessage.querySelector('.fa-spinner').classList.add('hidden');
    }
}

function hideStatus() {
    const statusMessage = document.getElementById('statusMessage');
    statusMessage.classList.add('hidden');
}

function showAlert(message, type = 'info') {
    // Create alert element
    const alert = document.createElement('div');
    alert.className = `alert alert-${type}`;
    alert.textContent = message;
    
    // Add to body
    document.body.appendChild(alert);
    
    // Animate in
    setTimeout(() => alert.classList.add('show'), 10);
    
    // Remove after 5 seconds
    setTimeout(() => {
        alert.classList.remove('show');
        setTimeout(() => alert.remove(), 300);
    }, 5000);
}

async function loadEnrolledUsers() {
    const userList = document.getElementById('userList');
    
    try {
        const response = await fetch(`${API_BASE_URL}/api/users`);
        const data = await response.json();
        
        if (response.ok && data.status === 'success') {
            if (data.users.length === 0) {
                userList.innerHTML = '<p class="text-muted">No users enrolled yet</p>';
            } else {
                userList.innerHTML = '';
                data.users.forEach(user => {
                    const userItem = document.createElement('div');
                    userItem.className = 'user-item';
                    userItem.innerHTML = `
                        <div class="user-info">
                            <i class="fas fa-user-circle"></i>
                            <div>
                                <strong>${user.name}</strong>
                                <small>ID: ${user.user_id}</small>
                            </div>
                        </div>
                        <button class="btn btn-small btn-danger" onclick="deleteUser('${user.user_id}')">
                            <i class="fas fa-trash"></i>
                        </button>
                    `;
                    userList.appendChild(userItem);
                });
            }
        }
    } catch (error) {
        console.error('Error loading users:', error);
        userList.innerHTML = '<p class="text-muted">Error loading users</p>';
    }
}

async function deleteUser(userId) {
    if (!confirm(`Are you sure you want to delete user ${userId}?`)) {
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/api/delete-user/${userId}`, {
            method: 'DELETE'
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showAlert(`✅ ${data.message}`, 'success');
            loadEnrolledUsers();
        } else {
            showAlert(`❌ ${data.message}`, 'error');
        }
    } catch (error) {
        console.error('Error deleting user:', error);
        showAlert('❌ Failed to delete user', 'error');
    }
}

/**
 * CLEANUP
 */

// Stop webcam when page is closed
window.addEventListener('beforeunload', () => {
    stopWebcam();
});

