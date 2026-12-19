"""Keep the local Phonon checkpoint loaded for Vesper speech requests."""

from base64 import b64encode
from contextlib import redirect_stdout
from io import BytesIO
import json
from pathlib import Path
import sys
import wave

import numpy as np
import ptts


def main() -> None:
    replies = sys.stdout.buffer
    with redirect_stdout(sys.stderr):
        ptts.set_num_threads(4)
        model = ptts.TTS(str(Path("model").resolve()), lang="en", quant="q8")
        for file in Path("voices").glob("*.safetensors"):
            model.add_voice(file.stem, str(file.resolve()))

        for request in sys.stdin.buffer:
            try:
                settings = json.loads(request)
                pcm = model.synth(
                    settings["text"],
                    voice=settings["voice"],
                )
                audio = (np.clip(pcm, -1, 1) * 32767).astype("<i2")
                buffer = BytesIO()
                with wave.open(buffer, "wb") as output:
                    sample_rate = round(model.sample_rate * settings["rate"])
                    output.setparams((1, 2, sample_rate, 0, "NONE", "not compressed"))
                    output.writeframes(audio.tobytes())
                reply = b64encode(buffer.getvalue())
            except Exception as exc:
                print(f"Phonon synthesis failed: {exc}", file=sys.stderr)
                reply = b""
            replies.write(reply + b"\n")
            replies.flush()


if __name__ == "__main__":
    main()
