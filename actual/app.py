# app.py
from flask import Flask, render_template, Response, request, jsonify, send_file, send_from_directory, url_for, abort
from flask_socketio import SocketIO, emit
from camera import Camera
import ocr, speech
import io, uuid, os

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')
camera = Camera(src=0)

@app.route('/')
def index():
    return render_template('index.html')

def mjpeg_generator():
    while True:
        frame = camera.get_frame()
        if frame is None: 
            continue
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

@app.route('/video_feed')
def video_feed():
    return Response(mjpeg_generator(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

# OCR endpoint (image via fetch)
@app.route('/api/ocr', methods=['POST'])
def api_ocr():
    file = request.files.get('image')
    if not file:
        return jsonify({'error':'no file'}), 400
    img_bytes = file.read()
    try:
        text = ocr.read_image_bytes(img_bytes)
    except Exception as e:
        return jsonify({'error': 'ocr failed', 'detail': str(e)}), 500
    return jsonify({'text': text})

# Audio upload: STT -> summary -> return text & audio
@app.route('/api/audio', methods=['POST'])
def api_audio():
    file = request.files.get('audio')
    if not file:
        return jsonify({'error':'no audio'}), 400
    filename = f"tmp_{uuid.uuid4().hex}.wav"
    file.save(filename)
    try:
        # Run STT
        text = speech.stt_from_wav(filename)
        # Run summarizer
        summary = speech.summarize_text(text)
        # Create TTS audio file
        out_name = f"{filename}_tts.mp3"
        tts_path = speech.text_to_speech_file(summary, out_path=out_name)
    except Exception as e:
        # cleanup tmp wav if present
        if os.path.exists(filename):
            os.remove(filename)
        return jsonify({'error': 'processing failed', 'detail': str(e)}), 500

    # cleanup tmp wav
    if os.path.exists(filename):
        os.remove(filename)

    # Provide a URL for the browser to fetch the TTS file
    tts_fname = os.path.basename(tts_path)
    tts_url = url_for('serve_tts', fname=tts_fname)

    return jsonify({'text': text, 'summary': summary, 'tts': tts_fname, 'tts_url': tts_url})

# Serve TTS file for browser (safe check)
@app.route('/tts/<path:fname>')
def serve_tts(fname):
    # restrict to current working directory files only
    fpath = os.path.abspath(os.path.join(os.getcwd(), fname))
    cwd = os.path.abspath(os.getcwd())
    if not fpath.startswith(cwd) or not os.path.isfile(fpath):
        abort(404)
    return send_from_directory(cwd, fname, as_attachment=False)

@socketio.on('connect')
def on_connect():
    emit('msg', {'data':'Connected to Pi assistant'})

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)

