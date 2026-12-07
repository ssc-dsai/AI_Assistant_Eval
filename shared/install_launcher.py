#!/usr/bin/env python3
"""Allow the side panel to start the mock tool server on this computer. Standard library only.

  python3 shared/install_launcher.py             install for Chrome, Edge and Chromium of this user
  python3 shared/install_launcher.py --remove    take it away again
  python3 shared/install_launcher.py --dir DIR   write only to this NativeMessagingHosts directory (macOS, Linux)

It tells the browser that one extension, the side panel of this project, may start shared/panel_launcher.py.
That script can only run shared/mock_tools.py of this project on 127.0.0.1. Nothing is installed outside your user account.
If you move the project or change Python, run this again.
"""
import argparse
import base64
import hashlib
import json
import os
import stat
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME = "assistant_eval.mock_server"          # extension/mock.js uses the same name
HOME = Path.home()
PLACES = {
    "darwin": [HOME / "Library/Application Support" / p / "NativeMessagingHosts" for p in ("Google/Chrome", "Microsoft Edge", "Chromium")],
    "linux": [HOME / ".config" / p / "NativeMessagingHosts" for p in ("google-chrome", "microsoft-edge", "chromium")],
}
KEYS = [rf"Software\Google\Chrome\NativeMessagingHosts\{NAME}", rf"Software\Microsoft\Edge\NativeMessagingHosts\{NAME}", rf"Software\Chromium\NativeMessagingHosts\{NAME}"]


def extension_id():
    """The browser derives the ID of the extension from the key in its manifest."""
    key = json.loads((ROOT / "extension/manifest.json").read_text())["key"]
    return hashlib.sha256(base64.b64decode(key)).hexdigest()[:32].translate(str.maketrans("0123456789abcdef", "abcdefghijklmnop"))


def wrapper():
    """A small file that starts the launcher with this Python. The browser gives its helpers almost no PATH."""
    folder = ROOT / "shared" / ".launcher"
    folder.mkdir(exist_ok=True)
    launcher = ROOT / "shared" / "panel_launcher.py"
    if os.name == "nt":
        path = folder / "launcher.bat"
        path.write_text(f'@echo off\r\n"{sys.executable}" "{launcher}"\r\n')
    else:
        path = folder / "launcher.sh"
        path.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{launcher}"\n')
        path.chmod(path.stat().st_mode | stat.S_IXUSR)
    return path


def manifest():
    return json.dumps({"name": NAME, "description": "Starts the mock tool server for the assistant evaluation panel", "path": str(wrapper()), "type": "stdio",
                       "allowed_origins": [f"chrome-extension://{extension_id()}/"]}, indent=2)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--remove", action="store_true")
    p.add_argument("--dir", type=Path, help="a NativeMessagingHosts directory, for a browser profile in an unusual place")
    a = p.parse_args()
    if os.name == "nt" and not a.dir:
        import winreg
        file = ROOT / "shared" / ".launcher" / f"{NAME}.json"
        if not a.remove:
            text = manifest()
            file.write_text(text)
        for key in KEYS:
            if a.remove:
                try:
                    winreg.DeleteKey(winreg.HKEY_CURRENT_USER, key)
                    print(f"removed HKCU\\{key}")
                except FileNotFoundError:
                    pass
            else:
                winreg.SetValue(winreg.HKEY_CURRENT_USER, key, winreg.REG_SZ, str(file))
                print(f"HKCU\\{key} -> {file}")
    else:
        places = [a.dir] if a.dir else PLACES.get(sys.platform)
        if not places:
            sys.exit(f"Unknown platform {sys.platform}. Use --dir with the NativeMessagingHosts directory of your browser.")
        for place in places:
            file = place / f"{NAME}.json"
            if a.remove:
                if file.exists():
                    file.unlink()
                    print(f"removed {file}")
            elif a.dir or place.parent.exists():        # only for browsers that are installed
                place.mkdir(parents=True, exist_ok=True)
                file.write_text(manifest())
                print(f"wrote {file}")
    print("Removed." if a.remove else f"Done. The panel (extension {extension_id()}) may now start the mock server. Choose Start the server in the panel.")


if __name__ == "__main__":
    main()
