"""程序入口：python main.py"""

from __future__ import annotations

import ctypes
import sys


def enable_dpi_awareness() -> None:
    """让 Windows 高分屏下的文字与线条保持清晰。"""

    if sys.platform != "win32":
        return
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except (AttributeError, OSError):
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except (AttributeError, OSError):
            pass


def main() -> None:
    enable_dpi_awareness()
    from src.ui import run

    run()


if __name__ == "__main__":
    main()

