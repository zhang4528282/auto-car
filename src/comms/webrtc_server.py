"""Minimal WebRTC video server prototype using aiortc.

This exposes a POST /offer endpoint that accepts a WebRTC SDP offer (JSON),
creates an answer, and streams frames from the onboard camera (cv2) or a
synthetic source if cv2 is unavailable.

Optional deps: aiortc, aiohttp, opencv-python-headless, numpy
"""
import asyncio
import os
from typing import Optional

try:
    from aiohttp import web
except Exception:  # pragma: no cover - optional dependency
    web = None  # type: ignore

try:  # pragma: no cover - optional dependency
    import cv2
except Exception:  # pragma: no cover - optional dependency
    cv2 = None  # type: ignore

try:  # pragma: no cover - optional dependency
    import numpy as np
except Exception:  # pragma: no cover - optional dependency
    np = None  # type: ignore

try:  # pragma: no cover - optional dependency
    from aiortc import RTCPeerConnection, RTCSessionDescription
    try:
        # Prefer typed configuration if available
        from aiortc import RTCConfiguration, RTCIceServer  # type: ignore
    except Exception:  # older versions may not expose these symbols
        RTCConfiguration = None  # type: ignore
        RTCIceServer = None  # type: ignore
    from aiortc.mediastreams import MediaStreamTrack
    from av import VideoFrame
except Exception:  # pragma: no cover - optional dependency
    RTCPeerConnection = None  # type: ignore
    RTCSessionDescription = None  # type: ignore
    MediaStreamTrack = object  # type: ignore
    VideoFrame = None  # type: ignore


class CameraTrack(MediaStreamTrack):  # type: ignore[misc]
    kind = "video"

    def __init__(self, camera_index: int = 0, fps: int = 15):
        super().__init__()
        self._fps = max(1, int(fps))
        self._interval = 1.0 / self._fps
        self._last_ts: Optional[float] = None
        self._cap = None
        if cv2 is not None:
            try:
                self._cap = cv2.VideoCapture(camera_index)
            except Exception:
                self._cap = None

    async def recv(self):  # type: ignore[override]
        pts, time_base = await self.next_timestamp()
        await asyncio.sleep(self._interval)
        frame = self._read_frame()
        frame.pts = pts
        frame.time_base = time_base
        return frame

    def _read_frame(self):
        if cv2 is not None and self._cap is not None and self._cap.isOpened():
            ok, img = self._cap.read()
            if ok:
                img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                return VideoFrame.from_ndarray(img, format="rgb24")
        # fallback synthetic frame
        if np is not None and VideoFrame is not None:
            img = np.zeros((240, 320, 3), dtype=np.uint8)
            img[:, :, 1] = 128
            return VideoFrame.from_ndarray(img, format="rgb24")
        raise RuntimeError("No video source available")


_CAMERA_INDEX = int(os.getenv("AUTO_CAR_CAMERA_INDEX", "0"))
_CAMERA_FPS = int(os.getenv("AUTO_CAR_CAMERA_FPS", "15"))


def _build_rtc_configuration():
    """Build RTC configuration from environment variables (STUN/TURN).

    ENV:
      - AUTO_CAR_WEBRTC_STUN: comma-separated STUN URLs, e.g. "stun:stun.l.google.com:19302"
      - AUTO_CAR_WEBRTC_TURN: comma-separated TURN URLs, e.g. "turn:turn.example.com:3478"
      - AUTO_CAR_WEBRTC_TURN_USERNAME / AUTO_CAR_WEBRTC_TURN_PASSWORD
    """
    stun_urls = [u.strip() for u in os.getenv("AUTO_CAR_WEBRTC_STUN", "").split(',') if u.strip()]
    turn_urls = [u.strip() for u in os.getenv("AUTO_CAR_WEBRTC_TURN", "").split(',') if u.strip()]
    turn_user = os.getenv("AUTO_CAR_WEBRTC_TURN_USERNAME")
    turn_pass = os.getenv("AUTO_CAR_WEBRTC_TURN_PASSWORD")
    ice_servers = []
    if RTCIceServer is not None:
        for url in stun_urls:
            ice_servers.append(RTCIceServer(urls=url))
        if turn_urls:
            creds = {"username": turn_user or "", "credential": turn_pass or ""}
            for url in turn_urls:
                ice_servers.append(RTCIceServer(urls=url, **creds))
        if RTCConfiguration is not None:
            return RTCConfiguration(iceServers=ice_servers)  # type: ignore[arg-type]
    # Fallback: try dict-based configuration
    if stun_urls or turn_urls:
        servers = []
        for url in stun_urls:
            servers.append({"urls": url})
        if turn_urls:
            servers.append({
                "urls": turn_urls,
                "username": turn_user or "",
                "credential": turn_pass or "",
            })
        return {"iceServers": servers}
    return None


async def offer(request):  # type: ignore[unused-var]
    if web is None or RTCPeerConnection is None or RTCSessionDescription is None:
        return web.json_response({"error": "webrtc dependencies not installed"}, status=500)

    params = await request.json()
    cfg = _build_rtc_configuration()
    try:
        pc = RTCPeerConnection(configuration=cfg) if cfg is not None else RTCPeerConnection()
    except Exception:
        pc = RTCPeerConnection()
    pc.addTrack(CameraTrack(camera_index=_CAMERA_INDEX, fps=_CAMERA_FPS))
    offer = RTCSessionDescription(sdp=params["sdp"], type=params["type"])  # type: ignore[index]
    await pc.setRemoteDescription(offer)
    answer = await pc.createAnswer()
    await pc.setLocalDescription(answer)
    return web.json_response({"sdp": pc.localDescription.sdp, "type": pc.localDescription.type})


def _client_html() -> str:
    # 最小内置客户端：在同源下避免 CORS/证书问题
    return (
        "<!doctype html>\n"
        "<html lang=\"zh-CN\">\n<head>\n<meta charset=\"utf-8\">\n"
        "<title>Auto-Car WebRTC Preview</title>\n"
        "<style>body{font-family:Arial,sans-serif;padding:1rem} video{max-width:95%;background:#000}</style>\n"
        "</head>\n<body>\n<h2>WebRTC 预览（原型）</h2>\n"
        "<p>点击下方按钮发起连接。如果没有摄像头/依赖，将显示合成画面。</p>\n"
        "<button id=\"start\">开始连接</button>\n\n"
        "<div style=\"margin-top:1rem\"><video id=\"v\" playsinline autoplay muted></video></div>\n"
        "<pre id=\"log\" style=\"white-space:pre-wrap;color:#555\"></pre>\n"
        "<script>\nconst log = (m)=>{document.getElementById('log').textContent+=m+'\n'};\n"
        "async function go(){\n"
        "  try{\n"
        "    const pc = new RTCPeerConnection();\n"
        "    pc.ontrack = (ev)=>{ document.getElementById('v').srcObject = ev.streams[0]; };\n"
        "    const offer = await pc.createOffer();\n"
        "    await pc.setLocalDescription(offer);\n"
        "    const resp = await fetch('/offer',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({sdp: offer.sdp, type: offer.type})});\n"
        "    if(!resp.ok){ log('服务器错误: '+resp.status); return;}\n"
        "    const ans = await resp.json();\n"
        "    await pc.setRemoteDescription(new RTCSessionDescription(ans));\n"
        "    log('已连接');\n"
        "  }catch(e){ log('失败: '+e); }\n"
        "}\n"
        "document.getElementById('start').onclick = go;\n"
        "</script>\n"
        "</body>\n</html>\n"
    )


def index(request):  # type: ignore[unused-var]
    if web is None:
        raise RuntimeError("aiohttp not installed")
    return web.Response(text=_client_html(), content_type="text/html")


def run(host: str = "0.0.0.0", port: int = 8080):
    if web is None:
        raise RuntimeError("aiohttp not installed")
    # allow override via env to avoid clash with MJPEG (also default 8080)
    port = int(os.getenv("AUTO_CAR_WEBRTC_PORT", str(port)))
    app = web.Application()
    app.router.add_get("/", index)
    app.router.add_post("/offer", offer)
    web.run_app(app, host=host, port=port)


if __name__ == "__main__":
    run()
