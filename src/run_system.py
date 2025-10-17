"""Launch web, mjpeg and obstacle modules together for integration testing."""
import threading
import time
import os
import json
import asyncio


def _run_web():
    try:
        from comms.web_server import run as run_web
        run_web()
    except Exception as e:
        print('Failed to start web server', e)


def _run_mjpeg():
    try:
        from comms.mjpeg_server import run as run_mjpeg
        run_mjpeg()
    except Exception as e:
        print('Failed to start mjpeg', e)


def _run_obstacle():
    try:
        from run_obstacle import main as run_ob
        run_ob()
    except Exception as e:
        print('Failed to start obstacle runner', e)


def _run_webrtc():
    """Optional WebRTC video server (prototype).

    Opt-in via AUTO_CAR_ENABLE_WEBRTC=1 and requires .[webrtc] extras.
    Default port 8090 (can override with AUTO_CAR_WEBRTC_PORT).
    """
    if os.getenv('AUTO_CAR_ENABLE_WEBRTC') != '1':
        return
    try:
        from comms.webrtc_server import run as run_webrtc
        run_webrtc(host='0.0.0.0', port=8090)
    except Exception as e:
        print('Failed to start webrtc', e)


def _run_vision_demo():
    """Optional tiny vision demo: read frames and run classifier (if model provided).

    This is kept minimal to avoid heavy deps; it will no-op if OpenCV/TFLite are absent.
    """
    try:
        import time as _t
        import importlib
        vision = importlib.import_module('perception.vision')
        camera_mod = importlib.import_module('perception.camera')
        # import set_vision_status lazily from web server to avoid hard coupling
        try:
            from comms.web_server import set_vision_status  # type: ignore
        except Exception:
            def set_vision_status(*_args, **_kwargs):
                return None
        cam = camera_mod.Camera(src=0)
        # Environment-configurable model/labels
        model_path = os.getenv('AUTO_CAR_TFLITE_MODEL') or None
        labels_path = os.getenv('AUTO_CAR_LABELS') or None
        clf = vision.ImageClassifier(model_path=model_path, labels_path=labels_path)
        cam.start()
        for _ in range(1000):
            ret, frame = cam.read()
            if not ret:
                _t.sleep(0.05)
                continue
            preds_l = clf.predict_labeled(frame, topk=1)
            if preds_l:
                name, score = preds_l[0]
                print('vision top1:', name, f"{score:.3f}")
                set_vision_status(name, float(score))
            else:
                set_vision_status(None, None)
            _t.sleep(0.1)
        cam.stop()
    except Exception as e:
        print('Vision demo not running:', e)


def _voice_enabled():
    return os.getenv('AUTO_CAR_ENABLE_VOSK') == '1'


def _make_vosk_listener(queue_append):
    try:
        from voice.vosk_listener import VoskListener  # type: ignore
    except Exception:
        print('Voice bridge disabled: vosk listener not available')
        return None

    def on_text(t: str):
        t = (t or '').strip()
        if t:
            queue_append(t)

    listener = VoskListener(model_path=None, on_text=on_text)
    return listener


def _import_websockets_module():
    try:
        import importlib
        return importlib.import_module('websockets')
    except Exception:
        print('Voice bridge disabled: websockets not installed')
        return None


async def _voice_sender_loop(ws_mod, queue):
    host = os.getenv('AUTO_CAR_WS_HOST', '127.0.0.1')
    port = int(os.getenv('AUTO_CAR_WS_PORT', '8765'))
    uri = f"ws://{host}:{port}/ws"
    while True:
        try:
            async with ws_mod.connect(uri) as ws:  # type: ignore[attr-defined]
                while True:
                    if not queue:
                        await asyncio.sleep(0.2)
                        continue
                    text = queue.pop(0)
                    payload = json.dumps({"type": "voice", "text": text})
                    await ws.send(payload)
        except Exception:
            await asyncio.sleep(1.0)


def _run_voice_bridge():
    """Optional: bridge VoskListener -> WebSocket voice messages to the local server.

    Opt-in via AUTO_CAR_ENABLE_VOSK=1. Gracefully no-op if deps are missing.
    """
    if not _voice_enabled():
        return
    q = []  # simple in-memory queue

    def q_append(t: str):
        q.append(t)
        if len(q) > 8:
            del q[:len(q) - 8]

    listener = _make_vosk_listener(q_append)
    if listener is None:
        return
    ws_mod = _import_websockets_module()
    if ws_mod is None:
        return
    listener.start()
    try:
        asyncio.run(_voice_sender_loop(ws_mod, q))
    except Exception as e:
        print('Voice bridge not running:', e)


def main():
    threads = []
    for fn in (_run_web, _run_mjpeg, _run_obstacle, _run_webrtc, _run_vision_demo, _run_voice_bridge):
        t = threading.Thread(target=fn, daemon=True)
        t.start()
        threads.append(t)
        time.sleep(0.5)

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print('Shutting down')


if __name__ == '__main__':
    main()
