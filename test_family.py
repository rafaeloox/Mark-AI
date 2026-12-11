import json
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import wave
import zlib

from media_models import FORMATS, generate, reflected_position


class FamilyTests(unittest.TestCase):
    def test_audio_and_image_outputs(self):
        with tempfile.TemporaryDirectory() as directory:
            for name in ("pew", "neko", "lily", "ravena"):
                with self.subTest(model=name):
                    outputs = []
                    for index, seed in enumerate((7, 7, 18)):
                        path = Path(directory) / f"{name}-{index}{FORMATS[name]}"
                        generate(name, path, seed)
                        outputs.append(path.read_bytes())
                    self.assertEqual(outputs[0], outputs[1])
                    self.assertNotEqual(outputs[1], outputs[2])
                    with self.assertRaises(FileExistsError):
                        generate(name, path, 9)
                    self.assertEqual(outputs[2], path.read_bytes())
                    if name in ("pew", "neko"):
                        with wave.open(str(path)) as wav:
                            self.assertEqual(wav.getframerate(), 16000)
                            self.assertEqual(wav.getnframes(), 9600 if name == "pew" else 38400)
                            self.assertGreater(len(set(wav.readframes(wav.getnframes()))), 10)
                    else:
                        data = outputs[2]
                        self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
                        self.assertEqual(struct.unpack(">II", data[16:24]), (128, 128))
                        size = int.from_bytes(data[33:37], "big")
                        raster = zlib.decompress(data[41:41 + size])
                        self.assertEqual(len(raster), 128 * (128 * 3 + 1))

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "Video tools unavailable")
    def test_video_decodes(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "clip.mp4"
            generate("popcorn", path, 7)
            probe = subprocess.check_output(["ffprobe", "-v", "error", "-count_frames",
                                             "-show_streams", "-of", "json", str(path)])
            stream, = json.loads(probe)["streams"]
            self.assertEqual((stream["codec_name"], stream["nb_read_frames"]), ("h264", "48"))
            self.assertEqual(stream["avg_frame_rate"], "12/1")

    def test_sprite_reflects_inside_frame(self):
        for i in range(-256, 256):
            x = reflected_position(i)
            self.assertTrue(0 <= x <= 59)
            self.assertLessEqual(abs(x - reflected_position(i + 2)), 2)

    def test_isaac_cli(self):
        output = subprocess.check_output([sys.executable, "mark.py", "isaac", "modexp", "5", "3", "7"])
        self.assertEqual(output.strip(), b"6")
