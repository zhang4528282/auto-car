"""Camera capture wrapper (stub for Raspberry Pi camera or USB webcam)"""
import cv2


class Camera:
    def __init__(self, src: int = 0):
        self.src = src
        self.cap = None

    def start(self):
        self.cap = cv2.VideoCapture(self.src)

    def read(self):
        if self.cap is None:
            self.start()
        ret, frame = self.cap.read()
        return ret, frame

    def stop(self):
        if self.cap:
            self.cap.release()
