"""Qt Application wrapper."""

from __future__ import annotations

import ctypes
import sys

from PyQt6.QtWidgets import QApplication

from trdrop import __version__
from trdrop.gui.main_window import MainWindow


class TRDropApp:
    """TRDrop Qt Application."""

    def __init__(self, args: list[str] | None = None) -> None:
        if args is None:
            args = sys.argv

        self._app = QApplication(args)
        self._app.setApplicationName("TRDrop")
        self._app.setApplicationVersion(__version__)
        self._app.setOrganizationName("TRDrop")

        # Set AppUserModelID so Windows treats this as a separate app in taskbar
        if sys.platform == "win32":
            my_app_id = "TRDrop.TRDrop.v2"
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(my_app_id)

        from trdrop.utils.frozen import icon_path
        _icon = icon_path()
        if _icon is not None:
            from PyQt6.QtGui import QIcon
            self._app.setWindowIcon(QIcon(str(_icon)))

        self._window = MainWindow()

    def run(self) -> int:
        """Run the application. Returns exit code."""
        self._window.show()
        return self._app.exec()

    @property
    def window(self) -> MainWindow:
        return self._window
