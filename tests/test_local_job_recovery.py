import asyncio
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import hosted
import library
import app


class LocalJobRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        root = Path(self.temp.name)
        self.data = root / "data"
        self.files = self.data / "files"
        self.patches = [
            patch.object(library, "DATA", self.data),
            patch.object(library, "FILES", self.files),
            patch.object(hosted, "HOSTED", False),
        ]
        for item in self.patches:
            item.start()
        library.init()

    def tearDown(self):
        for item in reversed(self.patches):
            item.stop()
        self.temp.cleanup()

    def test_local_video_smoke_script_help(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "smoke_local_video.py"), "--help"],
            capture_output=True, text=True, timeout=15,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("--seconds", result.stdout)
        self.assertIn("--base-url", result.stdout)

    def test_application_does_not_use_pillow_imagemath(self):
        for source in ROOT.rglob("*.py"):
            if "tests" in source.parts or ".venv" in source.parts:
                continue
            self.assertNotIn("ImageMath", source.read_text(encoding="utf-8"), str(source))

    def test_local_video_request_is_persisted_for_recovery(self):
        body = {"model": "local/wan2.2-ti2v-5b", "prompt": "A quiet coastal village", "aspect_ratio": "16:9"}
        creation_id = library.add_creation(
            provider="local", mode="video", body=body, params=None, tool="",
            running=True, job_id="local-test-job", status=202,
        )
        pending = library.resumable_local_jobs()
        self.assertEqual(len(pending), 1)
        self.assertEqual(pending[0]["id"], creation_id)
        self.assertEqual(pending[0]["request"], body)

    def test_restart_preserves_recoverable_local_video_but_fails_unrecoverable_jobs(self):
        body = {"model": "local/wan2.2-ti2v-5b", "prompt": "A mountain at sunrise"}
        local_id = library.add_creation(
            provider="local", mode="video", body=body, params=None, tool="",
            running=True, job_id="local-restart-job", status=202,
        )
        remote_id = library.add_creation(
            provider="videorouter", mode="video", body={"model": "wan", "prompt": "remote"},
            params=None, tool="", running=True, job_id="remote-job", status=202,
        )
        library.init()
        recoverable = library.resumable_local_jobs()
        self.assertEqual([row["id"] for row in recoverable], [local_id])
        self.assertEqual(library.creation_by_id(remote_id)["running"], 0)
        self.assertEqual(library.creation_by_id(remote_id)["status"], 500)
        self.assertIn("restarted", library.creation_by_id(remote_id)["error"])

    def test_requeue_reuses_existing_creation_without_creating_a_duplicate(self):
        body = {"model": "local/wan2.2-ti2v-5b", "prompt": "A quiet harbour"}
        job_id = "local-recovered-job"
        creation_id = library.add_creation(
            provider="local", mode="video", body=body, params=None, tool="",
            running=True, job_id=job_id, status=202,
        )

        async def fake_make(_creation_id, _job):
            return None

        async def run():
            with patch.object(app.localgen, "video_job", return_value={"test": True}):
                with patch.object(app, "make_local_video", new=fake_make):
                    result = app.start_local_video(body, creation_id=creation_id, job_id=job_id)
                    await asyncio.sleep(0)
                    return result

        result = asyncio.run(run())
        self.assertEqual(result["id"], job_id)
        self.assertEqual(len(library.list_creations(limit=10, offset=0, modes=("video",))), 1)
        self.assertEqual(library.creation_by_id(creation_id)["running"], 1)

    def test_local_image_generation_uses_no_api_key(self):
        body = {"model": "local/z-image-turbo", "prompt": "A red sailboat"}
        async def run():
            with patch.object(app.localgen, "is_local", return_value=True):
                with patch.object(app.localgen, "generate_image", new=AsyncMock(return_value=[
                    SimpleNamespace(content=b"fake-png", content_type="image/png")
                ])):
                    with patch.object(app, "keep", new=AsyncMock(return_value="/files/generated.png")):
                        return await app.make_image(None, "", body)
        result = asyncio.run(run())
        self.assertEqual(result, {"data": [{"url": "/files/generated.png"}]})
        rows = library.list_creations(limit=10, offset=0, modes=("images",))
        self.assertEqual(rows[0]["provider"], "local")
        self.assertEqual(rows[0]["status"], 200)

    def test_file_storage_resolves_owned_downloads_and_rejects_traversal(self):
        url = library.save_file(b"sample-image", "image/png")
        path = library.file_path(url)
        self.assertIsNotNone(path)
        self.assertEqual(path.read_bytes(), b"sample-image")
        self.assertIsNone(library.file_path("/files/../../library.db"))

    def test_finished_local_video_clears_private_request_payload(self):
        body = {"model": "local/wan2.2-ti2v-5b", "prompt": "Private prompt"}
        creation_id = library.add_creation(
            provider="local", mode="video", body=body, params=None, tool="",
            running=True, job_id="local-finished-job", status=202,
        )
        library.finish_creation(creation_id, media=["/files/result.mp4"])
        self.assertIsNone(library.creation_by_id(creation_id)["request"])
        self.assertEqual(library.resumable_local_jobs(), [])


if __name__ == "__main__":
    unittest.main()
