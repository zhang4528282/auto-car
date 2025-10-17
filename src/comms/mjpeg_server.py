"""Simple MJPEG HTTP server to stream camera frames. For prototypes only."""
from http.server import BaseHTTPRequestHandler, HTTPServer
import cv2


class CamHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.endswith('/mjpeg'):
            self.send_response(200)
            self.send_header('Content-type', 'multipart/x-mixed-replace; boundary=--jpgboundary')
            self.end_headers()
            cap = cv2.VideoCapture(0)
            try:
                while True:
                    ret, frame = cap.read()
                    if not ret:
                        continue
                    ret, jpeg = cv2.imencode('.jpg', frame)
                    self.wfile.write(b"--jpgboundary\r\n")
                    self.send_header('Content-type', 'image/jpeg')
                    self.send_header('Content-length', str(len(jpeg)))
                    self.end_headers()
                    self.wfile.write(jpeg.tobytes())
            except Exception as e:
                print('mjpeg stream ended', e)
            finally:
                cap.release()
        else:
            self.send_response(404)


def run(host='0.0.0.0', port=8080):
    server = HTTPServer((host, port), CamHandler)
    print(f"MJPEG server running on http://{host}:{port}/mjpeg")
    server.serve_forever()
