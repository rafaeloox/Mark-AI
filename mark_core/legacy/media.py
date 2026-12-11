"""Small generative sequence models trained on built-in synthetic examples."""
from array import array
from collections import Counter, defaultdict
import math
import os
from pathlib import Path
import random
import struct
import subprocess
import sys
import tempfile
import wave
import zlib


# Each observation is a pitch, palette index, or movement direction.
EXAMPLES = {
    "pew": ["76543210", "77765431", "65432100", "76556542"],
    "neko": ["02475420", "02457542", "45754202", "20245754"],
    "lily": ["01232100", "12343210", "23454321", "01234543"],
    "ravena": ["00012210", "00123321", "00012340", "10001210"],
    "popcorn": ["00112330", "00011122", "22330011", "33001223"],
}
FORMATS = {"pew": ".wav", "neko": ".wav", "lily": ".png", "ravena": ".png", "popcorn": ".mp4"}


def sample(name, length, rng):
    transitions = defaultdict(Counter)
    for example in EXAMPLES[name]:
        for left, right in zip(example, example[1:] + example[:1]):
            transitions[left][right] += 1
    state = rng.choice(EXAMPLES[name])[0]
    values = []
    for _ in range(length):
        values.append(int(state))
        counts = transitions[state]
        state = rng.choices(list(counts), weights=list(counts.values()))[0]
    return values


def audio(path, name, rng):
    rate = 16000
    count = 800 if name == "pew" else 3200
    pitches = (220, 247, 262, 294, 330, 349, 392, 440)
    samples = array("h")
    for note in sample(name, 12, rng):
        phase = 0.0
        for i in range(count):
            frac = i / count
            hz = pitches[note] if name == "neko" else (300 + 250 * note) * (1 - 0.4 * frac)
            phase += 2 * math.pi * hz / rate
            envelope = min(1, i / 48, (count - 1 - i) / 64) * (1 - frac / 2)
            samples.append(round(12000 * envelope * math.sin(phase)))
    if sys.byteorder == "big":
        samples.byteswap()
    with wave.open(str(path), "wb") as out:
        out.setparams((1, 2, rate, 0, "NONE", "not compressed"))
        out.writeframes(samples.tobytes())


def picture(path, name, rng):
    palette = (["fff5db", "ffcfa8", "fd8e82", "ba557c", "674474", "243454"]
               if name == "lily" else ["151321", "30263e", "523953", "79556c", "ab8393"])
    colors = [bytes.fromhex(hex_color) for hex_color in palette]
    cells = sample(name, 64, rng)
    raster = bytearray()
    for y in range(128):
        raster.append(0)  # PNG scanline filter
        for x in range(128):
            row = min(y, 127 - y) // 8
            column = min(x, 127 - x) // 8
            raster.extend(colors[cells[row * 8 + column]])

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    header = struct.pack(">IIBBBBB", 128, 128, 8, 2, 0, 0, 0)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
                     + chunk(b"IDAT", zlib.compress(raster)) + chunk(b"IEND", b""))


def reflected_position(position):
    # A 5-pixel sprite fits at positions 0 through 59 in a 64-pixel frame.
    return 59 - abs(position % 118 - 59)


def video(path, rng):
    frames = bytearray()
    raw_x = raw_y = 32
    steps = [(2, 0), (0, 2), (-2, 0), (0, -2)]
    for direction in sample("popcorn", 48, rng):
        dx, dy = steps[direction]
        raw_x += dx
        raw_y += dy
        x, y = reflected_position(raw_x), reflected_position(raw_y)
        frame = bytearray(b"\x19\x16\x30" * 4096)
        for row in range(y, min(y + 5, 64)):
            width = min(5, 64 - x)
            start = 3 * (64 * row + x)
            frame[start:start + 3 * width] = b"\xff\xcf\x70" * width
        frames.extend(frame)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pixel_format",
                    "rgb24", "-video_size", "64x64", "-framerate", "12", "-i", "pipe:0",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", str(path)],
                   input=frames, check=True, timeout=30)


def generate(name, output, seed):
    output = Path(output)
    if output.suffix.lower() != FORMATS[name]:
        raise ValueError(f"{name} requires a {FORMATS[name]} output file.")
    rng = random.Random(seed)
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        path = Path(temp) / ("sample" + FORMATS[name])
        if name in ("pew", "neko"):
            audio(path, name, rng)
        elif name in ("lily", "ravena"):
            picture(path, name, rng)
        else:
            video(path, rng)
        os.link(path, output)  # Publish only a complete file and preserve existing output.
