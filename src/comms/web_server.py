"""A minimal aiohttp-based web server serving the control UI and websocket endpoint."""
import asyncio
import os
import contextlib
import importlib
import json
import subprocess
import sys
from utils.safety import LinkWatchdog
from control.safe_motor import SafeMotorController
from voice.parser import parse_command


def _get_web():
    try:
        aiohttp = importlib.import_module("aiohttp")
        return aiohttp.web
    except Exception as e:  # pragma: no cover - environment without aiohttp
        raise RuntimeError("aiohttp not installed") from e


async def _watchdog_loop(watchdog: LinkWatchdog):
    while True:
        await asyncio.sleep(0.2)
        watchdog.maybe_fire()


def _process_message(motor, watchdog: LinkWatchdog, data):
    if isinstance(data, dict) and data.get("type") == "heartbeat":
        watchdog.beat()
        try:
            import time
            _STATUS["last_hb"] = time.time()
            _STATUS["last_cmd"] = "heartbeat"
        except Exception:
            pass
        return {"ok": True}
    if isinstance(data, dict) and data.get("type") == "voice":
        watchdog.beat()
        text = str(data.get("text", ""))
        current_speed = getattr(getattr(motor, 'inner', motor), 'last_left', 0.5) or 0.5
        cmd = parse_command(text, current_speed=current_speed)
        if cmd:
            _handle_command(motor, cmd)
            try:
                _STATUS["last_cmd"] = f"voice:{text}"[:64]
            except Exception:
                pass
            return {"ok": True, "parsed": cmd}
        return {"ok": False, "error": "unrecognized voice"}
    watchdog.beat()
    _handle_command(motor, data)
    # update speed snapshot
    try:
        _STATUS["left"] = getattr(motor, 'last_left', 0.0)
        _STATUS["right"] = getattr(motor, 'last_right', 0.0)
        _STATUS["last_cmd"] = f"ctrl:{data}"[:64]
    except Exception:
        pass
    return None


async def _run_ws(ws, motor, watchdog: LinkWatchdog):
    async for msg in ws:
        web = _get_web()
        if msg.type == web.WSMsgType.TEXT:
            try:
                data = json.loads(msg.data)
                print('WS command:', data)
                resp = _process_message(motor, watchdog, data)
                if resp is not None:
                    await ws.send_json(resp)
            except Exception as e:
                print('Invalid message', e)
        elif msg.type == web.WSMsgType.ERROR:
            print('ws connection closed with exception', ws.exception())


async def websocket_handler(request):
    web = _get_web()
    ws = web.WebSocketResponse()
    await ws.prepare(request)

    motor = _create_motor_controller()
    watchdog = LinkWatchdog(timeout_sec=2.0, on_timeout=motor.stop)

    task = asyncio.create_task(_watchdog_loop(watchdog))
    try:
        await _run_ws(ws, motor, watchdog)
    finally:
        task.cancel()
        with contextlib.suppress(asyncio.CancelledError, Exception):
            await task
        motor.stop()

    return ws


def _create_motor_controller():
    try:
        from control.gpio_motor import GPIOMotorController
        m = GPIOMotorController()
        print('Using GPIOMotorController')
        return SafeMotorController(m, max_speed=0.9, max_rate_per_sec=3.0)
    except Exception:
        from control.motor import MotorController
        m = MotorController()
        print('Using MotorController (stub)')
        return SafeMotorController(m, max_speed=0.9, max_rate_per_sec=3.0)


def _handle_command(motor, data: dict):
    action = data.get('action')
    if action == 'move':
        direction = data.get('dir')
        speed = float(data.get('speed', 0.5))
        if direction == 'forward':
            motor.set_speed(speed, speed)
        elif direction == 'back':
            motor.set_speed(-speed, -speed)
        elif direction == 'left':
            motor.set_speed(-speed * 0.5, speed * 0.5)
        elif direction == 'right':
            motor.set_speed(speed * 0.5, -speed * 0.5)
    elif action == 'stop':
        motor.stop()


def index(request):
    web = _get_web()
    here = os.path.dirname(__file__)
    html_path = os.path.abspath(os.path.join(here, '..', '..', 'web', 'index.html'))
    return web.FileResponse(html_path)


_STATUS = {"left": 0.0, "right": 0.0, "last_hb": 0.0, "last_cmd": "", "vision": None}

# Managed WebRTC subprocess (optional). If not None, this server started it.
_WEBRTC_PROC = None


def set_vision_status(name, score):
    try:
        if name is None or score is None:
            _STATUS["vision"] = None
        else:
            _STATUS["vision"] = {"name": str(name), "score": float(score)}
    except Exception:
        pass


async def status_handler(request):
    # Compose WebRTC status inline（非阻塞 await 探测本机端口）
    enabled = os.getenv('AUTO_CAR_ENABLE_WEBRTC') == '1'
    port = int(os.getenv('AUTO_CAR_WEBRTC_PORT', '8090'))
    # 优先依据本服务管理的子进程判断
    alive = False
    global _WEBRTC_PROC
    if _WEBRTC_PROC is not None:
        if _WEBRTC_PROC.poll() is None:
            alive = True
    else:
        alive = await _check_port_open('127.0.0.1', port)
    try:
        host = request.host.split(':')[0]
    except Exception:
        host = 'localhost'
    return _json_response({
        "left": _STATUS["left"],
        "right": _STATUS["right"],
        "last_hb": _STATUS["last_hb"],
        "last_cmd": _STATUS["last_cmd"],
        "vision": _STATUS.get("vision"),
        "webrtc": {
            "enabled": enabled,
            "port": port,
            "alive": bool(alive),
            "url": f"http://{host}:{port}/",
        },
    })


def _python_exe() -> str:
    return sys.executable or "python"


def _spawn_webrtc(port: int) -> subprocess.Popen:
    env = dict(os.environ)
    env["AUTO_CAR_WEBRTC_PORT"] = str(port)
    # 启动 webrtc_server 作为独立子进程，避免阻塞本 aiohttp 事件循环
    return subprocess.Popen([_python_exe(), "-m", "src.comms.webrtc_server"], env=env)


def webrtc_start_handler(request):
    global _WEBRTC_PROC
    port = int(os.getenv('AUTO_CAR_WEBRTC_PORT', '8090'))
    if _WEBRTC_PROC is not None and _WEBRTC_PROC.poll() is None:
        return _json_response({"ok": False, "error": "already-running", "port": port})
    try:
        _WEBRTC_PROC = _spawn_webrtc(port)
        return _json_response({"ok": True, "pid": _WEBRTC_PROC.pid, "port": port})
    except Exception as e:
        return _json_response({"ok": False, "error": str(e)})


def webrtc_stop_handler(request):
    global _WEBRTC_PROC
    if _WEBRTC_PROC is None:
        return _json_response({"ok": False, "error": "not-managed"})
    try:
        if _WEBRTC_PROC.poll() is None:
            _WEBRTC_PROC.terminate()
        _WEBRTC_PROC = None
        return _json_response({"ok": True})
    except Exception as e:
        return _json_response({"ok": False, "error": str(e)})


async def _check_port_open(host: str, port: int) -> bool:
    try:
        _reader, writer = await asyncio.wait_for(asyncio.open_connection(host, port), timeout=0.5)
        try:
            writer.close()
            with contextlib.suppress(Exception):
                await writer.wait_closed()
        except Exception:
            pass
        return True
    except Exception:
        return False


async def webrtc_status_handler(request):
    enabled = os.getenv('AUTO_CAR_ENABLE_WEBRTC') == '1'
    port = int(os.getenv('AUTO_CAR_WEBRTC_PORT', '8090'))
    alive = await _check_port_open('127.0.0.1', port)
    # 依据请求 Host 推断可访问 URL（同网段下更稳定）
    try:
        host = request.host.split(':')[0]
    except Exception:
        host = 'localhost'
    return _json_response({
        "enabled": enabled,
        "port": port,
        "alive": bool(alive),
        "url": f"http://{host}:{port}/",
    })


def _json_response(obj):
    web = _get_web()
    return web.json_response(obj)


def run(host='0.0.0.0', port=8765):
    web = _get_web()
    app = web.Application()
    app.router.add_get('/', index)
    app.router.add_get('/ws', websocket_handler)
    app.router.add_get('/status', status_handler)
    app.router.add_get('/webrtc_status', webrtc_status_handler)
    app.router.add_post('/webrtc/start', webrtc_start_handler)
    app.router.add_post('/webrtc/stop', webrtc_stop_handler)
    web.run_app(app, host=host, port=port)


if __name__ == '__main__':
    run()
