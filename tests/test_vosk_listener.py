from voice.vosk_listener import VoskListener  # type: ignore[import]


def test_vosk_listener_stub_lifecycle():
    cb_called = []

    def on_text(t: str):
        cb_called.append(t)

    listener = VoskListener(model_path=None, on_text=on_text)
    # Should start/stop without raising and not invoke callback in stub mode
    listener.start()
    listener.stop()
    assert cb_called == []
