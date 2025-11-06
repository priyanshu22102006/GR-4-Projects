# speech.py
from vosk import Model, KaldiRecognizer
import wave, json, subprocess
import pyttsx3

# Load model once (put model dir next to project)
model = Model("model")  # ensure model folder exists

def stt_from_wav(wav_path):
    wf = wave.open(wav_path, "rb")
    rec = KaldiRecognizer(model, wf.getframerate())
    result_text = ""
    while True:
        data = wf.readframes(4000)
        if len(data) == 0:
            break
        if rec.AcceptWaveform(data):
            res = json.loads(rec.Result())
            result_text += " " + res.get("text", "")
    final = json.loads(rec.FinalResult())
    result_text += " " + final.get("text", "")
    return result_text.strip()

def text_to_speech_file(text, out_path="tts_out.mp3"):
    # Using gTTS (online) is simpler for MP3, but for offline you can use pyttsx3 and save as WAV
    # Here we use pyttsx3 to create WAV
    engine = pyttsx3.init()
    engine.save_to_file(text, out_path)
    engine.runAndWait()
    return out_path

# If planning to use browser playback, return file path and let frontend play it.
