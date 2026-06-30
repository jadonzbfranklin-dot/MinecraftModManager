import requests
from core.version import VERSION, UPDATE_URL, DOWNLOAD_URL
from PyQt6.QtWidgets import QMessageBox
import webbrowser

def check_for_updates():
    try:
        latest = requests.get(UPDATE_URL, timeout=5).text.strip()

        if latest != VERSION:
            reply = QMessageBox.question(
                None,
                "Update Available",
                f"A new version ({latest}) is available.\nDownload now?"
            )
            if reply:
                webbrowser.open(DOWNLOAD_URL)

    except Exception:
        # No internet or server down — silently ignore
        pass
