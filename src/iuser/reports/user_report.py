import csv
from dataclasses import asdict, fields
from datetime import datetime
from pathlib import Path
from typing import Iterable

from iuser import IBMiConnection, User
from iuser.models.user import User
import json
import warnings

@warnings.deprecated("write_csv() is deprecated and will be removed in 0.0.4; use to_csv() instead.")
def write_csv(user: User, path):
    """
    Write a single user to a CSV file (separator ``;``, UTF-8 with BOM for Excel).

    The file has a header row with the field names of :class:`User`
    followed by one data row.

    .. deprecated:: 0.0.3
        Use :func:`to_csv` instead; this function will be removed in 0.0.4.

    :param user: the user to write
    :param path: path of the CSV file; an existing file is overwritten
    """
    names = [field.name for field in fields(User)]
    with open(path, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=names, delimiter=";")
        writer.writeheader()  # erste Zeile: die Feldnamen
        writer.writerow(asdict(user))  # eine Datenzeile, als dict
        return

def to_csv(
    users: User | Iterable[User],
    path: str | Path,
    separator: str = ";",
) -> None:
    """
    Write one or more users to a CSV file (UTF-8 with BOM for Excel).

    The file has a header row with the field names of the users' dataclass,
    followed by one data row per user.

    :param users: a single user or an iterable of users to write
    :param path: path of the CSV file; an existing file is overwritten
    :param separator: column separator, ``;`` by default
    """
    # Normalize the input: a single User becomes a one-element list,
    # any other iterable (list, tuple, generator, ...) is turned into a list.
    user_list = list(users) if isinstance(users, Iterable) and not isinstance(users, (str, bytes, User)) else [users]

    # Column names are taken from the dataclass fields of the first user.
    names = [field.name for field in fields(user_list[0])]
    with open(path, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=names, delimiter=separator)
        writer.writeheader()  # first row: the field names
        writer.writerows(asdict(user) for user in user_list)  # one row per user
        return

def to_json(users: User | Iterable[User], path) -> None:
    """
    Write a single user to a JSON file (UTF-8, indented with 4 spaces).

    Non-ASCII characters (e.g. umlauts) are written as-is; values that JSON
    cannot represent natively (e.g. ``date``) are converted with ``str()``.

    :param user: the user to write
    :param path: path of the JSON file; an existing file is overwritten
    """
    user_list = list(users) if isinstance(users, Iterable) and not isinstance(users, (str, bytes, User)) else [users]
    users_by_index = {
        str(i): asdict(user)
        for i, user in enumerate(user_list)
    }
    disabled_users = 0
    enabled_users = 0
    for user in user_list:
        if user.is_disabled:
            disabled_users += 1
        if not user.is_disabled:
            enabled_users += 1

    payload = {
        "meta": {
            "user_count": len(user_list),
            "exported_at": datetime.now().isoformat(),
            "enabled_count":enabled_users,
            "disabled_count":disabled_users,
        },
        "users": users_by_index,
    }

    with open(path, "w", encoding="utf-8") as file:
        json.dump(
            payload, file, indent=4, ensure_ascii=False, default=str, sort_keys=True)

from collections.abc import Iterable
from dataclasses import asdict, fields

from iuser.models.user import User


def _format_cell(value) -> str:
    """Convert a value into text that is safe inside a Markdown table."""
    if value is None:
        return ""
    return str(value).replace("|", "\\|").replace("\n", " ")


def to_markdown(users: User | Iterable[User], path) -> str:
    """
    Create a Markdown table from one or more users.

    :param users: a single user or several users
    :return: the table as text; only the header if there are no users
    """
    user_list = [users] if isinstance(users, User) else list(users)
    keys = [field.name for field in fields(User)]

    lines = [
        "| " + " | ".join(keys) + " |",
        "|" + "|".join("-" * (len(key) + 2) for key in keys) + "|",
    ]
    for user in user_list:
        cells = [_format_cell(value) for value in asdict(user).values()]
        lines.append("| " + " | ".join(cells) + " |")
    with open(path, "w", encoding="utf-8") as file:
        f = file.write("\n".join(lines)+"\n")

