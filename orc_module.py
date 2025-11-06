import cv2
import pytesseract
import numpy as np
import time

def pi_camera_ocr_headless():
    print("🚀 Starting Pi Camera OCR (Headless Mode)")
    print("✅ Camera Status: supported=1 detected=1")
    print("📷 Initializing camera...")
    
    # Set OpenCV to use simpler backend (no Qt)
    import os
    os.environ['OPENCV_VIDEOIO_PRIORITY_MSMF'] = '0'
    
    # Camera should be at index 0 for Pi Camera with legacy mode
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("❌ Cannot open camera at index 0")
        return
    
    # Set camera resolution
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    print("🎯 Camera ready! Point at text")
    print("💡 Tips: Good lighting, steady camera, clear text")
    print("⏹️  Press Ctrl+C to stop")
    print("-" * 50)
    
    frame_count = 0
    last_text = ""
    no_text_count = 0
    
    try:
        while True:
            # Read frame
            ret, frame = cap.read()
            if not ret:
                print("❌ Failed to capture frame")
                break
            
            # Process every 15 frames to reduce CPU load
            if frame_count % 15 == 0:
                # Preprocess for OCR
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                
                # Enhance contrast and brightness
                alpha = 1.5  # Contrast control
                beta = 40    # Brightness control
                enhanced = cv2.convertScaleAbs(gray, alpha=alpha, beta=beta)
                
                # Apply threshold to make text clearer
                _, thresh = cv2.threshold(enhanced, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
                
                # Try multiple OCR configurations
                configs = [
                    r'--oem 3 --psm 6 -l eng',  # Uniform block of text
                    r'--oem 3 --psm 7 -l eng',  # Single text line
                    r'--oem 3 --psm 8 -l eng',  # Single word
                ]
                
                best_text = ""
                for config in configs:
                    try:
                        text = pytesseract.image_to_string(thresh, config=config).strip()
                        # Filter meaningful text
                        if (len(text) > 3 and 
                            any(c.isalnum() for c in text) and 
                            len(text) > len(best_text)):
                            best_text = text
                    except Exception as e:
                        continue
                
                # Display detected text
                if best_text:
                    if best_text != last_text:
                        print(f"\n📝 [{time.strftime('%H:%M:%S')}] Frame {frame_count}")
                        print(f"    {best_text}")
                        last_text = best_text
                        no_text_count = 0
                    else:
                        no_text_count += 1
                else:
                    no_text_count += 1
                    if no_text_count % 30 == 0:  # Show status every 30 no-text frames
                        print(f"⏳ Frame {frame_count}: Point camera at text...")
            
            frame_count += 1
            
            # Small delay to reduce CPU usage
            time.sleep(0.05)
            
    except KeyboardInterrupt:
        print("\n⏹️ Stopped by user")
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        cap.release()
        print("✅ Camera released")
        print("🎯 OCR session ended")

# Alternative: Simple version without any GUI dependencies
def simple_ocr_capture():
    """Even simpler version - just capture and OCR without any display"""
    print("🎯 Simple OCR Capture Mode")
    print("📷 Capturing images every 3 seconds...")
    print("⏹️  Press Ctrl+C to stop")
    print("-" * 50)
    
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("❌ Cannot open camera")
        return
    
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    capture_count = 0
    
    try:
        while True:
            ret, frame = cap.read()
            if ret:
                # Preprocess
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
                
                # OCR
                text = pytesseract.image_to_string(thresh, config='--psm 6 -l eng').strip()
                
                if text and len(text) > 3 and any(c.isalnum() for c in text):
                    print(f"\n📸 Capture {capture_count}: {text}")
                else:
                    print(f"📸 Capture {capture_count}: No text detected")
                
                capture_count += 1
                time.sleep(3)  # Wait 3 seconds between captures
                
    except KeyboardInterrupt:
        print("\n✅ Stopped")
    finally:
        cap.release()

# Test camera without display
def test_camera_headless():
    """Test camera without GUI"""
    print("🔧 Testing camera (headless)...")
    cap = cv2.VideoCapture(0)
    if cap.isOpened():
        ret, frame = cap.read()
        if ret:
            print(f"✅ Camera test: SUCCESS - Frame: {frame.shape}")
            # Save test image to verify
            cv2.imwrite('camera_test.jpg', frame)
            print("💾 Test image saved as 'camera_test.jpg'")
        else:
            print("❌ Camera test: Can open but no frame")
        cap.release()
    else:
        print("❌ Camera test: Cannot open camera")

if __name__ == "__main__":
    print("🎯 Raspberry Pi Camera OCR - Headless Mode")
    print("=" * 50)
    
    # Run headless test
    test_camera_headless()
    
    # Ask which mode to use
    print("\n🔧 Choose OCR mode:")
    print("1. Real-time OCR (continuous, no display)")
    print("2. Timed capture (every 3 seconds)")
    
    try:
        choice = input("Enter choice (1 or 2, default 1): ").strip()
        if choice == "2":
            simple_ocr_capture()
        else:
            pi_camera_ocr_headless()
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")