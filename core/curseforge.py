import requests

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
