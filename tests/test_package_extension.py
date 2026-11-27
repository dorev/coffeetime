import zipfile
from pathlib import Path

import pytest

from acces_trn.package_extension import build

SOURCE = Path(__file__).resolve().parent.parent / "extension"


def test_build_zip(tmp_path):
    out = build("https://aide.example.org/", SOURCE, tmp_path / "dist" / "extension.zip")
    with zipfile.ZipFile(out) as zf:
        assert sorted(zf.namelist()) == ["config.js", "panel.css", "panel.html", "panel.js"]
        assert zf.read("config.js").decode() == 'window.TRN_BASE_URL = "https://aide.example.org";\n'
        html = zf.read("panel.html").decode()
        assert "extension-files.twitch.tv/helper/v1/twitch-ext.min.js" in html and 'id="share"' in html


def test_https_required(tmp_path):
    with pytest.raises(ValueError):
        build("http://localhost:8000", SOURCE, tmp_path / "x.zip")
