import os
import subprocess
from datetime import datetime
import logging
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CameraCapture:
    def __init__(self):
        self.output_dir = 'captured_images'
        os.makedirs(self.output_dir, exist_ok=True)
        self.camera_available = self._check_camera()
        
    def _check_camera(self):
        """Check if camera is available"""
        try:
            result = subprocess.run(['which', 'libcamera-still'], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                logger.info("✅ Camera system available")
                return True
            else:
                logger.warning("⚠️ Camera not available, using simulation mode")
                return False
        except Exception as e:
            logger.error(f"Camera check failed: {e}")
            return False
    
    def capture_image(self, session_id):
        """Capture image using libcamera-still or create simulation"""
        try:
            timestamp = datetime.now().strftime("%H%M%S")
            
            if self.camera_available:
                return self._capture_with_libcamera(session_id, timestamp)
            else:
                return self._create_simulated_image(session_id, timestamp)
                
        except Exception as e:
            logger.error(f"Image capture error: {e}")
            return self._create_simulated_image(session_id, timestamp)
    
    def _capture_with_libcamera(self, session_id, timestamp):
        """Capture image using libcamera-still"""
        try:
            filename = f"{session_id}_{timestamp}.jpg"
            filepath = os.path.join(self.output_dir, filename)
            
            command = [
                'libcamera-still',
                '-o', filepath,
                '--width', '1640',
                '--height', '1232',
                '--timeout', '1000',
                '--nopreview',
                '--quality', '90'
            ]
            
            logger.info(f"Capturing image: {filename}")
            result = subprocess.run(command, capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0 and os.path.exists(filepath):
                logger.info(f"Image captured: {filename}")
                return filepath
            else:
                logger.error("libcamera-still failed")
                return self._create_simulated_image(session_id, timestamp)
                
        except Exception as e:
            logger.error(f"libcamera error: {e}")
            return self._create_simulated_image(session_id, timestamp)
    
    def _create_simulated_image(self, session_id, timestamp):
        """Create a simulated image file"""
        filename = f"{session_id}_{timestamp}.txt"
        filepath = os.path.join(self.output_dir, filename)
        
        content = f"""CLASSROOM BOARD SIMULATION
Session: {session_id}
Time: {timestamp}

MATHEMATICS CONTENT:

1. Quadratic Equations:
   ax² + bx + c = 0
   Solution: x = [-b ± √(b² - 4ac)] / 2a

2. Example: 2x² - 4x - 6 = 0
   Solution: x = 3, x = -1

3. Geometry Formulas:
   Circle Area = πr²
   Circle Circumference = 2πr

4. Physics:
   Newton's Laws:
   - F = ma
   - Action = Reaction

This is simulated board content.
Real camera would capture actual classroom board.
"""
        with open(filepath, 'w') as f:
            f.write(content)
        
        logger.info(f"Simulated image: {filename}")
        return filepath