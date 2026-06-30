from ui.downloads_page import DownloadsPage
from ui.modpack_creator import ModpackCreator
from core.updater import check_for_updates

try:
    from PyQt6.QtWidgets import (
        QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
        QLabel, QPushButton, QListWidget, QFileDialog,
        QProgressBar, QStackedWidget, QLineEdit
    )
    from PyQt6.QtGui import QIcon
    from PyQt6.QtCore import Qt
except ImportError:
    try:
        from PySide6.QtWidgets import (
            QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
            QLabel, QPushButton, QListWidget, QFileDialog,
            QProgressBar, QStackedWidget, QLineEdit
        )
        from PySide6.QtGui import QIcon
        from PySide6.QtCore import Qt
    except ImportError:
        from PyQt5.QtWidgets import (
            QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
            QLabel, QPushButton, QListWidget, QFileDialog,
            QProgressBar, QStackedWidget, QLineEdit
        )
        from PyQt5.QtGui import QIcon
        from PyQt5.QtCore import Qt

from ..core.config import Config
from ..core.mods import ModManager
from ..core.profiles import ProfileManager, Profile
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel

class AboutPage(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout()

        title = QLabel("About Minecraft Mod Manager")
        title.setStyleSheet("font-size: 22px; font-weight: bold;")
        layout.addWidget(title)

        info = QLabel(
            "Version 1.0.0\n\n"
            "Created by Jadon\n\n"
            "A lightweight personal-use launcher designed to simplify mod management,\n"
            "modpack creation, and Minecraft launching. Includes CurseForge downloads,\n"
            "mod conflict detection, and a clean PyQt6 interface.\n\n"
            "This project is not affiliated with Mojang, Microsoft, or CurseForge."
        )
        info.setStyleSheet("font-size: 14px;")
        layout.addWidget(info)

        self.setLayout(layout)



class ProfilesPage(QWidget):
    def __init__(self, config: Config):
        super().__init__()
        self.config = config
        self.manager = ProfileManager()

        layout = QVBoxLayout()

        self.list = QListWidget()
        self.refresh_list()

        form_row1 = QHBoxLayout()
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Profile name")

        self.folder_edit = QLineEdit()
        self.folder_edit.setPlaceholderText("Mod folder")

        self.browse_btn = QPushButton("Browse...")
        form_row1.addWidget(self.name_edit)
        form_row1.addWidget(self.folder_edit)
        form_row1.addWidget(self.browse_btn)

        form_row2 = QHBoxLayout()
        self.add_btn = QPushButton("Add Profile")
        self.remove_btn = QPushButton("Remove Selected")
        self.set_active_btn = QPushButton("Set Active")
        form_row2.addWidget(self.add_btn)
        form_row2.addWidget(self.remove_btn)
        form_row2.addWidget(self.set_active_btn)

        layout.addWidget(QLabel("Profiles"))
        layout.addWidget(self.list)
        layout.addLayout(form_row1)
        layout.addLayout(form_row2)

        self.setLayout(layout)

        self.browse_btn.clicked.connect(self.browse_folder)
        self.add_btn.clicked.connect(self.add_profile)
        self.remove_btn.clicked.connect(self.remove_selected)
        self.set_active_btn.clicked.connect(self.set_active)

    def refresh_list(self):
        self.list.clear()
        for p in self.manager.list_profiles():
            active_mark = " (active)" if p.name == self.config.active_profile else ""
            self.list.addItem(f"{p.name} - {p.mod_folder}{active_mark}")

    def browse_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Mod Folder")
        if folder:
            self.folder_edit.setText(folder)

    def add_profile(self):
        name = self.name_edit.text().strip()
        folder = self.folder_edit.text().strip()
        if not name or not folder:
            return
        profile = Profile(name=name, mod_folder=folder)
        self.manager.add_profile(profile)
        self.refresh_list()

    def remove_selected(self):
        item = self.list.currentItem()
        if not item:
            return
        text = item.text()
        name = text.split(" - ")[0]
        self.manager.remove_profile(name)
        if self.config.active_profile == name:
            self.config.set_active_profile(None)
        self.refresh_list()

    def set_active(self):
        item = self.list.currentItem()
        if not item:
            return
        text = item.text()
        name = text.split(" - ")[0]
        self.config.set_active_profile(name)
        # also update mod_folder to match profile
        profile = self.manager.get_profile(name)
        if profile:
            self.config.set_mod_folder(profile.mod_folder)
        self.refresh_list()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        check_for_updates()

        self.setWindowTitle("Minecraft Mod Manager")
        self.setMinimumSize(600, 400)
        self.setWindowIcon(QIcon("assets/icons/app.ico"))

        # Load config
        self.config = Config()

        # UI Setup
        central = QWidget()
        layout = QVBoxLayout()

        title = QLabel("Minecraft Mod Manager")
        title.setStyleSheet("font-size: 24px; font-weight: bold;")

        btn = QPushButton("Load Mods")
        btn.clicked.connect(self.load_mods)

        layout.addWidget(title)
        layout.addWidget(btn)

        central.setLayout(layout)
        self.setCentralWidget(central)

    

    def load_mods(self):
        print("Loading mods...")



class ModsPage(QWidget):
    def __init__(self, config: Config):
        super().__init__()
        self.config = config
        self.manager = ModManager(self.config.get_mod_folder())

        layout = QVBoxLayout()

        self.info = QLabel(f"Mod folder: {self.config.get_mod_folder()}")
        self.list = QListWidget()
        self.progress = QProgressBar()
        self.progress.setVisible(False)

        btn_row = QHBoxLayout()
        self.scan_btn = QPushButton("Scan Mods")
        self.install_btn = QPushButton("Install Mod (Browse)")
        btn_row.addWidget(self.scan_btn)
        btn_row.addWidget(self.install_btn)

        layout.addWidget(self.info)
        layout.addLayout(btn_row)
        layout.addWidget(self.list)
        layout.addWidget(self.progress)

        self.setLayout(layout)

        self.scan_btn.clicked.connect(self.scan_mods)
        self.install_btn.clicked.connect(self.install_mod_browse)

        # drag-and-drop
        self.setAcceptDrops(True)

    def scan_mods(self):
        self.list.clear()
        mods = self.manager.scan_mods()
        if not mods:
            self.list.addItem("No mods found.")
        else:
            for m in mods:
                self.list.addItem(m)

    def install_mod_browse(self):
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Mod File",
            "",
            "Mod Files (*.jar *.zip);;All Files (*)"
        )
        if not path:
            return
        self.install_mod(path)

    def install_mod(self, path: str):
        self.progress.setVisible(True)
        self.progress.setValue(0)
        try:
            dest = self.manager.install_mod(path)
            self.progress.setValue(100)
            self.list.addItem(f"Installed: {dest}")
        except Exception as e:
            self.list.addItem(f"Error: {e}")
        finally:
            self.progress.setVisible(False)

    # drag-and-drop handlers
    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            event.ignore()

    def dropEvent(self, event):
        for url in event.mimeData().urls():
            path = url.toLocalFile()
            if path.lower().endswith((".jar", ".zip")):
                self.install_mod(path)
        event.acceptProposedAction()


class SettingsPage(QWidget):
    def __init__(self, config: Config):
        super().__init__()
        self.config = config

        layout = QVBoxLayout()

        self.label = QLabel("Mod folder:")
        self.path_edit = QLineEdit(self.config.get_mod_folder())
        self.browse_btn = QPushButton("Browse...")
        self.save_btn = QPushButton("Save")

        row = QHBoxLayout()
        row.addWidget(self.path_edit)
        row.addWidget(self.browse_btn)

        layout.addWidget(self.label)
        layout.addLayout(row)
        layout.addWidget(self.save_btn)

        self.setLayout(layout)

        self.browse_btn.clicked.connect(self.browse_folder)
        self.save_btn.clicked.connect(self.save_settings)

    def browse_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Mod Folder")
        if folder:
            self.path_edit.setText(folder)

    def save_settings(self):
        self.config.set_mod_folder(self.path_edit.text())

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Minecraft Mod Manager")
        self.setMinimumSize(800, 500)
        self.setWindowIcon(QIcon("assets/icons/app.ico"))

        self.config = Config()

        self.stack = QStackedWidget()
        self.modpack_creator_page = ModpackCreator()
        self.mods_page = ModsPage(self.config)
        self.settings_page = SettingsPage(self.config)
        self.about_page = AboutPage()
        self.stack.addWidget(self.about_page)

        self.about_btn = QPushButton("About")
        self.about_btn.clicked.connect(lambda: self.stack.setCurrentWidget(self.about_page))
        nav.addWidget(self.about_btn)


        self.creator_btn = QPushButton("Create Modpack")
        self.creator_btn.clicked.connect(lambda: self.stack.setCurrentWidget(self.modpack_creator_page))
        self.play_page = PlayPage()
        self.stack.addWidget(self.play_page)

        self.play_btn = QPushButton("Play")
        self.play_btn.clicked.connect(lambda: self.stack.setCurrentWidget(self.play_page))
        nav.addWidget(self.play_btn)



        self.stack.addWidget(self.mods_page)      # index 0
        self.stack.addWidget(self.modpack_creator_page)  # index 1
        self.stack.addWidget(self.settings_page)  # index 2

        container = QWidget()
        layout = QVBoxLayout()

        nav = QHBoxLayout()
        self.mods_btn = QPushButton("Mods")
        self.modpack_btn = QPushButton("Modpack Creator")
        self.settings_btn = QPushButton("Settings")
        nav.addWidget(self.mods_btn)
        nav.addWidget(self.modpack_btn)
        nav.addWidget(self.settings_btn)
        nav.addWidget(self.creator_btn)

        layout.addLayout(nav)
        layout.addWidget(self.stack)

        container.setLayout(layout)
        self.setCentralWidget(container)

        self.mods_btn.clicked.connect(lambda: self.stack.setCurrentIndex(0))
        self.modpack_btn.clicked.connect(lambda: self.stack.setCurrentIndex(1))
        self.settings_btn.clicked.connect(lambda: self.stack.setCurrentIndex(2))
        from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QListWidget, QProgressBar
)
from minecraft_mod_manager.core.config import Config
from minecraft_mod_manager.core.curseforge import CurseForgeClient
from minecraft_mod_manager.core.mods import ModManager
import os
import requests


class CurseForgePage(QWidget):
    import requests
    def __init__(self, config: Config):
        super().__init__()
        self.config = config
        self.client = None
        self.manager = ModManager(self.config.get_mod_folder())

        layout = QVBoxLayout()

        self.info = QLabel("CurseForge import")
        self.api_label = QLabel("API key (set in Settings):")
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Search mods...")
        self.search_btn = QPushButton("Search")
        self.list = QListWidget()
        self.import_btn = QPushButton("Import Selected")
        self.progress = QProgressBar()
        self.progress.setVisible(False)

        top_row = QHBoxLayout()
        top_row.addWidget(self.search_edit)
        top_row.addWidget(self.search_btn)

        layout.addWidget(self.info)
        layout.addWidget(self.api_label)
        layout.addLayout(top_row)
        layout.addWidget(self.list)
        layout.addWidget(self.import_btn)
        layout.addWidget(self.progress)

        self.setLayout(layout)

        self.search_btn.clicked.connect(self.search_mods)
        self.import_btn.clicked.connect(self.import_selected)

    def ensure_client(self):
        if not self.config.curseforge_api_key:
            self.list.clear()
            self.list.addItem("Set CurseForge API key in Settings first.")
            return False
        self.client = CurseForgeClient(self.config.curseforge_api_key)
        return True

    def search_mods(self):
        if not self.ensure_client():
            return
        query = self.search_edit.text().strip()
        if not query:
            return
        self.list.clear()
        self.progress.setVisible(True)
        self.progress.setValue(0)
        try:
            mods = self.client.search_mods(query)
            if not mods:
                self.list.addItem("No results.")
            else:
                for m in mods:
                    self.list.addItem(f"{m['id']} - {m['name']}")
            self.progress.setValue(100)
        except Exception as e:
            self.list.addItem(f"Error: {e}")
        finally:
            self.progress.setVisible(False)

    def import_selected(self):
        if not self.ensure_client():
            return
        item = self.list.currentItem()
        if not item:
            return
        text = item.text()
        mod_id = int(text.split(" - ")[0])

        self.progress.setVisible(True)
        self.progress.setValue(0)
        try:
            files = self.client.get_mod_files(mod_id)
            if not files:
                self.list.addItem("No files for this mod.")
                return
            # naive: pick first file
            file = files[0]
            file_id = file["id"]
            url = self.client.get_file_download_url(mod_id, file_id)

            # download to temp, then install
            resp = requests.get(url, stream=True)
            resp.raise_for_status()
            filename = os.path.basename(url.split("?")[0])
            temp_path = os.path.join(os.path.expanduser("~"), "Downloads", filename)

            with open(temp_path, "wb") as f:
                for chunk in resp.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)

            self.manager.install_mod(temp_path)
            self.progress.setValue(100)
            self.list.addItem(f"Imported: {filename}")
        except Exception as e:
            self.list.addItem(f"Error: {e}")
        finally:
            self.progress.setVisible(False)

class SettingsPage(QWidget):
    def __init__(self, config: Config):
        super().__init__()
        self.config = config

        layout = QVBoxLayout()

        self.label = QLabel("Mod folder:")
        self.path_edit = QLineEdit(self.config.get_mod_folder())
        self.browse_btn = QPushButton("Browse...")
        self.save_btn = QPushButton("Save")

        row = QHBoxLayout()
        row.addWidget(self.path_edit)
        row.addWidget(self.browse_btn)

        # CurseForge API key
        self.api_label = QLabel("CurseForge API key:")
        self.api_edit = QLineEdit(self.config.curseforge_api_key)

        layout.addWidget(self.label)
        layout.addLayout(row)
        layout.addWidget(self.api_label)
        layout.addWidget(self.api_edit)
        layout.addWidget(self.save_btn)

        self.setLayout(layout)

        self.browse_btn.clicked.connect(self.browse_folder)
        self.save_btn.clicked.connect(self.save_settings)

    def browse_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Mod Folder")
        if folder:
            self.path_edit.setText(folder)

    def save_settings(self):
        self.config.set_mod_folder(self.path_edit.text())
        self.config.set_curseforge_api_key(self.api_edit.text())

from PyQt6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QStackedWidget
from PyQt6.QtGui import QIcon
from minecraft_mod_manager.core.config import Config
from .main_window import ModsPage, SettingsPage, ProfilesPage, CurseForgePage  # adjust imports if needed

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Minecraft Mod Manager")
        self.setMinimumSize(900, 600)
        self.setWindowIcon(QIcon("assets/icons/app.ico"))

        self.config = Config()

        self.stack = QStackedWidget()
        self.mods_page = ModsPage(self.config)
        self.settings_page = SettingsPage(self.config)
        self.profiles_page = ProfilesPage(self.config)
        self.curseforge_page = CurseForgePage(self.config)
        self.downloads_page = DownloadsPage()


        self.stack.addWidget(self.mods_page)       # 0
        self.stack.addWidget(self.settings_page)   # 1
        self.stack.addWidget(self.profiles_page)   # 2
        self.stack.addWidget(self.curseforge_page) # 3
        self.stack.addWidget(self.downloads_page) # 4

        container = QWidget()
        layout = QVBoxLayout()

        nav = QHBoxLayout()
        self.mods_btn = QPushButton("Mods")
        self.settings_btn = QPushButton("Settings")
        self.profiles_btn = QPushButton("Profiles")
        self.curseforge_btn = QPushButton("CurseForge")
        self.downloads_btn = QPushButton("Downloads")
        self.downloads_btn.clicked.connect(lambda: self.stack.setCurrentWidget(self.downloads_page))
        nav.addWidget(self.mods_btn)
        nav.addWidget(self.settings_btn)
        nav.addWidget(self.profiles_btn)
        nav.addWidget(self.curseforge_btn)
        nav.addWidget(self.downloads_btn)

        layout.addLayout(nav)
        layout.addWidget(self.stack)

        container.setLayout(layout)
        self.setCentralWidget(container)

        self.mods_btn.clicked.connect(lambda: self.stack.setCurrentIndex(0))
        self.settings_btn.clicked.connect(lambda: self.stack.setCurrentIndex(1))
        self.profiles_btn.clicked.connect(lambda: self.stack.setCurrentIndex(2))
        self.curseforge_btn.clicked.connect(lambda: self.stack.setCurrentIndex(3))

