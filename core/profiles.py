import json
import os
from dataclasses import dataclass, asdict
from typing import List

PROFILES_PATH = os.path.expanduser("~/.minecraft_mod_manager_profiles.json")


@dataclass
class Profile:
    name: str
    mod_folder: str
    minecraft_version: str = "1.20.1"
    loader: str = "forge"  # or "fabric"


class ProfileManager:
    def __init__(self):
        self.profiles: List[Profile] = []
        self.load()

    def load(self):
        if os.path.isfile(PROFILES_PATH):
            try:
                with open(PROFILES_PATH, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self.profiles = [Profile(**p) for p in data]
            except Exception:
                self.profiles = []
        else:
            self.profiles = []

    def save(self):
        data = [asdict(p) for p in self.profiles]
        with open(PROFILES_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def add_profile(self, profile: Profile):
        self.profiles.append(profile)
        self.save()

    def remove_profile(self, name: str):
        self.profiles = [p for p in self.profiles if p.name != name]
        self.save()

    def get_profile(self, name: str) -> Profile | None:
        for p in self.profiles:
            if p.name == name:
                return p
        return None

    def list_profiles(self) -> List[Profile]:
        return self.profiles
