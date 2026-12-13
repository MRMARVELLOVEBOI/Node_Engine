"Entry point for Node Engine native desktop application."

from __future__ import annotations
import os
import sys
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtGui import QFont
from PySide6.QtGui import QPainter
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QApplication
from PySide6.QtWidgets import QSplashScreen
from node_engine.ui.main_window import NukeMainWindow
from node_engine.ui.theme import NUKE_QSS
from node_engine.ui.theme import get_app_icon
from node_engine.ui.theme import get_app_icon_path
from node_engine.ui.theme import set_windows_app_id


def _make_splash_pixmap() -> QPixmap:
    pm = QPixmap(540, 260)
    pm.fill(QColor("#121316"))
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.fillRect(0, 0, 540, 5, QColor("#0070E0"))
    p.fillRect(0, 5, 160, 2, QColor("#F7931E"))
    icon_path = get_app_icon_path()
    if os.path.isfile(icon_path):
        logo = QPixmap(icon_path).scaled(
            92,
            92,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        p.drawPixmap(28, 72, logo)
    p.setPen(QColor("#F4F6FA"))
    f = QFont("Segoe UI", 28, QFont.Weight.Bold)
    p.setFont(f)
    p.drawText(142, 108, "NODE ENGINE")
    p.setPen(QColor("#5EB4FF"))
    f2 = QFont("Segoe UI", 12)
    p.setFont(f2)
    p.drawText(144, 140, "Unreal-Styled Desktop Node Compositor  •  v1.0.3 Stable")
    p.setPen(QColor("#828A96"))
    f3 = QFont("Segoe UI", 10)
    p.setFont(f3)
    p.drawText(144, 215, "By MR MARVL LOVE BOI  |  32-bit Linear  |  Blueprint DAG")
    p.end()
    return pm


def main() -> int:
    if "--uninstall" in sys.argv[1:None]:
        from installer.setup_ui import run_uninstaller

        return run_uninstaller(sys.argv[1:None])
    set_windows_app_id("MRMARVLLOVEBOI.NodeEngine.App.1.0")
    app = QApplication(sys.argv)
    app.setApplicationName("Node Engine")
    app.setWindowIcon(get_app_icon())
    app.setStyle("Fusion")
    app.setStyleSheet(NUKE_QSS)
    splash = None
    if os.environ.get("NODE_ENGINE_NO_SPLASH") != "1":
        splash = QSplashScreen(_make_splash_pixmap())
        splash.show()
        app.processEvents()
    win = NukeMainWindow()
    from node_engine.ui.studio import install

    install(win)
    win.setWindowTitle("Node Engine 1.0.3 Stable")
    win.show()
    if splash is not None:
        splash.finish(win)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
