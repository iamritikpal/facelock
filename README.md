# 🔒 FaceLock - Face Detection & Unlock System

![FaceLock Banner](https://img.shields.io/badge/FaceLock-Face%20Authentication-blue)
![Python](https://img.shields.io/badge/Python-3.9%2B-green)
![Flask](https://img.shields.io/badge/Flask-2.3-lightgrey)
![License](https://img.shields.io/badge/License-MIT-yellow)

A modern **Face Detection and Unlock System** similar to mobile phone face locks. Built with HTML, CSS, JavaScript on the frontend and Flask (Python) on the backend, powered by deep learning models for face recognition and liveness detection.

## 🎯 Features

- ✅ **Face Enrollment**: Capture and register multiple face images per user
- 🔓 **Face Unlock**: Real-time face verification using webcam
- 🧠 **Deep Learning**: FaceNet embeddings with MTCNN face detection
- 🛡️ **Anti-Spoofing**: Liveness detection to prevent photo/video attacks
- 💾 **Secure Storage**: SQLite database with encrypted face embeddings
- 🎨 **Modern UI**: Beautiful, responsive web interface
- 📱 **Responsive Design**: Works on desktop and mobile devices

## 🚀 Quick Start

### Prerequisites

- Python 3.9 or higher
- Webcam/Camera access
- pip (Python package manager)

### Installation

1. **Clone or navigate to the project directory**
```bash
cd Facedetection
```

2. **Install Python dependencies**
```bash
pip install -r backend/requirements.txt
```

3. **Download face landmark model (for advanced liveness detection)**
```bash
# Download shape_predictor_68_face_landmarks.dat
# Option 1: Direct download
wget http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2
bunzip2 shape_predictor_68_face_landmarks.dat.bz2
mv shape_predictor_68_face_landmarks.dat backend/

# Option 2: Use the simplified version (already implemented)
# The system works without this file using basic liveness detection
```

4. **Run the application**
```bash
cd backend
python app.py
```

5. **Open your browser**
```
http://localhost:5000
```

## 📂 Project Structure

```
FaceLock/
├── backend/
│   ├── app.py                      # Flask main application
│   ├── face_recognition_module.py  # Face detection & recognition
│   ├── liveness_check.py           # Anti-spoofing module
│   ├── utils.py                    # Helper functions
│   ├── requirements.txt            # Python dependencies
│   └── database.db                 # SQLite database (auto-created)
│
├── templates/
│   ├── index.html                  # Enrollment page
│   ├── unlock.html                 # Face unlock page
│   └── success.html                # Success page
│
├── static/
│   ├── css/
│   │   └── style.css              # Modern UI styles
│   ├── js/
│   │   └── script.js              # Frontend JavaScript
│   └── images/                    # Static images
│
├── model/                         # ML models (auto-downloaded)
│   └── (FaceNet models)
│
├── uploads/                       # Temporary uploads
├── Dockerfile                     # Docker configuration
├── docker-compose.yml             # Docker Compose setup
└── README.md                      # This file
```

## 🎓 How It Works

### 1. Face Enrollment
- User provides ID and name
- System captures 5 face images from different angles
- MTCNN detects faces in each image
- FaceNet generates 128-dimensional embeddings
- Embeddings stored in SQLite database

### 2. Face Unlock
- Webcam captures live video feed
- Optional: Liveness detection (motion/blink detection)
- Face detected and embedding extracted
- Cosine similarity comparison with stored embeddings
- Access granted if similarity > threshold (60%)

### 3. Liveness Detection
- **Motion Detection**: Analyzes frame-to-frame differences
- **Blink Detection**: Eye aspect ratio analysis (requires dlib)
- **Texture Analysis**: Detects printed photos vs real skin

## 🔧 API Endpoints

### `POST /api/enroll`
Enroll a new user with face images.

**Request:**
```json
{
  "user_id": "john_doe",
  "name": "John Doe",
  "images": ["base64_image1", "base64_image2", ...]
}
```

**Response:**
```json
{
  "status": "success",
  "message": "User John Doe enrolled successfully",
  "user_id": "john_doe",
  "embeddings_count": 5
}
```

### `POST /api/verify`
Verify a face against enrolled users.

**Request:**
```json
{
  "image": "base64_image"
}
```

**Response:**
```json
{
  "authenticated": true,
  "message": "Welcome, John Doe!",
  "similarity_score": 0.85,
  "user_id": "john_doe",
  "threshold": 0.6
}
```

### `POST /api/liveness-check`
Check if face is from a live person.

**Request:**
```json
{
  "images": ["base64_frame1", "base64_frame2", ...]
}
```

**Response:**
```json
{
  "is_live": true,
  "liveness_score": 0.78,
  "message": "Live person detected"
}
```

### `GET /api/users`
Get list of enrolled users.

**Response:**
```json
{
  "status": "success",
  "users": [
    {
      "user_id": "john_doe",
      "name": "John Doe",
      "created_at": "2025-10-27T12:00:00",
      "embeddings_count": 5
    }
  ],
  "count": 1
}
```

### `DELETE /api/delete-user/<user_id>`
Delete an enrolled user.

**Response:**
```json
{
  "status": "success",
  "message": "User john_doe deleted successfully"
}
```

## 🐳 Docker Deployment

### Using Docker Compose (Recommended)

```bash
# Build and run
docker-compose up --build

# Access at http://localhost:5000
```

### Using Docker

```bash
# Build image
docker build -t facelock .

# Run container
docker run -p 5000:5000 facelock
```

## 🔐 Security Considerations

1. **Data Privacy**: Face embeddings are stored as numerical vectors, not actual images
2. **HTTPS**: Use HTTPS in production to encrypt data transmission
3. **Access Control**: Add authentication/authorization for API endpoints
4. **Rate Limiting**: Implement rate limiting to prevent brute force attacks
5. **Secure Storage**: Consider encrypting the database in production

## ⚙️ Configuration

Edit `backend/app.py` to customize:

- **Similarity Threshold**: Line ~235, default is `0.6` (60%)
- **Database Path**: Line 23, SQLite database location
- **Upload Folder**: Line 25, temporary file storage
- **Port**: Line 445, default is `5000`

## 📊 Performance

- **Face Detection**: ~100-200ms per frame (MTCNN)
- **Embedding Extraction**: ~50-100ms per face (FaceNet)
- **Verification**: ~10-50ms (cosine similarity)
- **Total Unlock Time**: ~500ms-1s (including liveness check)

## 🐛 Troubleshooting

### Webcam not working
- Check browser permissions (allow camera access)
- Try HTTPS instead of HTTP
- Test with different browsers (Chrome/Firefox recommended)

### TensorFlow warnings
```bash
# Suppress warnings (optional)
export TF_CPP_MIN_LOG_LEVEL=2
```

### Low accuracy
- Ensure good lighting conditions
- Capture faces from multiple angles during enrollment
- Adjust similarity threshold in code

### Installation errors (dlib)
```bash
# Windows: Install pre-built binary
pip install dlib-binary

# Linux: Install dependencies first
sudo apt-get install cmake
sudo apt-get install libboost-all-dev
pip install dlib
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **MTCNN**: Joint Face Detection and Alignment using Multi-task Cascaded Convolutional Networks
- **FaceNet**: A Unified Embedding for Face Recognition and Clustering
- **Flask**: Micro web framework for Python
- **OpenCV**: Open Source Computer Vision Library

## 📧 Contact

For questions or support, please open an issue in the repository.

---

**Made with ❤️ for secure face authentication**

**⚠️ Disclaimer**: This system is for educational and research purposes. For production use, consider additional security measures and compliance with privacy regulations (GDPR, CCPA, etc.).

