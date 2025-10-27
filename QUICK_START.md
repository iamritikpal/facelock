# 🚀 FaceLock Quick Start Guide

Get up and running with FaceLock in 5 minutes!

## ⚡ Quick Installation

### Option 1: Automated Setup (Recommended)

```bash
# Run the setup script
python setup.py

# Start the application
python run.py
```

### Option 2: Manual Setup

```bash
# Install dependencies
pip install -r backend/requirements.txt

# Run the application
cd backend
python app.py
```

## 🌐 Access the Application

Open your browser and go to:
```
http://localhost:5000
```

## 📝 First Time Usage

### 1. Enroll Your Face

1. Go to the **Enrollment** page (default home page)
2. Enter your **User ID** and **Name**
3. Click **"Start Face Capture"**
4. Allow camera permissions when prompted
5. Capture **5 photos** of your face from different angles
6. Click **"Complete Enrollment"**

**Tips for best results:**
- Ensure good lighting
- Look directly at the camera
- Try different angles (front, slightly left, slightly right)
- Remove glasses if possible (or capture with and without)
- Keep a neutral expression

### 2. Unlock with Your Face

1. Go to the **Unlock** page
2. Click **"Start Face Unlock"**
3. Allow camera permissions
4. Position your face in the frame
5. Click **"Verify Face"**
6. Wait for verification (1-2 seconds)
7. Access granted! 🎉

## 🛠️ Troubleshooting

### Camera Not Working

**Problem**: "Could not access webcam" error

**Solutions**:
- Check browser permissions (allow camera access)
- Close other applications using the camera
- Try a different browser (Chrome/Firefox recommended)
- Use HTTPS if accessing from another device

### Low Recognition Accuracy

**Problem**: System doesn't recognize you

**Solutions**:
- Re-enroll with better lighting
- Capture more varied angles during enrollment
- Clean your camera lens
- Ensure your face is well-lit and clearly visible

### Installation Errors

**Problem**: Packages fail to install

**Solutions**:
```bash
# Upgrade pip
python -m pip install --upgrade pip

# Install with no cache
pip install --no-cache-dir -r backend/requirements.txt

# For Windows users with dlib issues:
pip install dlib-binary
```

## 🔧 Configuration

### Adjust Recognition Sensitivity

Edit `backend/app.py` line ~235:

```python
threshold = 0.6  # Default: 60% similarity required

# More strict (fewer false positives):
threshold = 0.7

# More lenient (fewer false negatives):
threshold = 0.5
```

### Change Port

Edit `backend/app.py` line ~445:

```python
app.run(debug=True, host='0.0.0.0', port=5000)
#                                         ^^^^ Change this
```

## 📱 Use on Mobile

1. Find your computer's IP address:
   ```bash
   # Windows
   ipconfig
   
   # Mac/Linux
   ifconfig
   ```

2. Access from mobile browser:
   ```
   http://YOUR_IP_ADDRESS:5000
   ```

3. Allow camera permissions on mobile

## 🐳 Docker Deployment

For easy deployment:

```bash
# Build and run with Docker Compose
docker-compose up --build

# Access at http://localhost:5000
```

## 📊 System Requirements

- **Python**: 3.9 or higher
- **RAM**: 4GB minimum (8GB recommended)
- **Webcam**: Required
- **Browser**: Chrome, Firefox, Edge, or Safari (latest versions)
- **OS**: Windows, macOS, or Linux

## 🎯 Next Steps

1. **Enroll multiple users** - Test with friends/family
2. **Try liveness detection** - Enable anti-spoofing
3. **Customize the UI** - Edit `static/css/style.css`
4. **Explore the API** - Build your own integrations
5. **Deploy to production** - Use Docker or cloud platforms

## 📚 Additional Resources

- **Full Documentation**: See `README.md`
- **API Reference**: Check API endpoints in `README.md`
- **Troubleshooting**: Visit GitHub Issues
- **Security Best Practices**: Review security section in docs

## 💡 Tips & Tricks

### Multiple Face Captures
The system requires 5 face images during enrollment. This improves accuracy by:
- Capturing different lighting conditions
- Accounting for slight facial variations
- Reducing false negatives

### Liveness Detection
Enable "Liveness Detection" during unlock to prevent spoofing with photos or videos.

### User Management
- View all enrolled users on the enrollment page
- Delete users by clicking the trash icon
- Re-enroll users to update their face data

## 🆘 Need Help?

1. Check the troubleshooting section above
2. Review the full `README.md`
3. Open an issue on GitHub
4. Check existing issues for solutions

## ⚠️ Important Notes

- **Privacy**: Face data is stored locally in SQLite database
- **Security**: Use HTTPS in production environments
- **Lighting**: Good lighting is crucial for accuracy
- **Angles**: Capture faces from multiple angles during enrollment
- **Updates**: Keep dependencies updated for security patches

---

**Happy face unlocking! 🔓✨**

Need more details? Check the full `README.md` file.

