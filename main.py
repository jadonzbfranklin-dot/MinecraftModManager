import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QTimer
from ui.main_window import MainWindow
from ui.splash_screen import SplashScreen
import sys
from PyQt6.QtWidgets import QApplication, QMessageBox

def main():
    app = QApplication(sys.argv)

    try:
        from ui.main_window import MainWindow
        window = MainWindow()
        window.show()
        sys.exit(app.exec())
    except Exception as e:
        QMessageBox.critical(None, "Fatal Error", str(e))
        sys.exit(1)

if __name__ == "__main__":
    main()


def main():
    app = QApplication(sys.argv)

    splash = SplashScreen()
    splash.show()

    window = MainWindow()

    def finish():
        splash.finish(window)
        window.show()

    # Show splash for ~2 seconds
    QTimer.singleShot(2000, finish)

    sys.exit(app.exec())

if __name__ == "__main__":
    main()
