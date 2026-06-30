from PyQt6.QtWidgets import QSplashScreen, QProgressBar
from PyQt6.QtGui import QPixmap, QPainter, QFont
from PyQt6.QtCore import Qt, QTimer

class SplashScreen(QSplashScreen):
    def __init__(self):
        pixmap = QPixmap("assets/icons/app_splash.png")
        super().__init__(pixmap)

        self.setWindowFlag(Qt.WindowType.FramelessWindowHint)
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint)

        # Progress bar
        self.progress = QProgressBar(self)
        self.progress.setGeometry(20, pixmap.height() - 40, pixmap.width() - 40, 20)
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.progress.setStyleSheet("""
            QProgressBar {
                background-color: rgba(255,255,255,40);
                color: white;
                border: 1px solid rgba(255,255,255,80);
                border-radius: 5px;
                text-align: center;
            }
            QProgressBar::chunk {
                background-color: rgba(255,255,255,180);
                border-radius: 5px;
            }
        """)

        # Status text
        self.message = "Starting..."
        self.setFont(QFont("Segoe UI", 11))

        # Fake loading animation
        self.timer = QTimer()
        self.timer.timeout.connect(self._update_progress)
        self.timer.start(20)

    def _update_progress(self):
        value = self.progress.value()
        if value < 100:
            self.progress.setValue(value + 1)
        else:
            self.timer.stop()

    def drawContents(self, painter: QPainter):
        painter.setPen(Qt.GlobalColor.white)
        painter.setFont(QFont("Segoe UI", 12))
        painter.drawText(self.rect(), Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignHCenter, self.message)
