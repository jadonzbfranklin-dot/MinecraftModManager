import json
import os
import requests


CONFIG_PATH = os.path.expanduser("~/.minecraft_mod_manager_config.json")

class Config:
    def __init__(self):
        # Default values
        self.mod_folder = "C:/Minecraft/Mods"
        self.active_profile = None
        self.curseforge_api_key = "$2a$10$IoTuwTBTcsS/Z76CGbc24ucefiBHrbLgChmpYOGYoZGnlPSzi2b.O"

        # Load saved values
        self.load()

    def load(self):
        if os.path.isfile(CONFIG_PATH):
            try:
                with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                    data = json.load(f)

                self.mod_folder = data.get("mod_folder", self.mod_folder)
                self.active_profile = data.get("active_profile", self.active_profile)
                self.curseforge_api_key = data.get("curseforge_api_key", self.curseforge_api_key)

            except Exception:
                pass

    def save(self):
        data = {
            "mod_folder": self.mod_folder,
            "active_profile": self.active_profile,
            "curseforge_api_key": self.curseforge_api_key
        }

        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def set_mod_folder(self, path: str):
        self.mod_folder = path
        self.save()

    def get_mod_folder(self):
        return self.mod_folder

    def set_active_profile(self, name: str | None):
        self.active_profile = name
        self.save()

    def set_curseforge_api_key(self, key: str):
        self.curseforge_api_key = key
        self.save()


class CurseForgeClient:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.curseforge.com"

    def _headers(self):
        return {
            "x-api-key": self.api_key,
            "Accept": "application/json",
        }

    def search_mods(self, query: str, game_id: int = 432):  # 432 = Minecraft
        url = f"{self.base_url}/v1/mods/search"
        params = {
            "gameId": game_id,
            "searchFilter": query,
            "pageSize": 20,
        }
        resp = requests.get(url, headers=self._headers(), params=params)
        resp.raise_for_status()
        return resp.json().get("data", [])

    def get_mod_files(self, mod_id: int):
        url = f"{self.base_url}/v1/mods/{mod_id}/files"
        resp = requests.get(url, headers=self._headers())
        resp.raise_for_status()
        return resp.json().get("data", [])

    def get_file_download_url(self, mod_id: int, file_id: int):
        url = f"{self.base_url}/v1/mods/{mod_id}/files/{file_id}/download-url"
        resp = requests.get(url, headers=self._headers())
        resp.raise_for_status()
        return resp.json().get("data")
