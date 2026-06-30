import os
import shutil
from core.conflict_detector import detect_conflicts

conflicts = detect_conflicts(self.config.get_mod_folder())
if conflicts:
    QMessageBox.warning(self, "Mod Conflicts", "\n".join(conflicts))

class ModManager:
    def __init__(self, mod_folder: str):
        self.mod_folder = mod_folder

    def scan_mods(self):
        if not os.path.isdir(self.mod_folder):
            return []
        return [
            f for f in os.listdir(self.mod_folder)
            if f.lower().endswith((".jar", ".zip"))
        ]

    def install_mod(self, source_path: str):
        if not os.path.isfile(source_path):
            raise FileNotFoundError(source_path)

        os.makedirs(self.mod_folder, exist_ok=True)
        dest = os.path.join(self.mod_folder, os.path.basename(source_path))
        shutil.copy2(source_path, dest)
        return dest
import json
import os

CONFIG_PATH = os.path.expanduser("~/.minecraft_mod_manager_config.json")

class Config:
    def __init__(self):
        self.mod_folder = "C:/Minecraft/Mods"
        self.load()

    def load(self):
        if os.path.isfile(CONFIG_PATH):
            try:
                with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self.mod_folder = data.get("mod_folder", self.mod_folder)
            except Exception:
                pass

    def save(self):
        data = {"mod_folder": self.mod_folder}
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def set_mod_folder(self, path: str):
        self.mod_folder = path
        self.save()

    def get_mod_folder(self):
        return self.mod_folder
