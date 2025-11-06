# from vosk import Model, KaldiRecognizer
# import sounddevice as sd, queue, json, pyttsx3

# model = Model("model")
# rec = KaldiRecognizer(model, 16000)
# q = queue.Queue()

# def callback(indata, frames, time, status):
#     q.put(bytes(indata))

# def speak(text):
#     e = pyttsx3.init()
#     e.say(text)
#     e.runAndWait()

# with sd.RawInputStream(samplerate=16000, blocksize=8000, dtype='int16', channels=1, callback=callback):
#     print("🎤 Speak now (say 'exit' to stop)...")
#     while True:
#         data = q.get()
#         if rec.AcceptWaveform(data):
#             result = json.loads(rec.Result())["text"]
#             if result:
#                 print("📝 You said:", result)
#                 if "exit" in result.lower(): break
#                 speak("You said " + result)




from vosk import Model, KaldiRecognizer
import wave, json

# Load your model
model_path = "model"
wf = wave.open("test.wav", "rb")

# Verify the audio format
if wf.getnchannels() != 1 or wf.getsampwidth() != 2 or wf.getframerate() not in [8000, 16000]:
    raise ValueError("Audio file must be WAV mono PCM 16-bit at 8kHz or 16kHz")

rec = KaldiRecognizer(Model(model_path), wf.getframerate())

# Process the file
while True:
    data = wf.readframes(4000)
    if len(data) == 0:
        break
    if rec.AcceptWaveform(data):
        print(rec.Result())

print(json.loads(rec.FinalResult())["text"])
