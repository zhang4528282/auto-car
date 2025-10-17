# 硬件清单与接线建议（最小可用版）

推荐硬件：

- 树莓派 4B (4GB) + 官方 5V 3A 电源
- microSD 卡 32GB+ (高速)
- 电机驱动：TB6612FNG 或 L298N（推荐 TB6612）
- DC 减速电机 x2（配编码器可选）
- 超声波测距模块 HC-SR04（可选）
- 路径传感器 / 红外寻迹模块（可选）
- 官方 Raspberry Pi Camera V2 或 USB 摄像头
- 麦克风阵列或 USB 麦克风（用于 VOSK，可选）
- 电池：锂电池组 + UPS HAT（确保 5V 稳定供电）

接线与电源注意事项：确保电机使用单独电源并共地，树莓派的 GPIO 不应直接驱动电机。使用电源管理模块并添加保险丝/限流保护。

## 默认引脚（GPIOMotorController）

`src/control/gpio_motor.py` 中的默认引脚如下（BCM 编号）：

- 左电机：
  - 左 PWM: GPIO 18 (PWMA)
  - 左方向 1: GPIO 23 (AIN1)
  - 左方向 2: GPIO 24 (AIN2)
- 右电机：
  - 右 PWM: GPIO 19 (PWMB)
  - 右方向 1: GPIO 27 (BIN1)
  - 右方向 2: GPIO 22 (BIN2)

可在构造 `GPIOMotorController` 时传入自定义引脚覆盖。

## 典型接线（TB6612 示例）

- 树莓派 5V -> TB6612 VCC（逻辑电压，根据板卡说明书）
- 树莓派 GND -> TB6612 GND（与电机电源地共地）
- 电机电源（例如 7.4V 电池）-> TB6612 VM（电机电源），GND 与树莓派共地
- PWMA/PWMB、AIN1/AIN2、BIN1/BIN2 分别接至上述 GPIO 引脚
- 电机 M1/M2 接至 TB6612 输出端子

注意：不同扩展板丝印可能不同，请以实际板卡丝印与手册为准。

## 超声波测距（可选）

`src/sensors/ultrasonic.py` 支持 gpiozero 的 DistanceSensor（若可用）。默认构造未指定引脚，将作为 stub 返回 1.0 m，方便在无硬件环境下运行与测试。

如需启用实际测距，请提供 `trigger_pin` 与 `echo_pin`：

```python
from sensors.ultrasonic import Ultrasonic
us = Ultrasonic(trigger_pin=17, echo_pin=4)  # 示例引脚
```

## 安全与调试

- 初次通电前请抬起小车底盘，避免误动作造成伤害。
- 推荐先在无载条件下运行 `src/tools/calibrate_motors.py`（如存在）以校准方向与占空比。
- 无心跳看门狗：Web 端 2s 无心跳将自动急停（见 `LinkWatchdog`）。

## 相关模块

- 电机控制：`src/control/gpio_motor.py`、`src/control/safe_motor.py`
- 远程控制：`src/comms/web_server.py`（WebSocket/UI）
- 避障演示：`src/run_obstacle.py`
- 集成演示：`src/run_system.py`

提示：若未安装 `gpiozero` 或非树莓派环境，系统会自动使用 `MotorController` stub 打印指令，便于在 PC 上开发调试。
