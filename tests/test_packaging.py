from __future__ import annotations

from paypt import APP_NAME, __version__
from paypt.__main__ import main


def test_public_package_metadata():
    assert APP_NAME == "PayPT"
    assert __version__ == "0.1.0"


def test_entrypoint_is_importable():
    assert callable(main)
