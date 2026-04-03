from __future__ import annotations

import os
import shutil
import sys
import tempfile
from pathlib import Path


PACKAGE_ROOT = Path(__file__).resolve().parent.parent


def package_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS) / "subgen"
    return PACKAGE_ROOT


def app_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return PACKAGE_ROOT.parent


def resource_path(relative: str | Path) -> Path:
    return package_root() / Path(relative)


def _ensure_writable_dir(path: Path) -> bool:
    try:
        path.mkdir(parents=True, exist_ok=True)
        probe = path / ".write_probe"
        probe.write_text("ok", encoding="utf-8")
        probe.unlink(missing_ok=True)
        return True
    except Exception:
        return False


def app_data_dir() -> Path:
    candidates: list[Path] = []

    custom = os.environ.get("SUBGEN_DATA_DIR")
    if custom:
        candidates.append(Path(custom))

    local_app_data = os.environ.get("LOCALAPPDATA")
    if local_app_data:
        candidates.append(Path(local_app_data) / "SubGen")

    candidates.append(app_root() / "SubGen")
    candidates.append(Path(tempfile.gettempdir()) / "SubGen")

    for target in candidates:
        if _ensure_writable_dir(target):
            return target

    raise PermissionError("无法找到可写的 SubGen 数据目录，请检查目录权限。")


def model_storage_dir() -> Path:
    packaged = resource_path(Path("assets") / "models")
    small_pt = packaged / "small.pt"
    # In packaged one-file builds, bundled models are extracted under _MEIPASS
    # and remain readable for the lifetime of the process. Prefer them whenever
    # present so first-run transcription does not depend on network download.
    if small_pt.exists():
        return packaged

    target = app_data_dir() / "models"
    target.mkdir(parents=True, exist_ok=True)
    return target


def ensure_parent(path: str | Path) -> Path:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    return target


def temp_ascii_copy(source: str | Path, suffix: str = "") -> Path:
    src = Path(source)
    temp_dir = Path(tempfile.mkdtemp(prefix="subgen_"))
    target = temp_dir / f"temp{suffix or src.suffix}"
    shutil.copy2(src, target)
    return target
