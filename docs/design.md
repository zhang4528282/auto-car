# 系统设计说明

## 概述

本项目以树莓派 4B 为主控，分层设计：

- 硬件层：电机、驱动（TB6612/L298N）、传感器（超声、IMU、编码器）、摄像头、麦克风与电源管理。
- 平台抽象层：`src/control`、`src/sensors` 封装 GPIO 与传感器接口，提供统一方法（如 `set_speed`, `get_distance`）。
- 感知层：`src/perception` 负责摄像头读帧、预处理与模型推理（TFLite）。
- 导航/控制层：`src/navigation` 提供 PID、路径跟踪与避障策略。
- 通信层：`src/comms` 提供远控 WebSocket、视频回传（MJPEG / WebRTC）和本地调试接口。

## 数据契约（简要）

- 遥控命令（WebSocket JSON）:

  - move: {"action":"move","dir":"forward|back|left|right","speed":0.0..1.0}
  - stop: {"action":"stop"}

- 摄像头帧：BGR numpy 数组传递给视觉模块，视觉模块输出 steering/error（浮点），导航层消费并调用 `MotorController.set_speed(left, right)`。

## 关键错误模式与恢复

- 硬件断连（摄像头/超声/电源）：记录错误，进入安全停机模式（调用 `MotorController.stop()`），并在日志中写入错误码和建议操作。
- 无法分配 PWM 或 GPIO 权限：在 README 与部署文档中建议把用户加入 gpio 组或使用 sudo 启动。
- 模型加载失败（TFLite）：降级到 stub 或不启用视觉功能。

## 边界条件与测试要点

- 空帧或低光条件：视觉模块应返回“无目标”并触发安全停机或回退到简单避障策略。
- 高速启动/停止：在 motor 控制中添加速率限制（非零跳变限制）避免电机过流。
- 网络断连：WebSocket 客户端断开应触发后端安全停机（可配置）。

## 扩展点

- 将 MJPEG 升级为 WebRTC，以获得更低延迟的视频回传。
- 将视觉模型量化并使用 Coral 或 NPU 提速。
