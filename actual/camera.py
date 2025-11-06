import cv2
import numpy as np

class Camera:
    def __init__(self, src=0):
        self.cap = cv2.VideoCapture(src)
        if not self.cap.isOpened():
            print("⚠️ No camera found, using blank frames.")
            self.cap = None

    def get_frame(self):
        if not self.cap:
            frame = np.zeros((480, 640, 3), dtype=np.uint8)
            _, jpeg = cv2.imencode('.jpg', frame)
            return jpeg.tobytes()
        ret, frame = self.cap.read()
        if not ret:
            frame = np.zeros((480, 640, 3), dtype=np.uint8)
        _, jpeg = cv2.imencode('.jpg', frame)
        return jpeg.tobytes()
