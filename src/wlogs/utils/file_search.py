import json
import os
import sys
from collections.abc import Generator
from pathlib import Path

from wlogs import get_store_path


def load_config() -> dict[str, str]:
    config_path = get_store_path() / "config.json"
    if config_path.exists():
        with open(config_path, "r") as f:
            config: dict[str, str] = json.load(f)
        if "api_url" not in config or "log_file" not in config:
            print(
                "Config not complete. Set it up with 'wlogs config log' or 'wlogs config api' or 'wlogs config novel'"
            )
            sys.exit(1)
        return config
    else:
        print("Config could not be found. Set it up with 'wlogs config'.")
        sys.exit(1)


def fast_search(
    target_filename: str, target_dir: Path | str | None = None, full_name: bool = False
) -> Generator[Path]:
    # os.scandir returns an iterator that points directly to system memory
    for entry in os.scandir(target_dir):
        if not entry.name.startswith(".") and not entry.name in [
            "Library",
            "Downloads",
            "AppData",
        ]:
            condition = (
                target_filename.lower() == entry.name.lower()
                if full_name
                else target_filename.lower() in entry.name.lower()
            )
            if condition:
                yield Path(entry.path)
            if entry.is_dir(follow_symlinks=False):
                # Recurse into subdirectories
                try:
                    # print(f"Searching subdirectory: {entry.path}")
                    yield from fast_search(
                        target_filename, target_dir=entry.path, full_name=full_name
                    )
                except PermissionError:
                    continue


def find_file(
    target_filename: str, target_dir: Path | str | None = None, full_name: bool = False
):
    if not target_dir:
        target_dir = Path.home()
    options = [p for p in fast_search(target_filename, target_dir, full_name)]
    if len(options) == 1:
        choice = options[0]
    elif len(options) > 1:
        print(f"Multiple options found: {options}. Make a selection:")
        for i, option in enumerate(options):
            print(f"\t{i + 1}. {option}")
        choice = input("\tSelect an option: ")
        choice = options[int(choice) - 1]
    else:
        print(f"No files match your search criteria: {target_filename}")
        return None
        # sys.exit(1)
    return Path(choice)
