"""打包后复制 Qt 插件到输出目录。"""

import shutil
import sys
from pathlib import Path


def copy_qt_plugins(dist_dir: str):
    """将 PySide6 Qt 插件复制到 dist 目录。"""
    import PySide6
    qt_path = Path(PySide6.__file__).parent / "Qt" / "plugins"
    if not qt_path.exists():
        print(f"[WARN] Qt plugins path not found: {qt_path}")
        return

    plugins_dest = Path(dist_dir) / "PySide6" / "Qt" / "plugins"
    plugins_dest.mkdir(parents=True, exist_ok=True)

    needed_dirs = [
        "multimedia",
        "mediaservice",
        "platforms",
        "styles",
        "iconengines",
        "imageformats",
        "platformthemes",
        "generic",
    ]

    copied = 0
    for plugin_dir in needed_dirs:
        src = qt_path / plugin_dir
        if src.exists():
            dst = plugins_dest / plugin_dir
            dst.mkdir(exist_ok=True)
            for dll in src.glob("*.dll"):
                shutil.copy2(dll, dst)
                copied += 1

    print(f"[OK] Copied {copied} Qt plugin DLLs to {plugins_dest}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python copy_qt_plugins.py <dist_dir>")
        sys.exit(1)
    copy_qt_plugins(sys.argv[1])
