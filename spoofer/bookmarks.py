"""Bookmarks: a JSON list of {"name", "lat", "lon", optional "address"} in %APPDATA%\\Spoofer."""

import json
import os
import shutil

BOOKMARKS_PATH = os.path.join(os.environ.get("APPDATA") or os.path.expanduser("~"), "Spoofer", "bookmarks.json")


def _valid(b):
    return (isinstance(b, dict) and isinstance(b.get("name"), str)
            and all(isinstance(b.get(k), (int, float)) for k in ("lat", "lon")))


def _keep_copy():
    """The next save overwrites the file, so keep what couldn't be read."""
    shutil.copyfile(BOOKMARKS_PATH, BOOKMARKS_PATH + ".bad")


def load_bookmarks():
    try:
        with open(BOOKMARKS_PATH, encoding="utf-8-sig") as f:  # -sig: Notepad may add a BOM
            data = json.load(f)
    except FileNotFoundError:
        return []
    except ValueError:
        _keep_copy()
        raise
    good = [b for b in data if _valid(b)] if isinstance(data, list) else []
    if not isinstance(data, list) or len(good) != len(data):
        _keep_copy()
    if not isinstance(data, list):
        raise ValueError("not a list of bookmarks")
    return good


def save_bookmarks(bookmarks):
    os.makedirs(os.path.dirname(BOOKMARKS_PATH), exist_ok=True)
    tmp = BOOKMARKS_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(bookmarks, f, indent=2, ensure_ascii=False)
    os.replace(tmp, BOOKMARKS_PATH)  # atomic, so a crash can't truncate the file
