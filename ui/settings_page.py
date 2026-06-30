from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QFileDialog
from core.settings import Settings

class SettingsPage(QWidget):
    def __init__(self):
        super().__init__()
        self.settings = Settings()

        layout = QVBoxLayout()

        title = QLabel("Settings")
        title.setStyleSheet("font-size: 22px; font-weight: bold;")
        layout.addWidget(title)

        pick_mc = QPushButton("Select Minecraft Folder")
        pick_mc.clicked.connect(self.pick_minecraft)
        layout.addWidget(pick_mc)

        self.setLayout(layout)

    def pick_minecraft(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Minecraft Folder")
        if folder:
            self.settings.data["minecraft_path"] = folder
            self.settings.save()
