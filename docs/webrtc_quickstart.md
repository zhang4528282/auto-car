# WebRTC 一步到位使用指南（原型）

本指南帮助你在浏览器中以尽可能低的延迟预览树莓派摄像头视频（或合成画面），无需额外前端工程，直接打开内置页面即可。

## 1. 安装依赖（可选功能 webrtc 组）

```bash
pip install .[webrtc]
# 建议同时安装 vision 组以使用 opencv-python-headless（如果要真实摄像头）：
pip install .[vision]
```

说明：如果没有安装或无法使用摄像头，服务器会自动回退输出一张合成画面，便于验证通路。

## 2. 启动 WebRTC 服务

```bash
# 默认监听 0.0.0.0:8080，可通过环境变量覆盖端口
# Windows PowerShell 示例：$env:AUTO_CAR_WEBRTC_PORT=8090; python -m src.comms.webrtc_server
# Linux/macOS 示例：AUTO_CAR_WEBRTC_PORT=8090 python -m src.comms.webrtc_server
python -m src.comms.webrtc_server
```

可用环境变量：

- AUTO_CAR_WEBRTC_PORT：服务端口，默认 8080（可与 MJPEG 避免冲突）
- AUTO_CAR_CAMERA_INDEX：摄像头索引，默认 0
- AUTO_CAR_CAMERA_FPS：帧率，默认 15

## 3. 打开内置演示页面

在浏览器访问：

```text
http://<PI_IP>:<PORT>/
```

点击“开始连接”按钮，若依赖满足且摄像头可用，将在页面中自动播放视频流；否则会显示合成绿色画面（验证链路）。

## 4. 与遥控/状态页面一起使用

- WebSocket 遥控服务默认运行在 `python -m src.comms.web_server`（端口 8765，见 README）。
- 你可以同时运行 `run_system.py`（集成演示），再单独启动 WebRTC 服务到另一个端口，以获得：
  - 遥控 + 状态（8765）
  - MJPEG 预览（8080，或 run_system 启动的 MJPEG）
  - WebRTC 预览（例如 8090）

或者，你也可以直接把 WebRTC 作为可选线程集成进 `run_system.py`：

```bash
# Windows PowerShell
$env:AUTO_CAR_ENABLE_WEBRTC=1; python -m src.run_system

# Linux/macOS
AUTO_CAR_ENABLE_WEBRTC=1 python -m src.run_system
```

这会在启动 Web/MJPEG/避障/视觉演示/语音桥的同时，也启动一个 WebRTC 服务（默认端口 8090，可由 AUTO_CAR_WEBRTC_PORT 覆盖）。

## 5. NAT 穿越：配置 STUN/TURN（可选）

### STUN/TURN config

当浏览器与树莓派不在同一局域网，或存在复杂 NAT/防火墙时，你可能需要为 WebRTC 配置 ICE 服务器（STUN/TURN）以提升连通性。

本项目的服务端支持通过环境变量注入 ICE 配置：

- AUTO_CAR_WEBRTC_STUN：逗号分隔的 STUN URL 列表，例如：
  - `stun:stun.l.google.com:19302`
- AUTO_CAR_WEBRTC_TURN：逗号分隔的 TURN URL 列表，例如：
  - `turn:turn.example.com:3478?transport=udp`
  - 使用 TLS 时：`turns:turn.example.com:5349`
- AUTO_CAR_WEBRTC_TURN_USERNAME：TURN 用户名
- AUTO_CAR_WEBRTC_TURN_PASSWORD：TURN 密码

示例 1：仅使用 Google 公共 STUN（便于获取公网候选，但不提供中继）

```bash
export AUTO_CAR_WEBRTC_STUN=stun:stun.l.google.com:19302
python -m src.comms.webrtc_server
```

示例 2：使用自建或云厂商 TURN（推荐 UDP 3478，或 TLS 5349）

```bash
export AUTO_CAR_WEBRTC_TURN=turn:turn.example.com:3478
export AUTO_CAR_WEBRTC_TURN_USERNAME=demo
export AUTO_CAR_WEBRTC_TURN_PASSWORD=demo-secret
python -m src.comms.webrtc_server
```

PowerShell（可选）写法参考：

```powershell
$env:AUTO_CAR_WEBRTC_STUN = "stun:stun.l.google.com:19302"
$env:AUTO_CAR_WEBRTC_TURN = "turn:turn.example.com:3478"
$env:AUTO_CAR_WEBRTC_TURN_USERNAME = "demo"
$env:AUTO_CAR_WEBRTC_TURN_PASSWORD = "demo-secret"
python -m src.comms.webrtc_server
```

重要说明与建议：

- 仅服务端设置 TURN 也常能打通（浏览器可与 TURN 服务器建立外向连接），但在部分极端网络下，浏览器端同样配置 ICE 服务器会更稳。当前内置页面未注入浏览器侧 ICE 列表，如需更强鲁棒性可自行修改客户端或在同网段内访问。
- TURN 凭据属于敏感信息，避免写入仓库或日志；生产建议使用临时凭据（如基于时间戳的长效/短效凭据）。
- UDP 一般延迟更低；若网络仅允许 TCP/443，可考虑 `turns:`（TLS 5349）或供应商提供的 443 端口中继。
- 若你使用 coturn，自查监听端口（3478/5349）、认证方式（long-term）、防火墙与安全组放通。

当你通过 `AUTO_CAR_ENABLE_WEBRTC=1 python -m src.run_system` 集成运行时，上述环境变量同样生效。

## 6. 常见问题

- ImportError: aiortc/av/aiohttp 未找到
  - 请确认已执行 `pip install .[webrtc]`。
- 浏览器无法播放
  - 优先使用最新版 Chrome/Edge；若内置页面可显示合成画面但不显示摄像头，检查摄像头权限与 `AUTO_CAR_CAMERA_INDEX`。
- 端口冲突
  - 设置 `AUTO_CAR_WEBRTC_PORT` 为未占用端口，例如 8090。

> 注意：本实现为原型，用于演示与验证低延迟通路。生产场景建议在信令、权限、网络环境（NAT/ICE/STUN/TURN）等方面做进一步完善。
