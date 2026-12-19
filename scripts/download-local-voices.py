"""Download the two optional Phonon voices for the Windows local launcher."""

import argparse
import os
from pathlib import Path
import shutil


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=None)
    args = parser.parse_args()
    root = args.data_dir or Path(os.environ["LOCALAPPDATA"]) / "OpenUltron" / "data"
    root = root.resolve()
    checkout = Path(__file__).resolve().parents[1]
    if root == checkout or checkout in root.parents:
        parser.error("Choose a data directory outside the checkout.")
    os.environ["HF_HOME"] = str(root / "huggingface")
    os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"

    from huggingface_hub import hf_hub_download

    files = [
        ("gradium/phonon-31m-en", name, root / "phonon/model" / name)
        for name in ("config.json", "tokenizer.json", "model.q8.gguf", "default-voice.safetensors")
    ]
    files += [
        ("gradium/phonon-voices", f"voices/{source}.safetensors",
         root / "phonon/voices" / f"{name}.safetensors")
        for source, name in (("gfP44RlHwr2kEwk7", "bryony"), ("nGzMHMPAWGaJFHOo", "delia"))
    ]
    for repo, source, destination in files:
        if destination.is_file():
            print(f"Already present: {destination}")
            continue
        cached = hf_hub_download(repo_id=repo, filename=source)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(cached, destination)
        print(f"Saved: {destination}")


if __name__ == "__main__":
    main()
