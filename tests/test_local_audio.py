import os
import sys
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import audio_routes
import app
import hosted
import library
from providers import ProviderError


class LocalSpeechTests(unittest.IsolatedAsyncioTestCase):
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
        audio_routes._espeak_info.cache_clear()
        for item in reversed(self.patches):
            item.stop()
        self.temp.cleanup()

    async def test_local_tts_saves_a_wav_and_history_record(self):
        with tempfile.TemporaryDirectory() as folder:
            fake = Path(folder) / "fake-espeak-ng"
            fake.write_text(
                "#!/usr/bin/env python3\n"
                "import sys, wave\n"
                "args=sys.argv\n"
                "if '--voices' in args:\n"
                " print('Pty Language Age/Gender VoiceName File')\n"
                " print(' 5 ar M arabic asia/ar')\n"
                " print(' 5 en-us M english en-us')\n"
                " sys.exit(0)\n"
                "out=args[args.index('-w')+1]\n"
                "with wave.open(out, 'wb') as w:\n"
                " w.setnchannels(1); w.setsampwidth(2); w.setframerate(22050); w.writeframes(bytes(4410))\n",
                encoding="utf-8",
            )
            fake.chmod(0o755)
            audio_routes._espeak_info.cache_clear()
            with patch.object(audio_routes.shutil, "which", side_effect=lambda name: str(fake) if name == "espeak-ng" else None):
                result = await audio_routes._local_espeak_tts("مَرْحَباً بِك", "ar")
        self.assertTrue(result["url"].startswith("/files/"))
        path = library.file_path(result["url"])
        self.assertIsNotNone(path)
        self.assertGreater(path.stat().st_size, 44)
        self.assertEqual(library.list_creations(limit=10, offset=0, modes=("audio_speech",))[0]["provider"], "local")

    async def test_legacy_espeak_without_arabic_does_not_offer_arabic_voice(self):
        with tempfile.TemporaryDirectory() as folder:
            fake = Path(folder) / "fake-espeak"
            fake.write_text(
                "#!/usr/bin/env python3\n"
                "print('Pty Language Age/Gender VoiceName File')\n"
                "print(' 5 en-us M english en-us')\n",
                encoding="utf-8",
            )
            fake.chmod(0o755)
            audio_routes._espeak_info.cache_clear()
            with patch.object(audio_routes.shutil, "which", side_effect=lambda name: str(fake) if name == "espeak" else None):
                executable, voices = audio_routes._espeak_info()
        self.assertTrue(executable)
        self.assertIn("en-us", voices)
        self.assertNotIn("ar", voices)

    async def test_local_tts_rejects_unsupported_voice(self):
        with patch.object(audio_routes.shutil, "which", return_value="/usr/bin/espeak-ng"):
            with self.assertRaises(ProviderError):
                await audio_routes._local_espeak_tts("hello", "not-a-real-voice")

    def test_offline_tts_is_not_blocked_by_api_key_gate(self):
        self.assertIsNone(app.NEEDS_KEY.match("POST /studio/api/pet-lipsync/tts"))
        self.assertIsNotNone(app.NEEDS_KEY.match("POST /studio/api/pet-lipsync/song"))

    async def test_local_tts_requires_installed_engine(self):
        with patch.object(audio_routes.shutil, "which", return_value=None):
            with self.assertRaises(ProviderError):
                await audio_routes._local_espeak_tts("hello", "en-us")


if __name__ == "__main__":
    unittest.main()
