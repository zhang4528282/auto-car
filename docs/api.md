# API 与消息规范

1. WebSocket 控制（`/ws`）

- 消息格式（JSON）

  - move: {"action":"move","dir":"forward|back|left|right","speed":0.0..1.0}
  - stop: {"action":"stop"}
  - heartbeat: {"type":"heartbeat"}（客户端每 1 秒发送一次）
  - voice: {"type":"voice","text":"前进 60%"}（服务端解析为 move/stop 并执行，响应 {ok, parsed}）

  服务器在接收到 move 命令后，会调用 `MotorController.set_speed(left, right)`，speed 映射为差速控制。
  服务器内建看门狗：若超过 2 秒没有收到任何消息（含心跳），会自动触发 `motor.stop()` 急停。

1. MJPEG 视频流

- 端点：`GET /mjpeg` 返回 multipart/x-mixed-replace 流，浏览器或视频播放器可直接打开。

1. 状态接口

- 端点：`GET /status`
- 响应：

```json
{
  "left": 0.0,
  "right": 0.0,
  "last_hb": 0.0,
  "last_cmd": "ctrl:{...} 或 voice:...",
  "vision": {"name": "label", "score": 0.87} | null,
  "webrtc": {"enabled": true, "port": 8090, "alive": true}
}
```

1. WebRTC 状态接口

- 端点：`GET /webrtc_status`
- 说明：提供 WebRTC 服务是否启用/存活以及可访问 URL，供前端展示“打开预览”链接。
- 响应：

```json
{
  "enabled": true,
  "port": 8090,
  "alive": true,
  "url": "http://<HOST>:8090/"
}
```

1. 运行脚本

- `python -m src.run_remote` 启动遥控 Web 服务
- `python -m src.run_obstacle` 启动避障示例
- `python -m src.run_line_follow` 启动视觉线跟随
- `python -m src.run_system` 启动集成 runner（web + mjpeg + 避障）
