"""
FaceLock Quick Start Script
Runs the FaceLock application
"""

import os
import sys
import subprocess

def main():
    print("\n" + "=" * 60)
    print("  🔒 Starting FaceLock System...")
    print("=" * 60 + "\n")
    
    # Change to backend directory
    backend_dir = os.path.join(os.path.dirname(__file__), "backend")
    
    if not os.path.exists(backend_dir):
        print("❌ Error: backend directory not found")
        print("Are you in the correct directory?")
        sys.exit(1)
    
    app_file = os.path.join(backend_dir, "app.py")
    
    if not os.path.exists(app_file):
        print("❌ Error: app.py not found in backend directory")
        sys.exit(1)
    
    try:
        # Run the Flask application
        subprocess.run([sys.executable, app_file], cwd=backend_dir)
    except KeyboardInterrupt:
        print("\n\n👋 FaceLock stopped")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()

