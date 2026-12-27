"""Read saved Win11 Tweaker switch states without applying them."""
import argparse
import configparser
import json
import sys
from pathlib import Path

KEYS = (
    "case_converter", "clean_desktop", "classic_context_menu", "compact_view",
    "details_pane", "web_search", "lock_screen", "print_scr",
    "disable_background_apps",
)

def parse_settings(text):
    parser = configparser.ConfigParser(interpolation=None)
    parser.read_string(text.lstrip("\ufeff"))
    # Avoid inherited DEFAULT values: this reports only displayed switch settings.
    section = parser._sections.get("Toggles", {})
    states = {}
    for key in KEYS:
        value = section.get(key)
        if value is not None:
            value = value.strip()
        states[key] = {"1": "on", "0": "off", None: "missing"}.get(value, "invalid")
    return states

def read_settings(path):
    with path.open("rb") as file:
        data = file.read(65537)
    if len(data) > 65536:
        raise ValueError("Settings file is larger than 64 KiB.")
    return parse_settings(data.decode("utf-8-sig"))

def compare(before, after):
    return {key: {"before": before[key], "after": after[key]} for key in KEYS if before[key] != after[key]}

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("settings", type=Path, help="Path to settings.ini (read only).")
    parser.add_argument("--compare", type=Path, metavar="AFTER", help="Compare saved switch states.")
    args = parser.parse_args(argv)
    try:
        states = read_settings(args.settings)
        result = compare(states, read_settings(args.compare)) if args.compare else states
        print(json.dumps(result, indent=2))
        return 0
    except (OSError, UnicodeError, ValueError, configparser.Error) as error:
        print(f"Cannot read settings: {error}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
