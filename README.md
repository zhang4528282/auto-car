# Auto-Car (Raspberry Pi 4B) — 智能小车项目

> 快速安装与常见问题（FAQ）

- 推荐环境：Raspberry Pi OS 64-bit + Python 3.9/3.10（兼容 3.12，建议使用虚拟环境）。
- 基础依赖：本仓库默认仅安装最小依赖（numpy/aiohttp/websockets）。按需安装可选特性请参考 `docs/optional_deps.md`。
- 安装步骤（最小运行）：

```bash
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
pip install -e .
```

- 视觉相关（tflite-runtime 安装提示）：

  - 在树莓派上，建议安装与架构/版本匹配的 TFLite 轮子（例如 arm64/aarch64）。如果通过 `pip install tflite-runtime` 遇到不可用或速率慢，可以在官方发布页或镜像找到与 Python 版本匹配的 `.whl` 文件，然后使用 `pip install <whl路径>` 安装。
  - 常见问题：找不到 TFLite 解释器/错误的 ABI。解决：确认 Python 主次版本匹配（如 3.10.x 对应的轮子）。

- 音频相关（pyaudio/sounddevice 提示）：

  - Linux/macOS 推荐 `sounddevice`；Windows 常用 `pyaudio`。如果 `pyaudio` 源码构建失败，可优先尝试安装预编译轮子（例如官网下载的 `.whl`）。
  - 若设备上无物理麦克风或驱动，语音监听器默认作为“桩”实现，不会报错；启用真实监听请设置 `AUTO_CAR_ENABLE_VOSK=1` 并按 `docs/optional_deps.md` 安装 `speech` 组。

- 运行/排错小贴士：
  - 无 GPU/显示环境推荐使用 `opencv-python-headless`。
  - 如遇到可选依赖缺失导致功能不可用，系统会自动降级；可先确认日志输出，然后按需安装对应 extras。
  - 常用环境变量：
    - `AUTO_CAR_TFLITE_MODEL=/path/to/model.tflite`
    - `AUTO_CAR_LABELS=/path/to/labels.txt`
    - `AUTO_CAR_ENABLE_VOSK=1`
  - `AUTO_CAR_ENABLE_WEBRTC=1`（将 WebRTC 作为可选线程集成到 run_system）
    - `AUTO_CAR_WS_HOST`/`AUTO_CAR_WS_PORT`（语音桥接的 WS 目标）

项目目标：在树莓派 4B (4GB) 上实现遥控、自动避障、沿固定路径行驶、图像识别、语音控制与实时视频回传。

目录结构与快速开始见下文。

## 快速开始

1. 在树莓派上刷入 Raspberry Pi OS (64-bit) 最新镜像，启用 SSH 和摄像头接口。
2. 安装 Python 3.9+（Raspberry Pi OS 自带）。
3. 克隆此仓库到 `/home/pi/auto-car` 或复制文件。
4. 在虚拟环境中安装依赖：

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

1. 参考 `docs/hardware.md` 完成接线，再运行示例脚本：

```bash
# 启动遥控 Web 服务（含 WebSocket 与 /status）
python -m src.comms.web_server

# 或启动集成演示（Web + MJPEG + 避障 + 视觉演示/语音桥，如可用）
python -m src.run_system
```

提示：

- 心跳与失联急停：前端每秒发送 heartbeat，服务端 2 秒无心跳自动刹车。
- WebRTC 快捷入口：状态面板会显示 WebRTC 就绪情况，并提供“打开预览”链接。

### 远程控制（Web UI）

启动远控服务器后，打开浏览器访问 `http://<PI_IP>:8765`。页面提供方向按钮、速度滑块、键盘控制（方向键/空格急停）与“紧急停止”按钮，并展示状态面板（左右轮输出、最近心跳与最近命令）。页面会与服务器建立 WebSocket 连接并发送 JSON 命令：

- move: {action:'move', dir:'forward'|'back'|'left'|'right', speed:0.0..1.0}
- stop: {action:'stop'}

如果树莓派上已安装 `gpiozero`，后端会尝试直接使用 `GPIOMotorController` 否则回退到 stub（打印命令）。

## 主要模块

- `src/control`：电机与底盘控制抽象。
- `src/sensors`：超声、编码器、IMU、摄像头接口。
- `src/perception`：图像处理与模型推理。
- `src/navigation`：路径跟踪与避障逻辑。
- `src/comms`：遥控与视频流（WebSocket/WebRTC/MQTT）。
- `src/utils`：通用工具与配置。
- `src/run_line_follow.py`：摄像头视觉线跟随示例（需要 OpenCV）。
- `src/run_system.py`：启动 web/mjpeg/避障的集成 runner（用于测试）。

### 视觉线跟随与识别演示

依赖：`opencv-python-headless`（线跟随、预处理），`tflite-runtime`（可选，用于推理）。

- 线跟随运行：

```bash
python -m src.run_line_follow --camera 0 --roi 0.5 --kp 0.6 --ki 0.0 --kd 0.02 --base 0.4 --dt 0.1
```

- 系统演示：

```bash
python -m src.run_system
```

系统演示会尝试同时启动 Web 控制、MJPEG 以及一个最小视觉线程（若依赖不可用会跳过）。

视觉识别（可选）：

- 通过环境变量配置 TFLite 模型与标签文件：
  - `AUTO_CAR_TFLITE_MODEL` 指向 `.tflite` 模型路径
  - `AUTO_CAR_LABELS` 指向按行列出类别名称的文本文件
- 运行后，前端“状态”面板会显示当前帧的 Top-1 预测与置信度（若可用）。

语音监听（桩实现，可选）：

- 模块 `src/voice/vosk_listener.py` 提供一个稳定的 start/stop 桩，默认不启用真实识别。
- 如需在设备上尝试启用，可设置 `AUTO_CAR_ENABLE_VOSK=1` 并在环境中安装 vosk 及音频依赖（未在 CI 中强制）。

更多细节见 `docs/` 文件夹。

可选依赖与安装指引请参见：`docs/optional_deps.md`（按需安装 vision/hardware/speech/webrtc/dev 组）。

更多：WebRTC 一步到位预览请见 `docs/webrtc_quickstart.md`（内置演示页面，零前端配置）。

提示：需要穿越 NAT 吗？请直接跳转到 STUN/TURN 配置小节：`docs/webrtc_quickstart.md#stunturn-config`。
