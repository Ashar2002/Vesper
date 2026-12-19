"""Offline worker using the optional Kokoro Python environment."""

from base64 import b64encode
from contextlib import redirect_stdout
from io import BytesIO
import json
import sys
import wave

import numpy as np
import onnxruntime as ort
from kokoro_onnx import Kokoro


class SpeedInput:
    """Match the published INT8 model's declared float speed input."""

    def __init__(self, session):
        self.session = session
        self.float_speed = any(
            item.name == "speed" and item.type == "tensor(float)" for item in session.get_inputs()
        )

    def get_inputs(self):
        return self.session.get_inputs()

    def run(self, names, inputs):
        if self.float_speed:
            inputs = {**inputs, "speed": np.asarray(inputs["speed"], dtype=np.float32)}
        return self.session.run(names, inputs)


def synthesize(voice: Kokoro, settings: dict) -> bytes:
    samples, rate = voice.create(
        settings["text"], voice=settings["voice"], speed=settings["rate"], lang=settings["language"],
    )
    pcm = (np.clip(samples, -1, 1) * 32767).astype("<i2")
    buffer = BytesIO()
    with wave.open(buffer, "wb") as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(rate)
        output.writeframes(pcm.tobytes())
    return buffer.getvalue()


def main() -> None:
    replies = sys.stdout.buffer
    with redirect_stdout(sys.stderr):
        options = ort.SessionOptions()
        options.intra_op_num_threads = 4
        options.add_session_config_entry("session.intra_op.allow_spinning", "0")
        session = ort.InferenceSession(
            "models/kokoro-v1.0.int8.onnx", sess_options=options, providers=["CPUExecutionProvider"]
        )
        voice = Kokoro.from_session(session, "models/voices-v1.0.bin")
        voice.sess = SpeedInput(voice.sess)
        for request in sys.stdin.buffer:
            try:
                reply = b64encode(synthesize(voice, json.loads(request)))
            except Exception as exc:
                print(f"Kokoro synthesis failed: {exc}", file=sys.stderr)
                reply = b""
            replies.write(reply + b"\n")
            replies.flush()


if __name__ == "__main__":
    main()
