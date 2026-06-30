import zipfile, os

def detect_conflicts(mod_folder):
    conflicts = []
    for mod in os.listdir(mod_folder):
        if mod.endswith(".jar"):
            with zipfile.ZipFile(os.path.join(mod_folder, mod)) as z:
                if "fabric.mod.json" in z.namelist() and "META-INF/mods.toml" in z.namelist():
                    conflicts.append(mod)
    return conflicts
