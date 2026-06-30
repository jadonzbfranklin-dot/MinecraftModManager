import subprocess
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QPushButton
from core.settings import Settings

class PlayPage(QWidget):
    def __init__(self):
        super().__init__()
        self.settings = Settings()

        layout = QVBoxLayout()

        play_btn = QPushButton("Play Minecraft")
        play_btn.clicked.connect(self.launch_mc)
        layout.addWidget(play_btn)

        self.setLayout(layout)

    def launch_mc(self):
        mc = self.settings.data["minecraft_path"]
        if mc:
            subprocess.Popen([mc + "\\minecraft.exe"])
