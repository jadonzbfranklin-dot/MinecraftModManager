import os
import json
import zipfile

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QLineEdit, QTextEdit,
    QListWidget, QPushButton, QFileDialog, QMessageBox
)

from core.config import Config


class ModpackCreator(QWidget):
    def __init__(self):
        super().__init__()

        self.config = Config()
        self.selected_zip = None
        self.manifest = None

        layout = QVBoxLayout()

        # ------------------------------
        # Title
        # ------------------------------
        title = QLabel("Modpack Creator / Importer")
        title.setStyleSheet("font-size: 22px; font-weight: bold; margin-bottom: 10px;")
        layout.addWidget(title)

        # ------------------------------
        # Modpack Creation Fields
        # ------------------------------
        section_create = QLabel("Create Modpack")
        section_create.setStyleSheet("font-size: 18px; font-weight: bold; margin-top: 10px;")
        layout.addWidget(section_create)

        self.name_field = QLineEdit()
        self.name_field.setPlaceholderText("Modpack Name")
        layout.addWidget(self.name_field)

        self.version_field = QLineEdit()
        self.version_field.setPlaceholderText("Minecraft Version (e.g., 1.20.1)")
        layout.addWidget(self.version_field)

        self.loader_field = QLineEdit()
        self.loader_field.setPlaceholderText("Loader (Forge / Fabric)")
        layout.addWidget(self.loader_field)

        self.desc_field = QTextEdit()
        self.desc_field.setPlaceholderText("Description")
        layout.addWidget(self.desc_field)

        # ------------------------------
        # Installed Mods List
        # ------------------------------
        mods_label = QLabel("Installed Mods")
        mods_label.setStyleSheet("font-weight: bold;")
        layout.addWidget(mods_label)

        self.mod_list = QListWidget()
        layout.addWidget(self.mod_list)

        self.load_mods()

        # Export button
        export_btn = QPushButton("Export Modpack")
        export_btn.clicked.connect(self.export_modpack)
        layout.addWidget(export_btn)

        # ------------------------------
        # Import Section
        # ------------------------------
        section_import = QLabel("Import Modpack")
        section_import.setStyleSheet("font-size: 18px; font-weight: bold; margin-top: 20px;")
        layout.addWidget(section_import)

        self.select_btn = QPushButton("Select Modpack (.zip)")
        self.select_btn.clicked.connect(self.select_modpack)
        layout.addWidget(self.select_btn)

        self.info_list = QListWidget()
        layout.addWidget(self.info_list)

        self.import_btn = QPushButton("Import Modpack")
        self.import_btn.clicked.connect(self.import_modpack)
        layout.addWidget(self.import_btn)

        self.setLayout(layout)

    # ------------------------------
    # Load installed mods
    # ------------------------------
    def load_mods(self):
        mod_folder = self.config.get_mod_folder()

        if not os.path.exists(mod_folder):
            os.makedirs(mod_folder)

        self.mod_list.clear()

        for file in os.listdir(mod_folder):
            if file.endswith(".jar"):
                self.mod_list.addItem(file)

    # ------------------------------
    # Export modpack
    # ------------------------------
    def export_modpack(self):
        name = self.name_field.text().strip()
        mc_version = self.version_field.text().strip()
        loader = self.loader_field.text().strip()
        desc = self.desc_field.toPlainText().strip()

        selected_mods = [item.text() for item in self.mod_list.selectedItems()]

        # Validation
        if not name:
            QMessageBox.warning(self, "Error", "Modpack needs a name.")
            return

        if not mc_version:
            QMessageBox.warning(self, "Error", "Minecraft version is required.")
            return

        if not loader:
            QMessageBox.warning(self, "Error", "Loader (Forge/Fabric) is required.")
            return

        if not selected_mods:
            QMessageBox.warning(self, "Error", "Select at least one mod.")
            return

        save_path, _ = QFileDialog.getSaveFileName(
            self, "Save Modpack", f"{name}.zip", "Zip Files (*.zip)"
        )

        if not save_path:
            return

        manifest = {
            "name": name,
            "description": desc,
            "minecraftVersion": mc_version,
            "loader": loader,
            "mods": selected_mods
        }

        mod_folder = self.config.get_mod_folder()

        try:
            with zipfile.ZipFile(save_path, "w") as zipf:
                zipf.writestr("manifest.json", json.dumps(manifest, indent=4))

                for mod in selected_mods:
                    zipf.write(os.path.join(mod_folder, mod), f"mods/{mod}")

            QMessageBox.information(self, "Success", "Modpack exported successfully!")

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to export modpack:\n{e}")

    # ------------------------------
    # Select modpack zip
    # ------------------------------
    def select_modpack(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select Modpack", "", "Zip Files (*.zip)"
        )

        if not path:
            return

        self.selected_zip = path

        try:
            with zipfile.ZipFile(path, "r") as z:
                if "manifest.json" not in z.namelist():
                    raise Exception("manifest.json missing from modpack")

                manifest_data = z.read("manifest.json")
                self.manifest = json.loads(manifest_data)

            # Show manifest info
            self.info_list.clear()
            self.info_list.addItem(f"Name: {self.manifest['name']}")
            self.info_list.addItem(f"Description: {self.manifest['description']}")
            self.info_list.addItem(f"Minecraft Version: {self.manifest['minecraftVersion']}")
            self.info_list.addItem(f"Loader: {self.manifest['loader']}")
            self.info_list.addItem("Mods:")
            for mod in self.manifest["mods"]:
                self.info_list.addItem(f" - {mod}")

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Invalid modpack:\n{e}")

    # ------------------------------
    # Import modpack
    # ------------------------------
    def import_modpack(self):
        if not self.selected_zip or not self.manifest:
            QMessageBox.warning(self, "Error", "Select a modpack first.")
            return

        mod_folder = self.config.get_mod_folder()

        try:
            with zipfile.ZipFile(self.selected_zip, "r") as z:
                z.extractall(mod_folder)

            QMessageBox.information(self, "Success", "Modpack imported successfully!")

            # Reload mod list after import
            self.load_mods()

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to import modpack:\n{e}")
