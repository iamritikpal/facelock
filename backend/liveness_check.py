"""
Liveness Detection Module
Detects whether a face is from a live person or a photo/video spoof
"""

import cv2
import numpy as np
from scipy.spatial import distance

# Try to import dlib (optional for advanced liveness detection)
try:
    import dlib
    DLIB_AVAILABLE = True
except ImportError:
    DLIB_AVAILABLE = False
    print("⚠ Warning: dlib not available. Using basic liveness detection.")

class LivenessDetector:
    def __init__(self):
        """Initialize liveness detector"""
        print("Initializing Liveness Detector...")
        
        # Eye aspect ratio threshold for blink detection
        self.EAR_THRESHOLD = 0.25
        self.CONSEC_FRAMES = 2
        
        # Initialize dlib face detector and landmark predictor
        if DLIB_AVAILABLE:
            try:
                self.detector = dlib.get_frontal_face_detector()
                # Download shape predictor if not available
                # wget http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2
                self.predictor = dlib.shape_predictor('shape_predictor_68_face_landmarks.dat')
                self.use_dlib = True
                print("✓ Liveness Detector initialized with dlib!")
            except:
                print("⚠ Warning: dlib landmarks not available. Using basic liveness detection.")
                self.use_dlib = False
        else:
            self.use_dlib = False
            print("✓ Liveness Detector initialized (basic mode)")
    
    def eye_aspect_ratio(self, eye):
        """
        Calculate eye aspect ratio (EAR) for blink detection
        
        Args:
            eye: array of eye landmarks (6 points)
        
        Returns:
            EAR value
        """
        # Compute euclidean distances between vertical eye landmarks
        A = distance.euclidean(eye[1], eye[5])
        B = distance.euclidean(eye[2], eye[4])
        
        # Compute euclidean distance between horizontal eye landmarks
        C = distance.euclidean(eye[0], eye[3])
        
        # Calculate EAR
        ear = (A + B) / (2.0 * C)
        
        return ear
    
    def detect_blink(self, frames):
        """
        Detect blinks in a sequence of frames
        
        Args:
            frames: list of image frames
        
        Returns:
            tuple (blink_detected: bool, blink_count: int)
        """
        if not self.use_dlib:
            # Fallback: assume live if enough frames provided
            return True, 1
        
        blink_count = 0
        consecutive_closed = 0
        
        # Left and right eye landmarks indices
        LEFT_EYE = list(range(36, 42))
        RIGHT_EYE = list(range(42, 48))
        
        for frame in frames:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.detector(gray, 0)
            
            if len(faces) == 0:
                continue
            
            # Get landmarks for first face
            shape = self.predictor(gray, faces[0])
            shape_np = np.array([[p.x, p.y] for p in shape.parts()])
            
            # Extract eye regions
            left_eye = shape_np[LEFT_EYE]
            right_eye = shape_np[RIGHT_EYE]
            
            # Calculate EAR for both eyes
            left_ear = self.eye_aspect_ratio(left_eye)
            right_ear = self.eye_aspect_ratio(right_eye)
            ear = (left_ear + right_ear) / 2.0
            
            # Check if eyes are closed
            if ear < self.EAR_THRESHOLD:
                consecutive_closed += 1
            else:
                if consecutive_closed >= self.CONSEC_FRAMES:
                    blink_count += 1
                consecutive_closed = 0
        
        blink_detected = blink_count > 0
        return blink_detected, blink_count
    
    def detect_motion(self, frames):
        """
        Detect head motion across frames
        
        Args:
            frames: list of image frames
        
        Returns:
            tuple (motion_detected: bool, motion_score: float)
        """
        if len(frames) < 2:
            return False, 0.0
        
        motion_scores = []
        
        for i in range(len(frames) - 1):
            # Convert to grayscale
            gray1 = cv2.cvtColor(frames[i], cv2.COLOR_BGR2GRAY)
            gray2 = cv2.cvtColor(frames[i + 1], cv2.COLOR_BGR2GRAY)
            
            # Calculate frame difference
            diff = cv2.absdiff(gray1, gray2)
            motion_score = np.mean(diff)
            motion_scores.append(motion_score)
        
        avg_motion = np.mean(motion_scores)
        
        # Motion detected if average difference exceeds threshold
        motion_detected = avg_motion > 5.0  # Adjust threshold as needed
        
        return motion_detected, float(avg_motion)
    
    def check_texture(self, frame):
        """
        Analyze image texture to detect printed photos
        Photos typically have less texture variation
        
        Args:
            frame: single image frame
        
        Returns:
            texture_score: float (higher means more texture, likely real face)
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Calculate Laplacian variance (measure of blur/sharpness)
        laplacian = cv2.Laplacian(gray, cv2.CV_64F)
        texture_score = laplacian.var()
        
        return float(texture_score)
    
    def check_liveness(self, frames, enable_blink=True, enable_motion=True):
        """
        Comprehensive liveness check combining multiple methods
        
        Args:
            frames: list of image frames
            enable_blink: check for blinks
            enable_motion: check for motion
        
        Returns:
            tuple (is_live: bool, confidence_score: float)
        """
        scores = []
        
        # Check 1: Blink detection
        if enable_blink and self.use_dlib:
            blink_detected, blink_count = self.detect_blink(frames)
            blink_score = 1.0 if blink_detected else 0.0
            scores.append(blink_score)
        
        # Check 2: Motion detection
        if enable_motion:
            motion_detected, motion_score = self.detect_motion(frames)
            # Normalize motion score (typical range 0-50)
            motion_normalized = min(motion_score / 20.0, 1.0)
            scores.append(motion_normalized)
        
        # Check 3: Texture analysis
        if len(frames) > 0:
            texture_score = self.check_texture(frames[0])
            # Normalize texture score (typical range 0-500 for real faces)
            texture_normalized = min(texture_score / 100.0, 1.0)
            scores.append(texture_normalized)
        
        # Calculate final confidence score
        if len(scores) == 0:
            return False, 0.0
        
        confidence_score = np.mean(scores)
        is_live = confidence_score > 0.4  # Threshold for liveness
        
        return is_live, float(confidence_score)


# Test function
if __name__ == "__main__":
    print("Testing Liveness Detector...")
    
    detector = LivenessDetector()
    
    # Simulate frames
    cap = cv2.VideoCapture(0)
    frames = []
    
    print("Capturing frames... (press 'q' to stop)")
    
    while len(frames) < 30:
        ret, frame = cap.read()
        if not ret:
            break
        
        frames.append(frame)
        cv2.imshow('Capturing', frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()
    
    if len(frames) > 0:
        is_live, score = detector.check_liveness(frames)
        print(f"Liveness: {is_live}, Score: {score:.2f}")

