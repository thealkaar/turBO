import sys
import os

os.environ.setdefault("QT_AUTO_SCREEN_SCALE_FACTOR", "1")
os.environ.setdefault("QT_ENABLE_HIGHDPI_SCALING", "1")

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt, QTimer

from ui.main_window import MainWindow, create_splash_screen
from core.database import get_database


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("turBO")
    app.setApplicationDisplayName("turBO - Personal Life Manager")
    app.setOrganizationName("turBO")
    app.setQuitOnLastWindowClosed(False)

    app.setStyle("Fusion")

    splash = create_splash_screen()
    splash.show()
    app.processEvents()

    db = get_database()

    window = MainWindow()

    def finish_splash():
        splash.finish(window)
        window.show()

    QTimer.singleShot(1500, finish_splash)

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())