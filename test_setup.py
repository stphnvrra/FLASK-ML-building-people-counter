#!/usr/bin/env python3
"""
Test script to verify AI Photo Booth setup
This script checks all dependencies, model files, and basic functionality
"""

import os
import sys
import traceback
from pathlib import Path

def test_imports():
    """Test if all required packages can be imported"""
    print("🔍 Testing Python package imports...")
    
    required_packages = [
        ('cv2', 'OpenCV'),
        ('numpy', 'NumPy'),
        ('mediapipe', 'MediaPipe'),
        ('flask', 'Flask'),
        ('sqlalchemy', 'SQLAlchemy'),
    ]
    
    missing_packages = []
    
    for package, name in required_packages:
        try:
            __import__(package)
            print(f"  ✅ {name} - OK")
        except ImportError as e:
            print(f"  ❌ {name} - MISSING: {e}")
            missing_packages.append(name)
    
    return len(missing_packages) == 0, missing_packages

def test_model_files():
    """Test if required model files exist"""
    print("\n🔍 Testing model files...")
    
    required_files = [
        'MobileNetSSD_deploy.prototxt',
        'MobileNetSSD_deploy.caffemodel'
    ]
    
    missing_files = []
    
    for file_name in required_files:
        if os.path.exists(file_name):
            file_size = os.path.getsize(file_name)
            print(f"  ✅ {file_name} - OK ({file_size:,} bytes)")
        else:
            print(f"  ❌ {file_name} - MISSING")
            missing_files.append(file_name)
    
    return len(missing_files) == 0, missing_files

def test_camera():
    """Test if camera can be accessed"""
    print("\n🔍 Testing camera access...")
    
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            print("  ❌ Camera - Cannot open camera (index 0)")
            return False, "Camera not accessible"
        
        # Try to read a frame
        ret, frame = cap.read()
        if not ret:
            print("  ❌ Camera - Cannot read frames")
            cap.release()
            return False, "Cannot read camera frames"
        
        print(f"  ✅ Camera - OK (Frame size: {frame.shape[1]}x{frame.shape[0]})")
        cap.release()
        return True, None
        
    except Exception as e:
        print(f"  ❌ Camera - Error: {e}")
        return False, str(e)

def test_model_loading():
    """Test if models can be loaded"""
    print("\n🔍 Testing model loading...")
    
    try:
        import cv2
        import mediapipe as mp
        
        # Test MobileNet SSD
        net = cv2.dnn.readNetFromCaffe(
            'MobileNetSSD_deploy.prototxt',
            'MobileNetSSD_deploy.caffemodel'
        )
        print("  ✅ MobileNet SSD - Loaded successfully")
        
        # Test MediaPipe Hands
        hands = mp.solutions.hands.Hands(
            static_image_mode=False,
            max_num_hands=2,
            min_detection_confidence=0.7
        )
        print("  ✅ MediaPipe Hands - Loaded successfully")
        
        return True, None
        
    except Exception as e:
        print(f"  ❌ Model Loading - Error: {e}")
        return False, str(e)

def test_directories():
    """Test if required directories exist or can be created"""
    print("\n🔍 Testing directory structure...")
    
    required_dirs = [
        'templates',
        'static',
        'static/photos'
    ]
    
    for dir_name in required_dirs:
        if os.path.exists(dir_name):
            print(f"  ✅ {dir_name}/ - Exists")
        else:
            try:
                os.makedirs(dir_name, exist_ok=True)
                print(f"  ✅ {dir_name}/ - Created")
            except Exception as e:
                print(f"  ❌ {dir_name}/ - Cannot create: {e}")
                return False, f"Cannot create directory: {dir_name}"
    
    return True, None

def test_database():
    """Test database creation and basic operations"""
    print("\n🔍 Testing database functionality...")
    
    try:
        from flask import Flask
        from flask_sqlalchemy import SQLAlchemy
        from sqlalchemy.orm import DeclarativeBase
        
        # Create test app
        app = Flask(__name__)
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test_photobooth.db'
        app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
        
        class Base(DeclarativeBase):
            pass
        
        db = SQLAlchemy(model_class=Base)
        db.init_app(app)
        
        with app.app_context():
            db.create_all()
            print("  ✅ Database - Created successfully")
        
        # Clean up test database
        if os.path.exists('test_photobooth.db'):
            os.remove('test_photobooth.db')
        
        return True, None
        
    except Exception as e:
        print(f"  ❌ Database - Error: {e}")
        return False, str(e)

def main():
    """Run all tests"""
    print("🚀 AI Photo Booth Setup Test")
    print("=" * 50)
    
    all_tests_passed = True
    issues = []
    
    # Run all tests
    tests = [
        ("Package Imports", test_imports),
        ("Model Files", test_model_files),
        ("Camera Access", test_camera),
        ("Model Loading", test_model_loading),
        ("Directory Structure", test_directories),
        ("Database", test_database),
    ]
    
    for test_name, test_func in tests:
        try:
            success, error = test_func()
            if not success:
                all_tests_passed = False
                if error:
                    issues.append(f"{test_name}: {error}")
        except Exception as e:
            print(f"\n❌ {test_name} - Unexpected error: {e}")
            traceback.print_exc()
            all_tests_passed = False
            issues.append(f"{test_name}: Unexpected error - {e}")
    
    # Summary
    print("\n" + "=" * 50)
    if all_tests_passed:
        print("🎉 All tests passed! Your AI Photo Booth is ready to run.")
        print("\nTo start the application:")
        print("  python app.py")
        print("\nThen open your browser to: http://localhost:5000")
    else:
        print("❌ Some tests failed. Please fix the following issues:")
        for issue in issues:
            print(f"  • {issue}")
        
        print("\n📋 Setup recommendations:")
        print("  1. Install missing packages: pip install -r requirements.txt")
        print("  2. Download model files if missing")
        print("  3. Check camera connections and permissions")
        print("  4. Ensure sufficient disk space and permissions")
    
    return 0 if all_tests_passed else 1

if __name__ == "__main__":
    sys.exit(main()) 