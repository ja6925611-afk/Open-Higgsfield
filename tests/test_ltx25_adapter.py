import unittest
from pathlib import Path
from unittest.mock import patch

from localgen import ltx25


class LTX25AdapterTests(unittest.TestCase):
    def test_official_weight_manifest_is_complete(self):
        self.assertEqual(set(ltx25.FILES), {"transformer", "text_encoder", "video_vae", "audio_vae", "spatial_upsampler"})
        self.assertIn("ltx-2.5-22b-distilled-transformer-bf16.safetensors", ltx25.FILES["transformer"])

    def test_hardware_gate_fails_closed_without_nvidia_gpu(self):
        with patch.object(ltx25, "_gpu_info", return_value=[]), patch.object(ltx25, "_ram_gib", return_value=5.8), patch.object(ltx25.shutil, "disk_usage", return_value=type("Usage", (), {"free": 30 * 1024**3})()):
            report = ltx25.hardware_report()
        self.assertFalse(report["ready"])
        self.assertTrue(any("NVIDIA GPU" in item for item in report["blockers"]))
        self.assertTrue(any("RAM" in item for item in report["blockers"]))
        self.assertTrue(any("storage" in item for item in report["blockers"]))

    def test_command_uses_official_distilled_pipeline_and_split_weights(self):
        job = {"count": 49, "fps": 24, "size": (1280, 720), "seed": 7, "prompt": "cinematic test"}
        with patch.object(ltx25, "runtime_python", return_value=Path("/opt/ltx/.venv/bin/python")), patch.object(
            ltx25, "model_paths", return_value={key: Path("/weights") / value for key, value in ltx25.FILES.items()}
        ):
            command = ltx25.build_command(job, Path("/tmp/test.mp4"))
        self.assertEqual(command[:4], ["/opt/ltx/.venv/bin/python", "-m", "ltx_pipelines.distilled", "--transformer-path"])
        self.assertIn("--audio-vae-path", command)
        self.assertIn("--offload", command)
        self.assertIn("--quantization", command)
        self.assertIn("fp8-cast", command)
        self.assertIn("--num-frames", command)
        self.assertIn("49", command)

    def test_image_conditioning_uses_official_cli_shape(self):
        job = {"count": 49, "fps": 24, "size": (1280, 720), "seed": 7, "prompt": "test", "image": "/tmp/ref.png"}
        with patch.object(ltx25, "runtime_python", return_value=Path("/opt/ltx/.venv/bin/python")), patch.object(
            ltx25, "model_paths", return_value={key: Path("/weights") / value for key, value in ltx25.FILES.items()}
        ):
            command = ltx25.build_command(job, Path("/tmp/test.mp4"))
        idx = command.index("--image")
        self.assertEqual(command[idx + 1:idx + 5], ["/tmp/ref.png", "0", "1.0", "replace"])


if __name__ == "__main__":
    unittest.main()
