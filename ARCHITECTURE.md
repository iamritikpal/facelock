# 🏗️ FaceLock Architecture

Comprehensive technical architecture and design documentation.

## 📊 System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        Frontend Layer                        │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │  index.html  │  │ unlock.html  │  │success.html  │      │
│  │  (Enroll)    │  │  (Verify)    │  │  (Success)   │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│         │                  │                  │              │
│         └──────────────────┴──────────────────┘              │
│                            │                                 │
│                     ┌──────▼──────┐                         │
│                     │  script.js  │                         │
│                     │  (Webcam,   │                         │
│                     │   API calls)│                         │
│                     └──────┬──────┘                         │
└────────────────────────────┼──────────────────────────────────┘
                             │ HTTP/HTTPS
                             │ JSON/Base64
┌────────────────────────────▼──────────────────────────────────┐
│                        Backend Layer                          │
│                     Flask Application                         │
│                                                               │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │                     app.py (Routes)                     │ │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐               │ │
│  │  │/api/enroll│/api/verify│/api/liveness│               │ │
│  │  └──────────┘ └──────────┘ └──────────┘               │ │
│  └───┬─────────────────┬─────────────────┬────────────────┘ │
│      │                 │                 │                   │
│  ┌───▼─────────────┐  │  ┌─────────────▼────────────────┐  │
│  │face_recognition │  │  │   liveness_check.py          │  │
│  │    _module.py   │  │  │   - Blink detection          │  │
│  │  - MTCNN        │  │  │   - Motion detection         │  │
│  │  - FaceNet      │  │  │   - Texture analysis         │  │
│  │  - Embeddings   │  │  └──────────────────────────────┘  │
│  └─────────────────┘  │                                     │
│                       │                                     │
│  ┌────────────────────▼──────────────────────────────────┐ │
│  │                   utils.py                            │ │
│  │  - Image encoding/decoding                            │ │
│  │  - Base64 conversion                                  │ │
│  │  - Image preprocessing                                │ │
│  └───────────────────────────────────────────────────────┘ │
└────────────────────────────┬──────────────────────────────────┘
                             │
┌────────────────────────────▼──────────────────────────────────┐
│                      Data Layer                               │
│                                                               │
│  ┌──────────────────────────────────────────────────────┐   │
│  │              SQLite Database (database.db)            │   │
│  │                                                       │   │
│  │  ┌──────────┐  ┌───────────────┐  ┌─────────────┐  │   │
│  │  │  Users   │  │FaceEmbeddings │  │ AccessLogs  │  │   │
│  │  ├──────────┤  ├───────────────┤  ├─────────────┤  │   │
│  │  │ id       │  │ id            │  │ id          │  │   │
│  │  │ user_id  │  │ user_id       │  │ user_id     │  │   │
│  │  │ name     │  │ embedding     │  │ timestamp   │  │   │
│  │  │created_at│  │ created_at    │  │ status      │  │   │
│  │  └──────────┘  └───────────────┘  │similarity   │  │   │
│  │                                    └─────────────┘  │   │
│  └──────────────────────────────────────────────────────┘   │
└───────────────────────────────────────────────────────────────┘
```

## 🔍 Component Details

### Frontend Components

#### 1. HTML Pages

**index.html (Enrollment)**
- User information form (User ID, Name)
- Webcam video stream
- Image capture interface
- Progress tracking (5 images)
- Preview gallery
- User list management

**unlock.html (Verification)**
- Lock screen interface
- Live webcam feed
- Verification trigger
- Liveness detection toggle
- Result display
- Security features info

**success.html (Success Page)**
- Success animation
- User welcome message
- Access details
- Navigation options

#### 2. JavaScript (script.js)

**Core Functions:**
- `startWebcam()` - Initialize camera access
- `captureImage()` - Capture frame from video
- `submitEnrollment()` - Send images to backend
- `verifyFace()` - Authenticate user
- `checkLiveness()` - Anti-spoofing check
- `loadEnrolledUsers()` - Fetch user list

**Data Flow:**
1. Capture video frame
2. Convert to canvas
3. Encode as base64
4. Send to API
5. Display results

#### 3. CSS (style.css)

**Design System:**
- CSS Variables for theming
- Gradient backgrounds
- Card-based layouts
- Responsive grid
- Animations (slide, pulse, scan)
- Mobile-first design

### Backend Components

#### 1. Flask Application (app.py)

**Database Models:**
```python
User
├── id (Primary Key)
├── user_id (Unique)
├── name
├── created_at
└── embeddings (Relationship)

FaceEmbedding
├── id (Primary Key)
├── user_id (Foreign Key)
├── embedding (PickleType)
└── created_at

AccessLog
├── id (Primary Key)
├── user_id
├── timestamp
├── status
└── similarity_score
```

**API Endpoints:**

1. **POST /api/enroll**
   - Input: User info + images
   - Process: Detect faces → Generate embeddings → Store in DB
   - Output: Success/error status

2. **POST /api/verify**
   - Input: Single image
   - Process: Detect face → Compare embeddings → Find match
   - Output: Authentication result + similarity score

3. **POST /api/liveness-check**
   - Input: Multiple frames
   - Process: Analyze motion, blinks, texture
   - Output: Liveness score

4. **GET /api/users**
   - Output: List of enrolled users

5. **DELETE /api/delete-user/<user_id>**
   - Process: Remove user and embeddings
   - Output: Success/error status

#### 2. Face Recognition Module (face_recognition_module.py)

**Class: FaceRecognizer**

```python
FaceRecognizer
├── __init__()
│   ├── MTCNN detector
│   └── FaceNet embedder
├── detect_faces(image)
│   └── Returns: List of face locations
├── get_embedding(image, face)
│   └── Returns: 128-dim vector
├── compare_embeddings(emb1, emb2)
│   └── Returns: Cosine similarity score
└── verify_face(emb1, emb2, threshold)
    └── Returns: (is_match, score)
```

**Pipeline:**
```
Input Image
    ↓
MTCNN Detection
    ↓
Face Alignment
    ↓
Preprocessing (160x160, RGB)
    ↓
FaceNet Inference
    ↓
128-D Embedding Vector
```

#### 3. Liveness Detection (liveness_check.py)

**Class: LivenessDetector**

```python
LivenessDetector
├── __init__()
│   └── dlib detector (optional)
├── detect_blink(frames)
│   └── Eye Aspect Ratio (EAR) analysis
├── detect_motion(frames)
│   └── Frame difference analysis
├── check_texture(frame)
│   └── Laplacian variance
└── check_liveness(frames)
    └── Combined scoring
```

**Liveness Scoring:**
```
Liveness Score = (Blink Score + Motion Score + Texture Score) / 3

Blink Score:    1.0 if blink detected, 0.0 otherwise
Motion Score:   normalized(average_frame_difference)
Texture Score:  normalized(laplacian_variance)

Threshold: > 0.4 = Live person
```

#### 4. Utilities (utils.py)

**Functions:**
- `decode_base64_image()` - Base64 → NumPy array
- `encode_image_to_base64()` - NumPy array → Base64
- `resize_image()` - Maintain aspect ratio
- `validate_image()` - Check size/format
- `preprocess_image()` - Enhance for detection
- `calculate_face_quality()` - Quality scoring

## 🔐 Security Architecture

### Data Flow Security

```
User Browser
    ↓ (HTTPS)
Flask Server
    ↓ (Local)
SQLite Database
```

### Security Measures

1. **Data Privacy**
   - Store embeddings, not raw images
   - No persistent image storage
   - Local database (not cloud)

2. **Transport Security**
   - HTTPS in production
   - CORS configuration
   - Input validation

3. **Anti-Spoofing**
   - Liveness detection
   - Texture analysis
   - Motion verification

4. **Access Control**
   - Rate limiting (to be implemented)
   - Session management (to be implemented)
   - User authentication (to be implemented)

## 🚀 Performance Optimization

### Inference Times

| Operation | Time | Optimizations |
|-----------|------|---------------|
| Face Detection (MTCNN) | 100-200ms | - Resize large images<br>- Use single-shot detector option |
| Embedding Extraction (FaceNet) | 50-100ms | - Batch processing<br>- Model quantization |
| Similarity Comparison | 10-50ms | - Vectorized operations<br>- NumPy optimization |
| Liveness Check | 200-500ms | - Parallel frame processing<br>- Early exit on failure |

**Total Unlock Time: ~500ms-1s**

### Optimization Strategies

1. **Model Optimization**
   - Use TFLite for mobile
   - INT8 quantization
   - ONNX conversion

2. **Caching**
   - Cache loaded models
   - Session storage for embeddings
   - Redis for distributed caching

3. **Parallel Processing**
   - Multi-threading for frame capture
   - Async API calls
   - Background tasks for logging

4. **Database Optimization**
   - Index on user_id
   - Connection pooling
   - Batch inserts

## 📈 Scalability

### Current Limitations

- **Users**: ~1000 users (SQLite)
- **Concurrent Requests**: ~10-50 (Flask dev server)
- **Response Time**: Linear with user count

### Scaling Solutions

1. **Horizontal Scaling**
   - Multiple Flask instances
   - Load balancer (nginx)
   - Separate workers

2. **Database Scaling**
   - PostgreSQL for production
   - Read replicas
   - Sharding by user_id

3. **Caching Layer**
   - Redis for embeddings
   - CDN for static files
   - Browser caching

4. **Microservices**
   - Separate face detection service
   - Separate liveness service
   - Message queue (RabbitMQ)

## 🧪 Testing Strategy

### Unit Tests
- Face detection accuracy
- Embedding consistency
- Similarity calculation
- Liveness detection

### Integration Tests
- API endpoint responses
- Database operations
- End-to-end enrollment
- End-to-end verification

### Performance Tests
- Load testing (locust)
- Stress testing
- Memory profiling
- Response time benchmarks

## 🔄 CI/CD Pipeline

```
┌──────────────┐
│ Git Push     │
└──────┬───────┘
       │
┌──────▼───────┐
│ GitHub       │
│ Actions      │
└──────┬───────┘
       │
┌──────▼───────┐
│ Tests        │
│ - Unit       │
│ - Integration│
└──────┬───────┘
       │
┌──────▼───────┐
│ Build Docker │
│ Image        │
└──────┬───────┘
       │
┌──────▼───────┐
│ Deploy       │
│ - Dev        │
│ - Staging    │
│ - Production │
└──────────────┘
```

## 📦 Deployment Options

### 1. Local Development
```bash
python backend/app.py
```

### 2. Docker
```bash
docker-compose up
```

### 3. Cloud Platforms

**Heroku:**
```bash
heroku create facelock
git push heroku main
```

**AWS EC2:**
- Launch EC2 instance
- Install dependencies
- Run with gunicorn

**Google Cloud Run:**
- Build container
- Deploy to Cloud Run
- Auto-scaling enabled

## 🔮 Future Enhancements

1. **Multi-Factor Authentication**
   - Face + PIN
   - Face + OTP
   - Biometric fusion

2. **Advanced Features**
   - Age verification
   - Emotion detection
   - Mask detection
   - Multiple face support

3. **Performance**
   - Edge deployment
   - TensorFlow Lite
   - WebAssembly

4. **Security**
   - Homomorphic encryption
   - Federated learning
   - Privacy-preserving ML

## 📚 References

- **MTCNN Paper**: Zhang et al., "Joint Face Detection and Alignment using Multi-task Cascaded Convolutional Networks"
- **FaceNet Paper**: Schroff et al., "FaceNet: A Unified Embedding for Face Recognition and Clustering"
- **Liveness Detection**: Various anti-spoofing papers and techniques

---

**Last Updated**: October 27, 2025

