"""
FaceLock - Face Detection & Unlock System
Flask Backend Application
"""

from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
import os
import base64
import numpy as np
from datetime import datetime
import cv2

# Import custom modules
from face_recognition_module import FaceRecognizer
from liveness_check import LivenessDetector
from utils import decode_base64_image, encode_image_to_base64

app = Flask(__name__, 
            template_folder='../templates',
            static_folder='../static')
CORS(app)

# Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'
app.config['UPLOAD_FOLDER'] = 'uploads'

# Initialize database
db = SQLAlchemy(app)

# Initialize face recognizer and liveness detector
face_recognizer = FaceRecognizer()
liveness_detector = LivenessDetector()

# Database Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(100), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    embeddings = db.relationship('FaceEmbedding', backref='user', lazy=True, cascade='all, delete-orphan')

class FaceEmbedding(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(100), db.ForeignKey('user.user_id'), nullable=False)
    embedding = db.Column(db.PickleType, nullable=False)  # Store numpy array as pickle
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class AccessLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(100), nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20))  # 'success' or 'denied'
    similarity_score = db.Column(db.Float, nullable=True)

# Create upload folder
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Routes
@app.route('/')
def index():
    """Enrollment page"""
    return render_template('index.html')

@app.route('/unlock')
def unlock():
    """Face unlock page"""
    return render_template('unlock.html')

@app.route('/success')
def success():
    """Success page"""
    return render_template('success.html')

# API Endpoints
@app.route('/api/enroll', methods=['POST'])
def enroll():
    """
    Enroll a new user with face images
    Expected JSON: {
        "user_id": "unique_id",
        "name": "User Name",
        "images": ["base64_image1", "base64_image2", ...]
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'user_id' not in data or 'images' not in data:
            return jsonify({
                'status': 'error',
                'message': 'Missing required fields: user_id, images'
            }), 400
        
        user_id = data['user_id']
        name = data.get('name', user_id)
        images = data['images']
        
        if not images or len(images) == 0:
            return jsonify({
                'status': 'error',
                'message': 'At least one image is required'
            }), 400
        
        # Check if user already exists
        existing_user = User.query.filter_by(user_id=user_id).first()
        if existing_user:
            return jsonify({
                'status': 'error',
                'message': f'User {user_id} already enrolled'
            }), 400
        
        # Process each image and extract embeddings
        embeddings = []
        for idx, img_base64 in enumerate(images):
            try:
                # Decode base64 image
                img = decode_base64_image(img_base64)
                
                # Detect face and get embedding
                faces = face_recognizer.detect_faces(img)
                
                if len(faces) == 0:
                    return jsonify({
                        'status': 'error',
                        'message': f'No face detected in image {idx + 1}'
                    }), 400
                
                if len(faces) > 1:
                    return jsonify({
                        'status': 'error',
                        'message': f'Multiple faces detected in image {idx + 1}. Please ensure only one face per image.'
                    }), 400
                
                # Get embedding for the detected face
                embedding = face_recognizer.get_embedding(img, faces[0])
                embeddings.append(embedding)
                
            except Exception as e:
                return jsonify({
                    'status': 'error',
                    'message': f'Error processing image {idx + 1}: {str(e)}'
                }), 400
        
        # Create new user
        new_user = User(user_id=user_id, name=name)
        db.session.add(new_user)
        
        # Store embeddings
        for embedding in embeddings:
            face_embedding = FaceEmbedding(user_id=user_id, embedding=embedding)
            db.session.add(face_embedding)
        
        db.session.commit()
        
        return jsonify({
            'status': 'success',
            'message': f'User {name} enrolled successfully',
            'user_id': user_id,
            'embeddings_count': len(embeddings)
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'status': 'error',
            'message': f'Enrollment failed: {str(e)}'
        }), 500

@app.route('/api/verify', methods=['POST'])
def verify():
    """
    Verify face against enrolled users
    Expected JSON: {
        "image": "base64_image"
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'image' not in data:
            return jsonify({
                'status': 'error',
                'message': 'Missing required field: image'
            }), 400
        
        img_base64 = data['image']
        
        # Decode image
        img = decode_base64_image(img_base64)
        
        # Detect faces
        faces = face_recognizer.detect_faces(img)
        
        if len(faces) == 0:
            return jsonify({
                'authenticated': False,
                'message': 'No face detected',
                'similarity_score': 0.0
            }), 200
        
        if len(faces) > 1:
            return jsonify({
                'authenticated': False,
                'message': 'Multiple faces detected',
                'similarity_score': 0.0
            }), 200
        
        # Get embedding for detected face
        current_embedding = face_recognizer.get_embedding(img, faces[0])
        
        # Compare with all enrolled users
        best_match = None
        best_score = 0.0
        threshold = 0.6  # Similarity threshold
        
        all_users = User.query.all()
        
        for user in all_users:
            for face_embedding in user.embeddings:
                stored_embedding = face_embedding.embedding
                similarity = face_recognizer.compare_embeddings(current_embedding, stored_embedding)
                
                if similarity > best_score:
                    best_score = similarity
                    best_match = user
        
        # Log access attempt
        if best_match and best_score >= threshold:
            log_entry = AccessLog(
                user_id=best_match.user_id,
                status='success',
                similarity_score=best_score
            )
            authenticated = True
            message = f'Welcome, {best_match.name}!'
            user_id = best_match.user_id
        else:
            log_entry = AccessLog(
                user_id=None,
                status='denied',
                similarity_score=best_score
            )
            authenticated = False
            message = 'Face not recognized'
            user_id = None
        
        db.session.add(log_entry)
        db.session.commit()
        
        return jsonify({
            'authenticated': authenticated,
            'message': message,
            'similarity_score': float(best_score),
            'user_id': user_id,
            'threshold': threshold
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Verification failed: {str(e)}'
        }), 500

@app.route('/api/liveness-check', methods=['POST'])
def liveness_check():
    """
    Check if the face is live (not a photo)
    Expected JSON: {
        "images": ["base64_image1", "base64_image2", ...]  # Multiple frames
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'images' not in data:
            return jsonify({
                'status': 'error',
                'message': 'Missing required field: images'
            }), 400
        
        images_base64 = data['images']
        
        if len(images_base64) < 5:
            return jsonify({
                'status': 'error',
                'message': 'At least 5 frames required for liveness detection'
            }), 400
        
        # Decode images
        frames = [decode_base64_image(img) for img in images_base64]
        
        # Perform liveness detection
        is_live, liveness_score = liveness_detector.check_liveness(frames)
        
        return jsonify({
            'is_live': bool(is_live),
            'liveness_score': float(liveness_score),
            'message': 'Live person detected' if is_live else 'Spoofing attempt detected'
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Liveness check failed: {str(e)}'
        }), 500

@app.route('/api/users', methods=['GET'])
def get_users():
    """Get all enrolled users"""
    try:
        users = User.query.all()
        user_list = [{
            'user_id': user.user_id,
            'name': user.name,
            'created_at': user.created_at.isoformat(),
            'embeddings_count': len(user.embeddings)
        } for user in users]
        
        return jsonify({
            'status': 'success',
            'users': user_list,
            'count': len(user_list)
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/delete-user/<user_id>', methods=['DELETE'])
def delete_user(user_id):
    """Delete a user"""
    try:
        user = User.query.filter_by(user_id=user_id).first()
        
        if not user:
            return jsonify({
                'status': 'error',
                'message': 'User not found'
            }), 404
        
        db.session.delete(user)
        db.session.commit()
        
        return jsonify({
            'status': 'success',
            'message': f'User {user_id} deleted successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

# Initialize database
with app.app_context():
    db.create_all()
    print("Database initialized successfully!")

if __name__ == '__main__':
    print("=" * 50)
    print("🔒 FaceLock System Starting...")
    print("=" * 50)
    print("📱 Enrollment: http://localhost:5000/")
    print("🔓 Unlock: http://localhost:5000/unlock")
    print("=" * 50)
    app.run(debug=True, host='0.0.0.0', port=5000)

