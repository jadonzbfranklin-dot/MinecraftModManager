import os, json

class Settings:
    def __init__(self):
        self.path = os.path.join(os.getenv("APPDATA"), "MinecraftModManager")
        self.file = os.path.join(self.path, "settings.json")

        if not os.path.exists(self.path):
            os.makedirs(self.path)

        if not os.path.exists(self.file):
            self.data = {
                "minecraft_path": "",
                "auto_update": True
            }
            self.save()
        else:
            self.load()

    def load(self):
        with open(self.file, "r") as f:
            self.data = json.load(f)

    def save(self):
        with open(self.file, "w") as f:
            json.dump(self.data, f, indent=4)
