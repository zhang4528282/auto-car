# 可选依赖安装指引

本项目将重依赖划分为可选功能组，默认不强制安装。按需选择安装以下 extras。

提示：快速安装与常见问题（FAQ）请查看仓库根目录的 README 顶部章节。

## 参考链接（可选）

- tflite-runtime（PyPI）：[https://pypi.org/project/tflite-runtime/](https://pypi.org/project/tflite-runtime/)
- TensorFlow Lite Python 指南：
  - 英文：[https://www.tensorflow.org/lite/guide/python](https://www.tensorflow.org/lite/guide/python)
  - 中文（可能不是完全同步）：[https://tensorflow.google.cn/lite/guide/python](https://tensorflow.google.cn/lite/guide/python)
- 常用 PyPI 镜像（按需选择）：
  - 清华大学 TUNA：[https://pypi.tuna.tsinghua.edu.cn/](https://pypi.tuna.tsinghua.edu.cn/)
  - 阿里云开发者社区：[https://developer.aliyun.com/mirror/pypi](https://developer.aliyun.com/mirror/pypi)
  - 中国科学技术大学：[https://mirrors.ustc.edu.cn/help/pypi.html](https://mirrors.ustc.edu.cn/help/pypi.html)

## 视觉 (vision)

- 功能：OpenCV 预处理、TFLite 推理（视觉状态上报、线跟随等）
- 依赖：
  - opencv-python-headless
  - tflite-runtime
  - numpy
- 安装：

```bash
pip install .[vision]
```

## 硬件 (hardware)

- 功能：GPIO 电机控制、串口等
- 依赖：
  - gpiozero
  - RPi.GPIO
  - pyserial
- 安装：

```bash
pip install .[hardware]
```

## 语音 (speech)

- 功能：VOSK 语音识别（当前代码默认为稳定桩，启用请设置 AUTO_CAR_ENABLE_VOSK=1）
- 依赖：
  - vosk
  - Linux/macOS 建议 sounddevice；Windows 建议 pyaudio
- 安装：

```bash
# 非 Windows 平台常见：
pip install .[speech]
# Windows 如需 pyaudio，可能需要预编译轮子
```

## WebRTC (webrtc)

- 功能：低延迟媒体通道（原型）
- 依赖：
  - aiohttp
  - aiortc
  - av
- 安装：

```bash
pip install .[webrtc]
```

## 开发 (dev)

- 功能：测试与代码风格检查
- 依赖：
  - pytest
  - flake8
- 安装：

```bash
pip install .[dev]
```

---

提示：

- 树莓派上安装 `tflite-runtime` 时，请选择与 Python/架构匹配的轮子。

## 环境变量与运行提示

- AUTO_CAR_TFLITE_MODEL=/path/to/model.tflite（可选：TFLite 模型路径）
- AUTO_CAR_LABELS=/path/to/labels.txt（可选：标签文件，每行一个类别）
- AUTO_CAR_ENABLE_VOSK=1（可选：启用语音桥与监听桩）

运行集成演示（如依赖可用将自动启用对应功能）：

```bash
python -m src.run_system
```
