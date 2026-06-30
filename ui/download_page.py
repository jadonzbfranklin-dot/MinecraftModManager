import os
import zipfile
import requests

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QPushButton, QLineEdit,
    QLabel, QListWidget, QProgressBar, QMessageBox
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal

from core.config import Config
from core.curseforge import CurseForgeAPI


# ------------------------------
# Worker Thread for Downloads
# ------------------------------
class DownloadWorker(QThread):
    progress = pyqtSignal(int)
    finished = pyqtSignal(str)
    error = pyqtSignal(str)

    def __init__(self, url, output_path):
        super().__init__()
        self.url = url
        self.output_path = output_path

    def run(self):
        try:
            response = requests.get(self.url, stream=True)
            total = int(response.headers.get("content-length", 0))
            downloaded = 0

            with open(self.output_path, "wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        if total > 0:
                            percent = int((downloaded / total) * 100)
                            self.progress.emit(percent)

            self.finished.emit(self.output_path)

        except Exception as e:
            self.error.emit(str(e))


# ------------------------------
# Main Downloads Page
# ------------------------------
class DownloadsPage(QWidget):
    def __init__(self):
        super().__init__()

        self.config = Config()
        self.api = CurseForgeAPI()

        layout = QVBoxLayout()

        # Title
        title = QLabel("Downloads")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 22px; font-weight: bold;")
        layout.addWidget(title)

        # Search bar
        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("Search CurseForge mods or modpacks...")
        layout.addWidget(self.search_box)

        # Search button
        search_btn = QPushButton("Search")
        search_btn.clicked.connect(self.search_items)
        layout.addWidget(search_btn)

        # Results list
        self.results_list = QListWidget()
        layout.addWidget(self.results_list)

        # Download mod button
        download_mod_btn = QPushButton("Download Selected Mod")
        download_mod_btn.clicked.connect(self.download_mod)
        layout.addWidget(download_mod_btn)

        # Download modpack button
        download_pack_btn = QPushButton("Download Selected Modpack")
        download_pack_btn.clicked.connect(self.download_modpack)
        layout.addWidget(download_pack_btn)

        # Progress bar
        self.progress = QProgressBar()
        self.progress.setValue(0)
        layout.addWidget(self.progress)

        self.setLayout(layout)

    # ------------------------------
    # Search Mods/Modpacks
    # ------------------------------
    def search_items(self):
        query = self.search_box.text().strip()
        if not query:
            QMessageBox.warning(self, "Error", "Enter a search term.")
            return

        results = self.api.search_mods(query)
        self.results_list.clear()

        for mod in results:
            self.results_list.addItem(f"{mod['name']} (ID: {mod['id']})")

        if not results:
            self.results_list.addItem("No results found.")

    # ------------------------------
    # Download Mod
    # ------------------------------
    def download_mod(self):
        item = self.results_list.currentItem()
        if not item:
            QMessageBox.warning(self, "Error", "Select a mod.")
            return

        mod_id = int(item.text().split("ID: ")[1].replace(")", ""))

        files = self.api.get_mod_files(mod_id)
        if not files:
            QMessageBox.warning(self, "Error", "No files found for this mod.")
            return

        latest = files[0]
        url = latest["downloadUrl"]

        output_path = os.path.join(self.config.mod_folder, latest["fileName"])

        self.start_download(url, output_path)

    # ------------------------------
    # Download Modpack
    # ------------------------------
    def download_modpack(self):
        item = self.results_list.currentItem()
        if not item:
            QMessageBox.warning(self, "Error", "Select a modpack.")
            return

        mod_id = int(item.text().split("ID: ")[1].replace(")", ""))

        files = self.api.get_mod_files(mod_id)
        if not files:
            QMessageBox.warning(self, "Error", "No files found for this modpack.")
            return

        latest = files[0]
        url = latest["downloadUrl"]

        output_path = os.path.join(self.config.mod_folder, latest["fileName"])

        self.start_download(url, output_path)

    # ------------------------------
    # Start Download Thread
    # ------------------------------
    def start_download(self, url, output_path):
        self.progress.setValue(0)

        self.worker = DownloadWorker(url, output_path)
        self.worker.progress.connect(self.progress.setValue)
        self.worker.finished.connect(self.download_finished)
        self.worker.error.connect(self.download_error)
        self.worker.start()

    # ------------------------------
    # Download Finished
    # ------------------------------
    def download_finished(self, path):
        if path.endswith(".zip"):
            self.extract_modpack(path)

        QMessageBox.information(self, "Done", f"Downloaded:\n{path}")

    # ------------------------------
    # Download Error
    # ------------------------------
    def download_error(self, msg):
        QMessageBox.critical(self, "Error", msg)

    # ------------------------------
    # Extract Modpack
    # ------------------------------
    def extract_modpack(self, zip_path):
        try:
            with zipfile.ZipFile(zip_path, "r") as z:
                z.extractall(self.config.mod_folder)

            QMessageBox.information(self, "Modpack Installed", "Modpack extracted successfully!")

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to extract modpack:\n{e}")
