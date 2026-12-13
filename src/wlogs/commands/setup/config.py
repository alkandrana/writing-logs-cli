import json
import sys

from wlogs import get_store_path
from wlogs.utils.crud import check_server_health
from wlogs.utils.file_search import find_file

def load_config() -> dict[str, str]:
    config_path = get_store_path() / "config.json"
    if config_path.exists():
        with open(config_path, "r") as f:
            config: dict[str, str] = json.load(f)
        if (
            "api_url" not in config
            or "log_file" not in config
        ):
            print(
                "Config not complete. Set it up with 'wlogs config log' or 'wlogs config api' or 'wlogs config novel'"
            )
            sys.exit(1)
        return config
    else:
        print("Config could not be found. Set it up with 'wlogs config'.")
        sys.exit(1)

def set_log_file(_):
    log = input("Enter the name of your writing sessions log file: ")
    log_path = find_file(log)
    config_path = get_store_path()
    config_file = config_path / "config.json"
    if log_path and log_path.exists():
        if config_file.exists():
            with open(config_file, "r") as f:
                config = json.load(f)
            config["log_file"] = str(log_path)
        else:
            config = {"log_file": str(log_path)}
            config_path.mkdir(parents=True, exist_ok=True)
        print(config)
        with open(config_file, "w") as f:
            json.dump(config, f)
        print(f"Log path written to {config_file}")
    else:
        print("Log file could not be found. Check your spelling and try again.")
        sys.exit(1)


def set_api_url(_):
    url = input("Enter the base URL for your API (e.g. http://api.example.com): ")
    if check_server_health(url):
        print("API URL verified")
        config_file = get_store_path() / "config.json"
        if config_file.exists():
            with open(config_file, "r") as f:
                config = json.load(f)
            config["api_url"] = url
        else:
            config = {"api_url": url}
        with open(config_file, "w") as f:
            json.dump(config, f)
        print(f"API URL written to {config_file}")
    else:
        print(
            "Server is down or url is incorrect. Check your spelling or try again later."
        )

def initialize(args):
    set_log_file()
    set_api_url()

def load_cmd(args):
    config = load_config
    print(f"API: {config['api_url']}")
    print(f"Log File: {config['log_file']}")

def parse_config(subparsers):
    config_parser = subparsers.add_parser("config")
    config_subparsers = config_parser.add_subparsers(dest="subcommand")

    init_parser = config_subparsers.add_parser("init")
    init_parser.set_defaults(func=initialize)

    load_parser = config_subparsers.add_parser("load")
    load_parser.set_defaults(func=load_cmd)
