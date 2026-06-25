"""Download and install fonts from Google Fonts."""

import os
import subprocess
import zipfile
import io
import urllib.request
from config import FONTS_DIR


FONT_URLS = {
    "Montserrat": "https://github.com/google/fonts/raw/main/ofl/montserrat/Montserrat%5Bwght%5D.ttf",
    "Cinzel": "https://github.com/google/fonts/raw/main/ofl/cinzel/Cinzel%5Bwght%5D.ttf",
}

# Direct download URLs for specific weights (more reliable)
FONT_DIRECT = {
    "Montserrat-ExtraBold.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/montserrat/static/Montserrat-ExtraBold.ttf",
    "Montserrat-Bold.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/montserrat/static/Montserrat-Bold.ttf",
    "Montserrat-SemiBold.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/montserrat/static/Montserrat-SemiBold.ttf",
    "Montserrat-Medium.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/montserrat/static/Montserrat-Medium.ttf",
    "Montserrat-Regular.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/montserrat/static/Montserrat-Regular.ttf",
    "Cinzel-SemiBold.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/cinzel/static/Cinzel-SemiBold.ttf",
    "Cinzel-Bold.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/cinzel/static/Cinzel-Bold.ttf",
    "Cinzel-Regular.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/cinzel/static/Cinzel-Regular.ttf",
}


def setup_fonts():
    """Download fonts and install to system."""
    os.makedirs(FONTS_DIR, exist_ok=True)

    for filename, url in FONT_DIRECT.items():
        dest = os.path.join(FONTS_DIR, filename)
        if os.path.exists(dest):
            print(f"  Font exists: {filename}")
            continue
        try:
            print(f"  Downloading {filename}...")
            urllib.request.urlretrieve(url, dest)
            print(f"  Saved: {filename}")
        except Exception as e:
            print(f"  Failed to download {filename}: {e}")

    # Install fonts to system (Linux)
    system_font_dir = os.path.expanduser("~/.local/share/fonts")
    os.makedirs(system_font_dir, exist_ok=True)

    for f in os.listdir(FONTS_DIR):
        if f.endswith(".ttf"):
            src = os.path.join(FONTS_DIR, f)
            dst = os.path.join(system_font_dir, f)
            if not os.path.exists(dst):
                import shutil
                shutil.copy2(src, dst)

    # Refresh font cache
    try:
        subprocess.run(["fc-cache", "-f", "-v"], capture_output=True, timeout=30)
        print("  Font cache refreshed.")
    except Exception:
        print("  Warning: Could not refresh font cache.")


def get_font_path(family: str, weight: str = "Regular") -> str:
    """Get path to a specific font file."""
    weight_map = {
        "800": "ExtraBold",
        "700": "Bold",
        "600": "SemiBold",
        "500": "Medium",
        "400": "Regular",
    }
    weight_name = weight_map.get(weight, weight)
    filename = f"{family}-{weight_name}.ttf"
    path = os.path.join(FONTS_DIR, filename)
    if os.path.exists(path):
        return path

    # Fallback: try system fonts
    system_path = os.path.expanduser(f"~/.local/share/fonts/{filename}")
    if os.path.exists(system_path):
        return system_path

    return None


if __name__ == "__main__":
    print("Setting up fonts...")
    setup_fonts()
    print("Done.")
