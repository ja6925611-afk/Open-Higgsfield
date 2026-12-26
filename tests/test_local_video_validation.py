import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, Mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from localgen.media import validate_mp4
from providers import ProviderError

class LocalVideoValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "sample.mp4"
        self.path.write_bytes(b"x" * 8192)

    def tearDown(self):
        self.temp.cleanup()

    def _probe(self, streams=None, duration="2.0"):
        return Mock(stdout=json.dumps({
            "format": {"format_name": "mov,mp4", "duration": duration},
            "streams": streams if streams is not None else [
                {"codec_type": "video", "codec_name": "h264", "nb_read_frames": "49"}
            ],
        }))

    def test_accepts_video_only_mp4_after_full_decode(self):
        with patch("localgen.media.shutil.which", side_effect=lambda name: "/usr/bin/" + name), patch(
            "localgen.media.subprocess.run", side_effect=[self._probe(), Mock(returncode=0)]
        ) as run:
            result = validate_mp4(self.path)
        self.assertEqual(result["format"]["format_name"], "mov,mp4")
        self.assertEqual(run.call_count, 2)
        self.assertIn("ffmpeg", run.call_args_list[1].args[0][0])

    def test_rejects_missing_video_stream(self):
        with patch("localgen.media.shutil.which", return_value="/usr/bin/tool"), patch(
            "localgen.media.subprocess.run", return_value=self._probe(streams=[])
        ):
            with self.assertRaises(ProviderError):
                validate_mp4(self.path)

    def test_requires_audio_only_when_engine_promises_it(self):
        with patch("localgen.media.shutil.which", side_effect=lambda name: "/usr/bin/" + name), patch(
            "localgen.media.subprocess.run", side_effect=[self._probe(), Mock(returncode=0)]
        ):
            with self.assertRaises(ProviderError):
                validate_mp4(self.path, require_audio=True)

    def test_rejects_tiny_output_before_probe(self):
        self.path.write_bytes(b"")
        with patch("localgen.media.subprocess.run") as run:
            with self.assertRaises(ProviderError):
                validate_mp4(self.path)
        run.assert_not_called()

if __name__ == "__main__":
    unittest.main()
