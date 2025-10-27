"""
Face Recognition Module
Handles face detection, embedding extraction, and comparison
"""

import cv2
import numpy as np
from mtcnn import MTCNN
from keras_facenet import FaceNet
from sklearn.metrics.pairwise import cosine_similarity

class FaceRecognizer:
    def __init__(self):
        """Initialize face detector and recognition model"""
        print("Initializing Face Recognition System...")
        
        # Initialize MTCNN for face detection
        self.detector = MTCNN()
        
        # Initialize FaceNet for face recognition
        self.embedder = FaceNet()
        
        print("✓ Face Recognition System initialized successfully!")
    
    def detect_faces(self, image):
        """
        Detect faces in an image
        
        Args:
            image: numpy array (BGR format from OpenCV)
        
        Returns:
            list of face dictionaries with 'box' and 'confidence'
        """
        # Convert BGR to RGB (MTCNN expects RGB)
        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Detect faces
        faces = self.detector.detect_faces(rgb_image)
        
        return faces
    
    def get_face_region(self, image, face):
        """
        Extract face region from image
        
        Args:
            image: numpy array (BGR format)
            face: face dictionary from detect_faces
        
        Returns:
            cropped face image
        """
        x, y, w, h = face['box']
        
        # Add some padding
        padding = 20
        x = max(0, x - padding)
        y = max(0, y - padding)
        w = w + 2 * padding
        h = h + 2 * padding
        
        # Extract face
        face_img = image[y:y+h, x:x+w]
        
        return face_img
    
    def preprocess_face(self, face_img, target_size=(160, 160)):
        """
        Preprocess face for embedding extraction
        
        Args:
            face_img: face image
            target_size: target size for FaceNet (160x160)
        
        Returns:
            preprocessed face image
        """
        # Resize to target size
        face_resized = cv2.resize(face_img, target_size)
        
        # Convert BGR to RGB
        face_rgb = cv2.cvtColor(face_resized, cv2.COLOR_BGR2RGB)
        
        return face_rgb
    
    def get_embedding(self, image, face):
        """
        Get face embedding vector
        
        Args:
            image: original image
            face: face dictionary from detect_faces
        
        Returns:
            embedding vector (numpy array)
        """
        # Extract face region
        face_img = self.get_face_region(image, face)
        
        # Preprocess
        face_preprocessed = self.preprocess_face(face_img)
        
        # Get embedding
        # FaceNet expects a batch, so add batch dimension
        face_batch = np.expand_dims(face_preprocessed, axis=0)
        embedding = self.embedder.embeddings(face_batch)[0]
        
        return embedding
    
    def compare_embeddings(self, embedding1, embedding2):
        """
        Compare two embeddings using cosine similarity
        
        Args:
            embedding1: first embedding vector
            embedding2: second embedding vector
        
        Returns:
            similarity score (0 to 1, higher is more similar)
        """
        # Reshape for sklearn
        emb1 = embedding1.reshape(1, -1)
        emb2 = embedding2.reshape(1, -1)
        
        # Calculate cosine similarity
        similarity = cosine_similarity(emb1, emb2)[0][0]
        
        return similarity
    
    def verify_face(self, embedding1, embedding2, threshold=0.6):
        """
        Verify if two embeddings belong to the same person
        
        Args:
            embedding1: first embedding
            embedding2: second embedding
            threshold: similarity threshold (default 0.6)
        
        Returns:
            tuple (is_match: bool, similarity_score: float)
        """
        score = self.compare_embeddings(embedding1, embedding2)
        is_match = score >= threshold
        
        return is_match, score
    
    def draw_faces(self, image, faces):
        """
        Draw bounding boxes around detected faces
        
        Args:
            image: original image
            faces: list of face dictionaries
        
        Returns:
            image with drawn faces
        """
        output = image.copy()
        
        for face in faces:
            x, y, w, h = face['box']
            confidence = face['confidence']
            
            # Draw rectangle
            cv2.rectangle(output, (x, y), (x+w, y+h), (0, 255, 0), 2)
            
            # Draw confidence
            label = f"{confidence:.2f}"
            cv2.putText(output, label, (x, y-10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        
        return output


# Test function
if __name__ == "__main__":
    print("Testing Face Recognition Module...")
    
    # Initialize
    recognizer = FaceRecognizer()
    
    # Load test image
    test_image = cv2.imread("test_image.jpg")
    
    if test_image is not None:
        # Detect faces
        faces = recognizer.detect_faces(test_image)
        print(f"Detected {len(faces)} face(s)")
        
        if len(faces) > 0:
            # Get embedding for first face
            embedding = recognizer.get_embedding(test_image, faces[0])
            print(f"Embedding shape: {embedding.shape}")
            
            # Draw faces
            output = recognizer.draw_faces(test_image, faces)
            cv2.imshow("Detected Faces", output)
            cv2.waitKey(0)
            cv2.destroyAllWindows()
    else:
        print("No test image found. Skipping test.")

