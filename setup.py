"""
FaceLock Setup Script
Automates the setup process for the FaceLock system
"""

import os
import sys
import subprocess
import platform

def print_header(text):
    """Print a formatted header"""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60 + "\n")

def check_python_version():
    """Check if Python version is 3.9+"""
    print_header("Checking Python Version")
    
    version = sys.version_info
    print(f"Python version: {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 9):
        print("❌ Error: Python 3.9 or higher is required")
        print("Please upgrade Python and try again")
        sys.exit(1)
    
    print("✅ Python version is compatible")

def install_dependencies():
    """Install Python dependencies"""
    print_header("Installing Dependencies")
    
    requirements_file = os.path.join("backend", "requirements.txt")
    
    if not os.path.exists(requirements_file):
        print(f"❌ Error: {requirements_file} not found")
        sys.exit(1)
    
    print("Installing Python packages...")
    print("This may take several minutes...\n")
    
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", requirements_file
        ])
        print("\n✅ All dependencies installed successfully")
    except subprocess.CalledProcessError:
        print("\n❌ Error: Failed to install dependencies")
        print("Try installing manually: pip install -r backend/requirements.txt")
        sys.exit(1)

def create_directories():
    """Create necessary directories"""
    print_header("Creating Directories")
    
    directories = [
        "uploads",
        "model",
        "static/images",
        "backend"
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✅ Created/verified: {directory}")

def download_landmark_model():
    """Download face landmark model (optional)"""
    print_header("Face Landmark Model (Optional)")
    
    print("The system can work without the face landmark model,")
    print("but liveness detection will be more accurate with it.")
    print("\nDo you want to download the landmark model? (y/n)")
    
    choice = input("> ").strip().lower()
    
    if choice == 'y':
        print("\nDownloading shape_predictor_68_face_landmarks.dat...")
        print("This is a 100MB file and may take a few minutes...\n")
        
        try:
            import urllib.request
            import bz2
            
            url = "http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2"
            local_file = "shape_predictor_68_face_landmarks.dat.bz2"
            output_file = os.path.join("backend", "shape_predictor_68_face_landmarks.dat")
            
            # Download
            urllib.request.urlretrieve(url, local_file)
            print("✅ Download complete")
            
            # Decompress
            print("Decompressing...")
            with bz2.open(local_file, 'rb') as f_in:
                with open(output_file, 'wb') as f_out:
                    f_out.write(f_in.read())
            
            # Clean up
            os.remove(local_file)
            
            print(f"✅ Landmark model saved to {output_file}")
        except Exception as e:
            print(f"⚠ Warning: Could not download model: {e}")
            print("You can download it manually from:")
            print("http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2")
    else:
        print("⏭ Skipping landmark model download")
        print("Basic liveness detection will be used")

def test_imports():
    """Test if all required packages can be imported"""
    print_header("Testing Imports")
    
    packages = [
        ("flask", "Flask"),
        ("cv2", "OpenCV"),
        ("mtcnn", "MTCNN"),
        ("keras_facenet", "FaceNet"),
        ("numpy", "NumPy"),
        ("sklearn", "scikit-learn"),
    ]
    
    all_success = True
    
    for package, name in packages:
        try:
            __import__(package)
            print(f"✅ {name} imported successfully")
        except ImportError:
            print(f"❌ {name} import failed")
            all_success = False
    
    if not all_success:
        print("\n⚠ Some packages failed to import")
        print("Try reinstalling: pip install -r backend/requirements.txt")
    else:
        print("\n✅ All packages imported successfully")

def print_completion():
    """Print completion message"""
    print_header("Setup Complete!")
    
    print("🎉 FaceLock is ready to use!\n")
    print("To start the application:")
    print("  1. cd backend")
    print("  2. python app.py")
    print("  3. Open http://localhost:5000 in your browser\n")
    print("Or simply run:")
    print("  python run.py\n")
    print("For more information, see README.md")
    print("=" * 60 + "\n")

def main():
    """Main setup function"""
    print("\n")
    print("╔═══════════════════════════════════════════════════════╗")
    print("║                                                       ║")
    print("║          🔒 FaceLock Setup Script 🔒                 ║")
    print("║                                                       ║")
    print("╚═══════════════════════════════════════════════════════╝")
    
    try:
        check_python_version()
        create_directories()
        install_dependencies()
        test_imports()
        download_landmark_model()
        print_completion()
    except KeyboardInterrupt:
        print("\n\n❌ Setup cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()

