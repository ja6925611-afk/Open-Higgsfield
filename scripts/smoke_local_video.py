#!/usr/bin/env python3
"""Run a real, keyless local Wan 2.2 or LTX-2.5 video smoke test against a running Open Higgsfield server.

This script does not download model weights and does not call a hosted provider.
The selected local model and its runtime/weights must already be installed.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

import httpx


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default="http://127.0.0.1:8787")
    parser.add_argument("--model", default="local/wan2.2-ti2v-5b")
    parser.add_argument("--prompt", default="A cinematic lighthouse at sunrise, gentle waves moving, slow camera push-in.")
    parser.add_argument("--seconds", type=int, choices=(2, 5), default=2)
    parser.add_argument("--timeout", type=int, default=3600, help="Maximum wait in seconds.")
    parser.add_argument("--output", type=Path, default=Path("open-higgsfield-local-smoke.mp4"))
    return parser.parse_args()


async def main() -> int:
    args = parse_args()
    ffprobe = shutil.which("ffprobe")
    ffmpeg = shutil.which("ffmpeg")
    if not ffprobe or not ffmpeg:
        print("ffprobe and ffmpeg are required to validate and decode the generated MP4. Install FFmpeg first.", file=sys.stderr)
        return 2

    base = args.base_url.rstrip("/")
    async with httpx.AsyncClient(base_url=base, timeout=60) as client:
        try:
            response = await client.post(
                "/studio/api/generate/video",
                json={
                    "model": args.model,
                    "prompt": args.prompt,
                    "duration_secs": args.seconds,
                    "aspect_ratio": "16:9",
                    "seed": 42,
                },
            )
            response.raise_for_status()
        except httpx.HTTPError as exc:
            print(f"Could not start local generation: {exc}", file=sys.stderr)
            print("Confirm the app is running, the local engine is built, and the selected model is installed.", file=sys.stderr)
            return 2

        payload = response.json()
        job_id = payload.get("id")
        if not job_id or not job_id.startswith("local-"):
            print(json.dumps(payload, ensure_ascii=False, indent=2), file=sys.stderr)
            print("The server did not return a local job ID.", file=sys.stderr)
            return 2
        print(f"Queued local job: {job_id}", flush=True)

        deadline = time.monotonic() + args.timeout
        while time.monotonic() < deadline:
            try:
                status_response = await client.get(f"/studio/api/generate/video/{job_id}")
                status_response.raise_for_status()
                status = status_response.json()
            except httpx.HTTPError as exc:
                print(f"Could not read local job status: {exc}", file=sys.stderr)
                return 2

            if status.get("status") == "failed":
                print(json.dumps(status, ensure_ascii=False, indent=2), file=sys.stderr)
                return 1
            if status.get("status") == "completed":
                media = status.get("data") or []
                if not media or not media[0].get("url"):
                    print("The job completed without a media URL.", file=sys.stderr)
                    return 1
                try:
                    download = await client.get(media[0]["url"])
                    download.raise_for_status()
                except httpx.HTTPError as exc:
                    print(f"Could not download the generated video: {exc}", file=sys.stderr)
                    return 2
                args.output.parent.mkdir(parents=True, exist_ok=True)
                args.output.write_bytes(download.content)
                break
            await asyncio.sleep(5)
        else:
            print(f"Timed out waiting for {job_id}. The job may still be running; check the app's History/Assets.", file=sys.stderr)
            return 2

    probe = subprocess.run(
        [ffprobe, "-v", "error", "-count_frames", "-show_entries",
         "format=format_name,duration:stream=codec_type,codec_name,width,height,nb_read_frames",
         "-of", "json", str(args.output)],
        capture_output=True, text=True, timeout=30,
    )
    if probe.returncode:
        print(probe.stderr, file=sys.stderr)
        return 1
    metadata = json.loads(probe.stdout)
    video_streams = [stream for stream in metadata.get("streams", []) if stream.get("codec_type") == "video"]
    if not video_streams or args.output.stat().st_size == 0:
        print("The downloaded output is not a valid video file.", file=sys.stderr)
        return 1
    video_frames = int(video_streams[0].get("nb_read_frames") or 0)
    duration = float(metadata.get("format", {}).get("duration") or 0)
    if video_frames < 2 or duration <= 0:
        print("The MP4 has no decodable video frames or a valid duration.", file=sys.stderr)
        return 1
    decode = subprocess.run([ffmpeg, "-v", "error", "-i", str(args.output), "-f", "null", "-"],
                            capture_output=True, text=True, timeout=300)
    if decode.returncode:
        print(f"FFmpeg could not decode the complete MP4: {decode.stderr[-2000:]}", file=sys.stderr)
        return 1
    audio_streams = [s for s in metadata.get("streams", []) if s.get("codec_type") == "audio"]
    if args.model == "local/ltx-2.5" and not audio_streams:
        print("LTX-2.5 must return a synchronized audio stream; none was found.", file=sys.stderr)
        return 1
    print(json.dumps({
        "result": "success",
        "job_id": job_id,
        "file": str(args.output.resolve()),
        "bytes": args.output.stat().st_size,
        "format": metadata.get("format", {}).get("format_name"),
        "duration": metadata.get("format", {}).get("duration"),
        "decoded_video_frames": video_frames,
        "video": video_streams[0],
        "audio_streams": audio_streams,
        "audio_required": args.model == "local/ltx-2.5",
        "note": "Wan 2.2 TI2V-5B is silent; LTX-2.5 must include generated audio.",
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
