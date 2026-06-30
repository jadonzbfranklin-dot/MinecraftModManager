from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QListWidget,
    QPushButton, QLineEdit, QMessageBox
)
import os
import shutil

class ProfileManager(QWidget):
    def __init__(self, config):
        super().__init__()
        self.config = config

        self.setWindowTitle("Profile Manager")
        self.setMinimumSize(400, 400)

        layout = QVBoxLayout()
        self.setLayout(layout)

        layout.addWidget(QLabel("Profiles"))

        self.list = QListWidget()
        layout.addWidget(self.list)

        self.load_profiles()

        self.name_field = QLineEdit()
        self.name_field.setPlaceholderText("New profile name")
        layout.addWidget(self.name_field)

        create_btn = QPushButton("Create Profile")
        create_btn.clicked.connect(self.create_profile)
        layout.addWidget(create_btn)

        switch_btn = QPushButton("Switch to Selected")
        switch_btn.clicked.connect(self.switch_profile)
        layout.addWidget(switch_btn)

        delete_btn = QPushButton("Delete Selected")
        delete_btn.clicked.connect(self.delete_profile)
        layout.addWidget(delete_btn)

    def load_profiles(self):
        self.list.clear()
        os.makedirs("profiles", exist_ok=True)
        for folder in os.listdir("profiles"):
            self.list.addItem(folder)

    def create_profile(self):
        name = self.name_field.text().strip()
        if not name:
            return

        path = os.path.join("profiles", name)
        if os.path.exists(path):
            QMessageBox.warning(self, "Error", "Profile already exists")
            return

        os.makedirs(os.path.join(path, "mods"), exist_ok=True)

        # default config
        with open(os.path.join(path, "config.json"), "w") as f:
            f.write('{"minecraft_version": "1.20.1", "loader": "Forge"}')

        self.load_profiles()

    def switch_profile(self):
        item = self.list.currentItem()
        if not item:
            return

        self.config.set_active_profile(item.text())
        QMessageBox.information(self, "Switched", f"Active profile: {item.text()}")

    def delete_profile(self):
        item = self.list.currentItem()
        if not item:
            return

        name = item.text()
        if name == "default":
            QMessageBox.warning(self, "Error", "Cannot delete default profile")
            return

        shutil.rmtree(os.path.join("profiles", name))
        self.load_profiles()
