import csv
from dataclasses import asdict, fields
from iuser.models.user import User
import json

def write_csv(user: User, path):
    """
    Write a user to a CSV file (separator ``;``, UTF-8 with BOM for Excel).

    :param user: the user to write
    :param path: path of the CSV file; an existing file is overwritten
    """
    names = [field.name for field in fields(User)]
    with open(path, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=names, delimiter=";")
        writer.writeheader()  # erste Zeile: die Feldnamen
        writer.writerow(asdict(user))  # eine Datenzeile, als dict

def to_json(user: User, path):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(asdict(user), file, indent=4, ensure_ascii=False, default=str)