"""AuraRouter Vulkan Backend Package"""

import os
import sys
import platform
import tarfile
from pathlib import Path
from .logging import get_logger

logger = get_logger()


def _ensure_extracted(bin_dir: Path, plat: str) -> Path:
    """Extract payload.tar.xz lazily on first use if binaries are not yet present."""
    binary_name = "llama-server.exe" if sys.platform == "win32" else "llama-server"
    if (bin_dir / binary_name).exists():
        return bin_dir

    archive = bin_dir / "payload.tar.gz"
    if not archive.exists():
        return bin_dir

    # Prefer extracting in-place; fall back to user cache if package dir is read-only.
    target_dir = bin_dir
    try:
        test_file = bin_dir / ".write_test"
        test_file.touch()
        test_file.unlink()
    except OSError:
        target_dir = Path.home() / ".auracore" / "aurarouter" / "bin" / "aurarouter-vulkan" / plat
        target_dir.mkdir(parents=True, exist_ok=True)
        if (target_dir / binary_name).exists():
            return target_dir

    logger.info(f"Extracting {archive.name} to {target_dir}...")
    with tarfile.open(archive, "r:gz") as tf:
        tf.extractall(target_dir, filter="data")
    return target_dir


def get_bin_dir() -> Path:
    """Return the absolute path to the bundled binaries directory for the current platform."""
    machine = platform.machine().lower()

    if sys.platform == "win32" and machine in ("amd64", "x86_64"):
        plat = "win-x64"
    elif sys.platform == "linux" and machine == "x86_64":
        plat = "linux-x64"
    elif sys.platform == "darwin" and machine in ("x86_64", "arm64"):
        plat = "macos-x64"
    else:
        raise RuntimeError(f"Unsupported platform for this backend package: {sys.platform}/{machine}")

    return _ensure_extracted(Path(__file__).parent / "bin" / plat, plat)


def setup_runtime_environment():
    """Configure the environment (like PATH/DLL search paths) to ensure binaries can load their dependencies."""
    try:
        bin_dir = get_bin_dir()
        if sys.platform == "win32" and hasattr(os, "add_dll_directory"):
            # Ensure sibling DLLs (like cudart, cublas) are discoverable on Windows
            logger.debug(f"Adding DLL directory: {bin_dir}")
            os.add_dll_directory(str(bin_dir))

        # Add to PATH as a fallback for subprocesses
        logger.debug(f"Prepending to PATH: {bin_dir}")
        os.environ["PATH"] = str(bin_dir) + os.pathsep + os.environ.get("PATH", "")
    except Exception as e:
        logger.error(f"Failed to setup runtime environment: {e}")
