#!/usr/bin/env python3
import json
import os
import re
import sys
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf

CHUNK_CHARS = 280


def chunks(text):
    sentences = re.findall(r"\S.*?(?:[.!?][\"”’')]*(?=\s)|$)", text)
    out, current = [], ""
    for sentence in sentences:
        while len(sentence) > CHUNK_CHARS:
            if current:
                out.append(current)
                current = ""
            cut = sentence.rfind(" ", 0, CHUNK_CHARS + 1)
            cut = cut if cut > 0 else CHUNK_CHARS
            out.append(sentence[:cut].strip())
            sentence = sentence[cut:].strip()
        if current and len(current) + len(sentence) + 1 > CHUNK_CHARS:
            out.append(current)
            current = ""
        current = f"{current} {sentence}".strip()
    if current:
        out.append(current)
    return out



def main():
    checkout = Path(sys.argv[1])
    sys.path.insert(0, str(checkout))
    from caramel import CaramelEngine, SAMPLE_RATE

    engine = CaramelEngine()
    for request in json.load(sys.stdin):
        output = Path(request["output"])
        print(f"Rendering {request['voice']}: {request['text'][:60]}", flush=True)
        pieces = []
        with tempfile.TemporaryDirectory() as tmp:
            for index, text in enumerate(chunks(request["text"])):
                chunk = Path(tmp) / f"{index}.wav"
                engine.generate(text, voice=request["voice"], output=chunk)
                audio, rate = sf.read(chunk, dtype="float32")
                if rate != SAMPLE_RATE or audio.ndim != 1 or not len(audio) or not np.isfinite(audio).all():
                    raise ValueError(f"Invalid audio generated for {text[:70]}")
                loud = np.flatnonzero(np.abs(audio) > 0.006)
                if len(loud):
                    keep = int(SAMPLE_RATE * 0.04)
                    audio = audio[max(int(loud[0]) - keep, 0):int(loud[-1]) + keep + 1]
                if pieces:
                    pieces.append(np.zeros(int(SAMPLE_RATE * 0.22), dtype=np.float32))
                pieces.append(audio)
        if not pieces:
            raise ValueError("No text to render")
        staging = output.with_suffix(".tmp.wav")
        sf.write(staging, np.concatenate(pieces), SAMPLE_RATE, subtype="PCM_16")
        os.replace(staging, output)


if __name__ == "__main__":
    main()
