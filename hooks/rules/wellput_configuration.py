import json
import os
from pathlib import Path


BUNDLED_CONFIGURATION_PATH = Path(__file__).resolve().parents[2] / "wellput.json"


def user_configuration_path():
    explicit_path = os.environ.get("WELLPUT_CONFIG")
    if explicit_path is not None:
        return Path(explicit_path).expanduser()
    configuration_home = Path(
        os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config"
    )
    user_path = configuration_home / "wellput/config.json"
    return user_path if user_path.exists() else None


def read_configuration(path):
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise ValueError(
            f"Cannot load Wellput configuration at {path}: {error}"
        ) from error
    if not isinstance(document, dict):
        raise ValueError(f"Wellput configuration at {path} must be an object")
    return document


def merged_assets(bundled, configured):
    if not isinstance(configured, dict):
        raise ValueError("assets must be an object of assets by name")
    return {
        name: asset
        for name, asset in {**bundled, **configured}.items()
        if asset is not None
    }


def load_configuration_document():
    document = read_configuration(BUNDLED_CONFIGURATION_PATH)
    user_path = user_configuration_path()
    if user_path is None:
        return document
    configured = read_configuration(user_path)
    assets = merged_assets(document["assets"], configured.get("assets", {}))
    return {**document, **configured, "assets": assets}
