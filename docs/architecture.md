# 架构概览（简版）

目录结构（src/）：

- control：电机控制抽象与安全包装（`MotorController`、`SafeMotorController`、`GPIOMotorController`）
- sensors：传感器抽象（超声波等），在无硬件时返回安全默认值
- perception：视觉预处理与可选 TFLite 推理（`ImageClassifier`）
- navigation：循迹/避障等纯函数逻辑，便于单元测试
- comms：通信与视频（`web_server` WebSocket/MJPEG 状态上报；`webrtc_server` 原型）
- utils：通用工具（看门狗、速率限制等）
- 运行脚本：`run_remote.py`、`run_obstacle.py`、`run_line_follow.py`、`run_system.py`

可选依赖策略：

- 基础安装仅包含最小运行所需依赖；视觉/硬件/语音/WeRTC 通过 extras 按需安装。
- 运行时按需导入并降级（缺失依赖时不崩溃，关闭相关功能）。

安全性：

- `SafeMotorController` 限速与斜率限制；
- `LinkWatchdog` 失联 2s 自动急停；
- 前端失焦/离开页面时发送 stop。

可观测性：

- `/status` 暴露当前速度、最后心跳、最后命令、视觉 top-1（若可用）。
- Web 前端以 1s 轮询展示，便于调试。

更多安装与可选组件说明见 `docs/optional_deps.md`；硬件接线见 `docs/hardware.md`。
