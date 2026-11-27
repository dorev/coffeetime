"""Prépare le fichier .zip de l'extension à téléverser dans la console Twitch.

Usage (depuis la racine du dépôt, avec le .env rempli) :
    python -m acces_trn.package_extension
Crée dist/extension.zip, avec config.js pointant vers BASE_URL.
"""

from __future__ import annotations

import os
import sys
import zipfile
from pathlib import Path

from dotenv import find_dotenv, load_dotenv

FILES = ("panel.html", "panel.js", "panel.css")


def build(base_url: str, source: Path, output: Path) -> Path:
    if not base_url.startswith("https://"):
        raise ValueError("BASE_URL doit commencer par https:// (Twitch exige HTTPS pour l'extension)")
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as zf:
        for name in FILES:
            zf.write(source / name, name)
        zf.writestr("config.js", f'window.TRN_BASE_URL = "{base_url.rstrip("/")}";\n')
    return output


def main() -> None:
    load_dotenv(find_dotenv(usecwd=True))
    base_url = os.environ.get("BASE_URL", "").strip()
    try:
        out = build(base_url, Path("extension"), Path("dist/extension.zip"))
    except (ValueError, FileNotFoundError) as exc:
        sys.exit(f"Erreur : {exc}")
    print(f"✅ {out} créé pour {base_url.rstrip('/')}")
    print("   À téléverser : console Twitch → ton extension → Files → Upload Version Assets.")
    print(f"   Rappel : ajouter {base_url.rstrip('/')} dans Capabilities → Allowlist for URL Fetching Domains.")


if __name__ == "__main__":
    main()
