"""LTX-2.5 local inference adapter.

The official Lightricks pipeline is used directly. No hosted API or remote generation is called.
Weights are never downloaded by this module; the user must pass the hardware preflight first.
"""
from __future__ import annotations

import asyncio
import json
import logging
import os
import platform
import re
import shutil
import subprocess
from pathlib import Path

from providers import ProviderError
from providers.base import Output

ROOT = Path(__file__).resolve().parent.parent
ENGINE_HOME = Path(os.environ.get("ENGINE_HOME") or ROOT).resolve()
LTX_HOME = Path(os.environ.get("LTX25_HOME") or ENGINE_HOME / "engines" / "LTX-2").expanduser().resolve()
MODELS_DIR = Path(os.environ.get("MODELS_DIR") or ROOT / "models").expanduser().resolve()
MODEL_ROOT = Path(os.environ.get("LTX25_MODELS_DIR") or MODELS_DIR / "ltx-2.5").expanduser().resolve()
MIN_VRAM_GIB = 32
MIN_RAM_GIB = 32
MIN_DISK_GIB = 100
TIMEOUT_SECONDS = 2 * 60 * 60
log = logging.getLogger("open-higgsfield")

FILES = {
    "transformer": "diffusion_models/ltx-2.5-22b-distilled-transformer-bf16.safetensors",
    "text_encoder": "text_encoders/gemma4-12b-with-proj-ltx-2.5-bf16.safetensors",
    "video_vae": "vae/ltx-2.5-video-vae-bf16.safetensors",
    "audio_vae": "vae/ltx-2.5-audio-vae-bf16.safetensors",
    "spatial_upsampler": "latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors",
}


def _ram_gib() -> float:
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            if line.startswith("MemTotal:"):
                return int(line.split()[1]) / 1024 / 1024
    except (OSError, ValueError, IndexError):
        pass
    return 0.0


def _gpu_info() -> list[dict]:
    binary = shutil.which("nvidia-smi")
    if not binary:
        return []
    try:
        result = subprocess.run(
            [binary, "--query-gpu=name,memory.total,memory.free", "--format=csv,noheader,nounits"],
            check=True, capture_output=True, text=True, timeout=10,
        )
    except (OSError, subprocess.SubprocessError):
        return []
    rows = []
    for line in result.stdout.splitlines():
        parts = [part.strip() for part in line.split(",")]
        if len(parts) == 3:
            try:
                rows.append({"name": parts[0], "vram_gib": round(float(parts[1]) / 1024, 2),
                             "free_vram_gib": round(float(parts[2]) / 1024, 2)})
            except ValueError:
                continue
    return rows


def hardware_report(require_model_space: bool = True) -> dict:
    gpus = _gpu_info()
    ram = _ram_gib()
    disk_probe = MODEL_ROOT.parent
    while not disk_probe.exists() and disk_probe != disk_probe.parent:
        disk_probe = disk_probe.parent
    try:
        free_disk = shutil.disk_usage(disk_probe).free / (1024 ** 3)
    except OSError:
        free_disk = 0.0
    cuda_version = None
    nvcc = shutil.which("nvcc")
    if nvcc:
        try:
            cuda_out = subprocess.run([nvcc, "--version"], check=True, capture_output=True, text=True, timeout=10).stdout
            match = re.search(r"release\s+(\d+\.\d+)", cuda_out)
            cuda_version = match.group(1) if match else None
        except (OSError, subprocess.SubprocessError):
            cuda_version = None
    if cuda_version is None and shutil.which("nvidia-smi"):
        try:
            driver_out = subprocess.run([shutil.which("nvidia-smi")], check=True, capture_output=True,
                                        text=True, timeout=10).stdout
            match = re.search(r"CUDA Version:\s*(\d+\.\d+)", driver_out)
            cuda_version = match.group(1) if match else None
        except (OSError, subprocess.SubprocessError):
            cuda_version = None
    max_vram = max((gpu["vram_gib"] for gpu in gpus), default=0.0)
    blockers = []
    if not gpus:
        blockers.append("NVIDIA GPU/CUDA runtime not detected (nvidia-smi unavailable)")
    elif max_vram < MIN_VRAM_GIB:
        blockers.append(f"GPU VRAM {max_vram:.1f} GiB; minimum documented requirement is {MIN_VRAM_GIB} GiB")
    if ram < MIN_RAM_GIB:
        blockers.append(f"System RAM {ram:.1f} GiB; minimum documented requirement is {MIN_RAM_GIB} GiB")
    if cuda_version is None:
        blockers.append("CUDA 12.7+ could not be verified from nvcc or nvidia-smi")
    elif tuple(map(int, cuda_version.split("."))) < (12, 7):
        blockers.append(f"CUDA version {cuda_version}; minimum documented version is 12.7")
    if require_model_space and free_disk < MIN_DISK_GIB:
        blockers.append(f"Free storage {free_disk:.1f} GiB; reserve at least {MIN_DISK_GIB} GiB before weights")
    elif not require_model_space and free_disk < 5:
        blockers.append(f"Free storage {free_disk:.1f} GiB; keep at least 5 GiB free for generation outputs")
    return {"gpus": gpus, "ram_gib": round(ram, 2), "free_disk_gib": round(free_disk, 2),
            "cuda_toolkit": cuda_version, "minimums": {"vram_gib": MIN_VRAM_GIB, "ram_gib": MIN_RAM_GIB,
            "free_disk_gib_before_weights": MIN_DISK_GIB, "cuda": "12.7+"},
            "ready": not blockers, "blockers": blockers}


def runtime_python() -> Path:
    configured = os.environ.get("LTX25_PYTHON")
    if configured:
        return Path(configured).expanduser().resolve()
    return LTX_HOME / ".venv" / ("Scripts/python.exe" if platform.system() == "Windows" else "bin/python")


def runtime_installed() -> bool:
    return (LTX_HOME / "pyproject.toml").is_file() and runtime_python().is_file()


def model_paths() -> dict[str, Path]:
    return {role: MODEL_ROOT / rel for role, rel in FILES.items()}


def weights_present() -> bool:
    return all(path.is_file() and path.stat().st_size > 0 for path in model_paths().values())


def status() -> dict:
    missing = [f"{role}: {path}" for role, path in model_paths().items() if not path.is_file()]
    hardware = hardware_report(require_model_space=bool(missing))
    blockers = list(hardware["blockers"])
    if not runtime_installed():
        blockers.append(f"Official LTX runtime not installed at {LTX_HOME}")
    if missing:
        blockers.append(f"{len(missing)} required weight components are missing (no downloads were started)")
    return {"slug": "local/ltx-2.5", "label": "LTX-2.5", "engine": "Lightricks official ltx_pipelines",
            "runtime_installed": runtime_installed(), "weights_present": not missing,
            "missing_weights": missing, "model_root": str(MODEL_ROOT), "engine_root": str(LTX_HOME),
            "weights_estimate_gib": 66, "hardware": hardware, "ready": not blockers, "blockers": blockers,
            "license": "LTX-2.x Community License for weights; Apache-2.0 for inference code only"}


def ready() -> bool:
    return status()["ready"]


def build_command(job: dict, output_path: Path) -> list[str]:
    py = runtime_python()
    paths = model_paths()
    command = [
        str(py), "-m", "ltx_pipelines.distilled",
        "--transformer-path", str(paths["transformer"]),
        "--text-encoder-path", str(paths["text_encoder"]),
        "--video-vae-path", str(paths["video_vae"]),
        "--audio-vae-path", str(paths["audio_vae"]),
        "--spatial-upsampler-path", str(paths["spatial_upsampler"]),
        "--num-frames", str(int(job["count"])),
        "--frame-rate", str(float(job.get("fps", 24))),
        "--height", str((int(job["size"][1]) // 32) * 32),
        "--width", str((int(job["size"][0]) // 32) * 32),
        "--seed", str(int(job["seed"])),
        "--offload", "cpu",
        "--quantization", "fp8-cast",
        "--output-path", str(output_path),
        "--prompt", str(job["prompt"]),
    ]
    if job.get("image"):
        command += ["--image", str(job["image"]), "0", "1.0"]
    return command


async def generate(job: dict) -> Output:
    state = status()
    if not state["ready"]:
        raise ProviderError("LTX-2.5 cannot run: " + "; ".join(state["blockers"]), 400)
    if not shutil.which("ffprobe"):
        raise ProviderError("ffprobe is required to validate the generated MP4.", 500)
    output = MODEL_ROOT / "outputs" / f"ltx25-{os.getpid()}-{int(asyncio.get_running_loop().time() * 1000)}.mp4"
    output.parent.mkdir(parents=True, exist_ok=True)
    log_path = output.with_suffix(".log")
    command = build_command(job, output)
    with log_path.open("wb") as log_file:
        process = await asyncio.create_subprocess_exec(
            *command, cwd=str(LTX_HOME), stdin=asyncio.subprocess.DEVNULL,
            stdout=log_file, stderr=log_file,
        )
        try:
            await asyncio.wait_for(process.wait(), timeout=TIMEOUT_SECONDS)
        except asyncio.TimeoutError as exc:
            process.kill()
            raise ProviderError("LTX-2.5 generation timed out; see the local engine log.") from exc
    if process.returncode != 0 or not output.is_file() or output.stat().st_size < 4096:
        detail = log_path.read_text(errors="replace")[-1600:] if log_path.is_file() else ""
        log.warning("LTX-2.5 failed (exit %s): %s", process.returncode, detail)
        raise ProviderError("LTX-2.5 did not produce a valid MP4. Check the local engine log.")
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,codec_name",
         "-of", "json", str(output)], check=True, capture_output=True, text=True, timeout=20,
    )
    metadata = json.loads(probe.stdout)
    streams = metadata.get("streams", [])
    if not any(stream.get("codec_type") == "video" for stream in streams):
        raise ProviderError("LTX-2.5 output has no video stream.")
    if not any(stream.get("codec_type") == "audio" for stream in streams):
        raise ProviderError("LTX-2.5 output has no synchronized audio stream.")
    if float(metadata.get("format", {}).get("duration") or 0) <= 0:
        raise ProviderError("LTX-2.5 output has invalid duration metadata.")
    return Output(content=output.read_bytes(), content_type="video/mp4")


if __name__ == "__main__":
    state = status()
    print(json.dumps(state, ensure_ascii=False, indent=2))
    raise SystemExit(0 if state["hardware"]["ready"] else 2)
