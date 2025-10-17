"""TensorFlow Lite model loader stub"""
try:
    import tflite_runtime.interpreter as tflite
except Exception:
    tflite = None


class TFLiteModel:
    def __init__(self, model_path: str):
        self.model_path = model_path
        self.interpreter = None
        if tflite:
            try:
                self.interpreter = tflite.Interpreter(model_path)
                self.interpreter.allocate_tensors()
            except Exception:
                self.interpreter = None

    def infer(self, input_data):
        # stub inference
        return []
