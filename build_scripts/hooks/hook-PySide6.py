"""PyInstaller hook for PySide6 - collects Qt plugins on Windows."""

from PyInstaller.utils.hooks import collect_submodules, get_module_attribute
from PyInstaller.utils.hooks import exec_statement

import PySide6
from pathlib import Path

hiddenimports = collect_submodules('PySide6.QtMultimedia')
hiddenimports += collect_submodules('PySide6.QtMultimediaWidgets')

# Get Qt plugins path
qt_path = Path(PySide6.__file__).parent / "Qt" / "plugins"

binaries = []
if qt_path.exists():
    for plugin_dir in ["multimedia", "mediaservice", "platforms", "styles",
                        "iconengines", "imageformats", "platformthemes", "generic"]:
        plugin_path = qt_path / plugin_dir
        if plugin_path.exists():
            for dll in plugin_path.glob("*.dll"):
                binaries.append((str(dll), f"PySide6/Qt/plugins/{plugin_dir}"))
