from flask import Flask, render_template, request, jsonify, send_file
from camera_final import CameraCapture
from audio_final import AudioRecorder
from ai_processor import AIProcessor
import os
import threading
import time
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['SECRET_KEY'] = 'classroom-assistant-secret-key-2024'

# Initialize modules
camera = CameraCapture()
audio = AudioRecorder()
ai_processor = AIProcessor()

class ClassroomAssistant:
    def __init__(self):
        self.is_active = False
        self.current_session = None
        self.session_data = {
            'images': [],
            'audio_files': [],
            'notes': '',
            'summary': '',
            'videos': [],
            'status': 'ready',
            'pdf_path': ''
        }
    
    def start_session(self):
        if self.is_active:
            return False
            
        self.is_active = True
        self.current_session = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.session_data = {
            'images': [],
            'audio_files': [],
            'notes': '',
            'summary': '',
            'videos': [],
            'status': 'recording',
            'pdf_path': ''
        }
        
        # Start recording in background
        threading.Thread(target=self._recording_loop, daemon=True).start()
        audio.start_continuous_recording(self.current_session)
        
        logger.info(f"Session started: {self.current_session}")
        return True
    
    def stop_session(self):
        if not self.is_active:
            return False
            
        self.is_active = False
        audio.stop_continuous_recording()
        self.session_data['status'] = 'processing'
        
        # Process collected data
        threading.Thread(target=self._process_session_data, daemon=True).start()
        
        logger.info(f"Session stopped: {self.current_session}")
        return True
    
    def _recording_loop(self):
        """Background thread for capturing images"""
        while self.is_active:
            try:
                image_path = camera.capture_image(self.current_session)
                if image_path:
                    self.session_data['images'].append(image_path)
                time.sleep(15)  # Capture every 15 seconds
            except Exception as e:
                logger.error(f"Capture loop error: {e}")
                time.sleep(5)
    
    def _process_session_data(self):
        """Process collected data using AI"""
        try:
            # Process images to text
            if self.session_data['images']:
                notes = ai_processor.images_to_text(self.session_data['images'])
                self.session_data['notes'] = notes
            
            # Process audio to text
            audio_files = [f for f in os.listdir('recorded_audio') 
                          if f.startswith(self.current_session)]
            if audio_files:
                audio_paths = [os.path.join('recorded_audio', f) for f in audio_files]
                transcript = ai_processor.audio_to_text(audio_paths)
                self.session_data['transcript'] = transcript
            
            # Generate summary
            combined_text = f"{self.session_data.get('notes', '')} {self.session_data.get('transcript', '')}"
            if combined_text.strip():
                summary = ai_processor.generate_summary(combined_text)
                self.session_data['summary'] = summary
                
                # Suggest videos
                videos = ai_processor.suggest_videos(summary)
                self.session_data['videos'] = videos
                
                # Generate PDF
                pdf_path = ai_processor.generate_pdf(
                    self.session_data.get('notes', ''),
                    self.session_data.get('summary', ''),
                    self.current_session
                )
                self.session_data['pdf_path'] = pdf_path
            
            self.session_data['status'] = 'completed'
            logger.info("Session data processing completed")
            
        except Exception as e:
            logger.error(f"Session data processing error: {e}")
            self.session_data['status'] = 'error'

assistant = ClassroomAssistant()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/start_session', methods=['POST'])
def start_session():
    if assistant.start_session():
        return jsonify({'status': 'success', 'message': 'Session started'})
    else:
        return jsonify({'status': 'error', 'message': 'Session already active'})

@app.route('/stop_session', methods=['POST'])
def stop_session():
    if assistant.stop_session():
        return jsonify({'status': 'success', 'message': 'Session stopped'})
    else:
        return jsonify({'status': 'error', 'message': 'No active session'})

@app.route('/get_session_data')
def get_session_data():
    return jsonify(assistant.session_data)

@app.route('/download_pdf')
def download_pdf():
    pdf_path = assistant.session_data.get('pdf_path')
    if pdf_path and os.path.exists(pdf_path):
        return send_file(pdf_path, as_attachment=True)
    return jsonify({'error': 'No PDF available'})

if __name__ == '__main__':
    logger.info("Starting AI Classroom Assistant...")
    app.run(host='0.0.0.0', port=5000, debug=True)