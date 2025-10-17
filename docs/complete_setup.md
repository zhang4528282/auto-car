# 完整部署与安装说明（Raspberry Pi 4B）

本文档覆盖从系统准备、依赖安装到运行示例的完整步骤，适用于树莓派 4B（64-bit 系统推荐）。

1. 系统准备

- 下载并刷入 Raspberry Pi OS (64-bit) 或 Raspberry Pi OS Lite。建议使用 Raspberry Pi Imager。
- 在 imager 中启用 SSH、设置 Wi-Fi（可选）并启用摄像头接口（如果使用 CSI 摄像头）。

1. 系统更新与基本工具

```bash
sudo apt update
sudo apt upgrade -y
sudo apt install -y python3-venv python3-pip git ffmpeg libatlas-base-dev
```

1. 克隆仓库并创建虚拟环境

```bash
git clone <your-repo> auto-car
cd auto-car
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

注意：`tflite-runtime` 可能需要根据系统架构选择合适的轮子或使用 `pip install tflite-runtime` 的特定版本。

1. 启用必需接口

- 使用 `raspi-config` 启用 Camera、I2C、SPI（可选）和 SSH：

```bash
sudo raspi-config
# Interfacing Options -> Camera, I2C
```

1. 运行远程控制服务器

```bash
source venv/bin/activate
python -m src.run_remote
```

打开浏览器访问 `http://<PI_IP>:8765` 即可控制（页面会通过 `/ws` 建立 WebSocket）。

1. 运行避障示例

## 1. 系统准备

- 下载并刷入 Raspberry Pi OS (64-bit) 或 Raspberry Pi OS Lite。建议使用 Raspberry Pi Imager。

- 在 imager 中启用 SSH、设置 Wi-Fi（可选）并启用摄像头接口（如果使用 CSI 摄像头）。

## 2. 系统更新与基本工具

```bash
sudo apt update
sudo apt upgrade -y
sudo apt install -y python3-venv python3-pip git ffmpeg libatlas-base-dev
```

## 3. 克隆仓库并创建虚拟环境

```bash
git clone <your-repo> auto-car
cd auto-car
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

注意：`tflite-runtime` 可能需要根据系统架构选择合适的轮子或使用 `pip install tflite-runtime` 的特定版本。

## 4. 启用必需接口

使用 `raspi-config` 启用 Camera、I2C、SPI（可选）和 SSH：

```bash
sudo raspi-config
# Interfacing Options -> Camera, I2C
```

## 5. 运行远程控制服务器

```bash
source venv/bin/activate
python -m src.run_remote
```

打开浏览器访问 `http://<PI_IP>:8765` 即可控制（页面会通过 `/ws` 建立 WebSocket）。

## 6. 运行避障示例

在连接超声与电机并完成接线的前提下：

```bash
source venv/bin/activate
python -m src.run_obstacle
```

## 7. 视频回传（MJPEG 原型）

```bash
source venv/bin/activate
python -m src.comms.mjpeg_server
```

然后在浏览器打开 `http://<PI_IP>:8080/mjpeg` 查看摄像头回传（延迟较高）。

## 8. 调试与日志

当使用 `GPIOMotorController` 时，确保使用 sudo 或把当前用户加入 gpio 组以访问 GPIO：

```bash
sudo usermod -aG gpio $USER
```

如果出现权限问题或模块导入错误，检查虚拟环境与依赖安装日志。

## 9. 后续升级

- 推荐把视频回传升级为 WebRTC（使用 aiortc）获得更低延迟的体验。
- 将视觉识别模型转换为 TensorFlow Lite，并在 `src/perception` 中加载以减少推理延迟。
