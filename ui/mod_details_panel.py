from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout, QPushButton, QTextEdit
from PySide6.QtGui import QPixmap
import requests
from io import BytesIO

class ModDetailsPanel(QWidget):
    def __init__(self, installer, api):
        super().__init__()
        self.installer = installer
        self.api = api

        self.layout = QVBoxLayout()
        self.setLayout(self.layout)

        self.image = QLabel()
        self.title = QLabel("Sselect a mod to see details")
        self.desc = QTextEdit()
        self.desc.setReadOnly(True)
        self.install_btn = QPushButton("Install Mod")
        self.install_btn.clicked.connect(self.install_mod)

        self.layout.addWidget(self.image)
        self.layout.addWidget(self.title)
        self.layout.addWidget(self.desc)
        self.layout.addWidget(self.install_btn)

        self.current_mod = None

    def load_mod(self, mod):
        self.current_mod = mod
        self.title.setText(mod["name"])
        self.desc.setText(mod["summary"])

        #load image
        img_url = mod["logo"]["url"]
        img_data = requests.get(img_url).content
        pixmap = QPixmap()
        pixmap.loadFromData(img_data)
        self.image.setPixmap(pixmap.scaledToWidth(200))

    def install_mod(self):
        if not self.current_mod:
            return
        
        files = self.api.get_mod_files(self.current_mod["id"])
        latest = files[0]

        self.installer.download_mod(latest["url"], latest["fileName"])
        self.installer.install_mod(latest["fileName"])
        