import os
import subprocess
from datetime import datetime
import logging
import threading
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AudioRecorder:
    def __init__(self):
        self.output_dir = 'recorded_audio'
        self.is_recording = False
        os.makedirs(self.output_dir, exist_ok=True)
        self.audio_available = self._check_audio()
    
    def _check_audio(self):
        """Check if audio recording is available"""
        try:
            result = subprocess.run(['which', 'arecord'], capture_output=True, text=True)
            return result.returncode == 0
        except:
            return False
    
    def record_chunk(self, session_id, duration=10):
        """Record audio chunk"""
        try:
            timestamp = datetime.now().strftime("%H%M%S")
            
            if self.audio_available:
                return self._record_with_arecord(session_id, timestamp, duration)
            else:
                return self._create_simulated_audio(session_id, timestamp)
                
        except Exception as e:
            logger.error(f"Audio recording error: {e}")
            return self._create_simulated_audio(session_id, timestamp)
    
    def _record_with_arecord(self, session_id, timestamp, duration):
        """Record audio using arecord"""
        try:
            filename = f"{session_id}_{timestamp}.wav"
            filepath = os.path.join(self.output_dir, filename)
            
            command = [
                'arecord',
                '--format', 'S16_LE',
                '--rate', '16000',
                '--channels', '1',
                '--duration', str(duration),
                filepath
            ]
            
            logger.info(f"Recording audio: {filename}")
            result = subprocess.run(command, capture_output=True, text=True, timeout=duration+5)
            
            if result.returncode == 0 and os.path.exists(filepath):
                logger.info(f"Audio recorded: {filename}")
                return filepath
            else:
                logger.error("Audio recording failed")
                return self._create_simulated_audio(session_id, timestamp)
                
        except Exception as e:
            logger.error(f"arecord error: {e}")
            return self._create_simulated_audio(session_id, timestamp)
    
    def _create_simulated_audio(self, session_id, timestamp):
        """Create simulated audio file"""
        filename = f"{session_id}_{timestamp}.txt"
        filepath = os.path.join(self.output_dir, filename)
        
        content = f"""AUDIO RECORDING SIMULATION
Session: {session_id}
Time: {timestamp}

TRANSCRIPT SIMULATION:
"Good morning class. Today we're learning about quadratic equations.
The standard form is ax squared plus bx plus c equals zero.
Remember the quadratic formula: x equals negative b plus or minus
the square root of b squared minus 4ac, all over 2a.
Let's practice with some examples..."

This is simulated audio content.
"""
        with open(filepath, 'w') as f:
            f.write(content)
        
        logger.info(f"Simulated audio: {filename}")
        return filepath
    
    def start_continuous_recording(self, session_id):
        """Start background recording"""
        self.is_recording = True
        self.session_id = session_id
        
        def record_loop():
            while self.is_recording:
                self.record_chunk(self.session_id, duration=10)
                time.sleep(5)
        
        self.recording_thread = threading.Thread(target=record_loop, daemon=True)
        self.recording_thread.start()
        logger.info("Continuous audio recording started")
    
    def stop_continuous_recording(self):
        """Stop background recording"""
        self.is_recording = False
        logger.info("Continuous audio recording stopped")