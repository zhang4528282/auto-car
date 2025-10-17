"""VOSK 监听器桩实现（可选依赖）。

特点：
- 不强制依赖任何音频库或 vosk；若缺失，则作为空实现运行。
- 提供 start/stop 生命周期；内部线程仅空转，绝不会抛错。
- 预留 on_text 回调接口，未来可扩展接入真实识别。
"""

from typing import Callable, Optional
import threading
import time


def _has_vosk() -> bool:
    # 仅作占位：如需启用真实识别，可在运行环境设置 AUTO_CAR_ENABLE_VOSK=1
    import os
    return os.getenv("AUTO_CAR_ENABLE_VOSK") == "1"


class VoskListener:
    def __init__(
        self,
        model_path: Optional[str] = None,
        on_text: Optional[Callable[[str], None]] = None,
    ):
        self.model_path = model_path
        self.on_text = on_text or (lambda _t: None)
        self._running = False
        self._th: Optional[threading.Thread] = None
        self.available = _has_vosk()

    def start(self) -> None:
        if self._running:
            return
        self._running = True
        self._th = threading.Thread(target=self._loop, daemon=True)
        self._th.start()

    def stop(self) -> None:
        self._running = False
        if self._th:
            self._th.join(timeout=1.0)
            self._th = None

    def _loop(self) -> None:
        # 空转循环：未来可在此接入音频采集与 vosk 识别
        while self._running:
            time.sleep(0.25)
