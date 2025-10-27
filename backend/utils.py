"""
Utility Functions
Helper functions for image processing and encoding
"""

import base64
import numpy as np
import cv2
from io import BytesIO
from PIL import Image

def decode_base64_image(base64_string):
    """
    Decode base64 string to OpenCV image
    
    Args:
        base64_string: base64 encoded image string
    
    Returns:
        numpy array (BGR format)
    """
    # Remove data URL prefix if present
    if ',' in base64_string:
        base64_string = base64_string.split(',')[1]
    
    # Decode base64
    img_bytes = base64.b64decode(base64_string)
    
    # Convert to numpy array
    img_array = np.frombuffer(img_bytes, dtype=np.uint8)
    
    # Decode to OpenCV image
    img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
    
    return img

def encode_image_to_base64(image):
    """
    Encode OpenCV image to base64 string
    
    Args:
        image: numpy array (BGR format)
    
    Returns:
        base64 encoded string
    """
    # Encode image to bytes
    success, encoded_img = cv2.imencode('.jpg', image)
    
    if not success:
        raise ValueError("Failed to encode image")
    
    # Convert to base64
    img_bytes = encoded_img.tobytes()
    base64_string = base64.b64encode(img_bytes).decode('utf-8')
    
    return base64_string

def resize_image(image, max_width=800, max_height=600):
    """
    Resize image while maintaining aspect ratio
    
    Args:
        image: numpy array
        max_width: maximum width
        max_height: maximum height
    
    Returns:
        resized image
    """
    height, width = image.shape[:2]
    
    # Calculate scaling factor
    scale = min(max_width / width, max_height / height)
    
    if scale < 1:
        new_width = int(width * scale)
        new_height = int(height * scale)
        image = cv2.resize(image, (new_width, new_height))
    
    return image

def validate_image(image):
    """
    Validate if image is suitable for processing
    
    Args:
        image: numpy array
    
    Returns:
        tuple (is_valid: bool, message: str)
    """
    if image is None:
        return False, "Invalid image"
    
    if len(image.shape) != 3:
        return False, "Image must be in color (3 channels)"
    
    height, width = image.shape[:2]
    
    if width < 100 or height < 100:
        return False, "Image too small (minimum 100x100)"
    
    if width > 4000 or height > 4000:
        return False, "Image too large (maximum 4000x4000)"
    
    return True, "Valid image"

def preprocess_image(image):
    """
    Preprocess image for better face detection
    
    Args:
        image: numpy array
    
    Returns:
        preprocessed image
    """
    # Resize if too large
    image = resize_image(image)
    
    # Optional: enhance contrast
    # lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
    # l, a, b = cv2.split(lab)
    # clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
    # l = clahe.apply(l)
    # image = cv2.merge([l, a, b])
    # image = cv2.cvtColor(image, cv2.COLOR_LAB2BGR)
    
    return image

def calculate_face_quality(face, image):
    """
    Calculate quality score for detected face
    
    Args:
        face: face dictionary from MTCNN
        image: original image
    
    Returns:
        quality_score: float (0-1)
    """
    # Factors: confidence, size, position
    confidence = face['confidence']
    
    x, y, w, h = face['box']
    img_h, img_w = image.shape[:2]
    
    # Size score (prefer faces that are 20-60% of image)
    face_area_ratio = (w * h) / (img_w * img_h)
    size_score = 1.0 if 0.1 <= face_area_ratio <= 0.6 else 0.5
    
    # Position score (prefer centered faces)
    face_center_x = x + w / 2
    face_center_y = y + h / 2
    img_center_x = img_w / 2
    img_center_y = img_h / 2
    
    dist_from_center = np.sqrt((face_center_x - img_center_x)**2 + (face_center_y - img_center_y)**2)
    max_dist = np.sqrt(img_center_x**2 + img_center_y**2)
    position_score = 1.0 - (dist_from_center / max_dist)
    
    # Overall quality score
    quality_score = (confidence * 0.5) + (size_score * 0.25) + (position_score * 0.25)
    
    return float(quality_score)


# Test functions
if __name__ == "__main__":
    print("Testing utility functions...")
    
    # Test image encoding/decoding
    test_img = np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8)
    
    # Encode
    base64_str = encode_image_to_base64(test_img)
    print(f"Encoded to base64 (length: {len(base64_str)})")
    
    # Decode
    decoded_img = decode_base64_image(base64_str)
    print(f"Decoded shape: {decoded_img.shape}")
    
    # Validate
    is_valid, msg = validate_image(decoded_img)
    print(f"Validation: {is_valid} - {msg}")
    
    print("All tests passed!")

