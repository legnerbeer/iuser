# iuser

[![Test and build](https://github.com/legnerbeer/iuser/actions/workflows/build.yml/badge.svg)](https://github.com/legnerbeer/iuser/actions/workflows/build.yml)

Small Python library to read IBM i user profiles from `QSYS2.USER_INFO` via
[Mapepire](https://mapepire-ibmi.github.io/). Profiles are returned as typed Python objects
and can be exported to CSV or JSON.

The library is **read-only**: it never changes anything on the system.

## Features

- Load one user profile or all profiles you are authorized to see
- Every supported `USER_INFO` column as a typed field, timestamps as `datetime`
- Helpers for common questions: is the user disabled, inactive, or does it have `*ALLOBJ`?
- Export a profile to CSV (opens correctly in Excel) or JSON
- Configuration by parameters, environment variables or a `.env` file

## Requirements

- Python 3.10 or newer
- An IBM i system with a running Mapepire server (default port 8076)
- A user profile on that system

## Installation

```bash
pip install iuser
```

## Configuration

Create a file named `.env` in your project folder:

```text
MAPEPIRE_HOST=my-ibmi.example.com
MAPEPIRE_USER=MYUSER
MAPEPIRE_PASSWORD='my-password'
```

| Variable | Required | Default | Description |
|---|---|---|---|
| `MAPEPIRE_HOST` | yes | | Host name of the Mapepire server |
| `MAPEPIRE_USER` | yes | | User profile for the sign-on |
| `MAPEPIRE_PASSWORD` | yes | | Password of the user profile |
| `MAPEPIRE_PORT` | no | `8076` | Port of the Mapepire server |
| `MAPEPIRE_IGNORE_UNAUTHORIZED` | no | `false` | `true` turns off the certificate check |

You can also pass the values directly. Parameters take precedence over environment variables,
and environment variables take precedence over the `.env` file:

```python
IBMiConnection(mapepire_host="my-ibmi.example.com", mapepire_user="MYUSER", mapepire_password=password)
```

> **Security:** Never commit your `.env` file. Use `MAPEPIRE_IGNORE_UNAUTHORIZED=true` only for
> test systems, because the identity of the server is then no longer verified.

## Usage

### Load one user

```python
from iuser import IBMiConnection, load_user

with IBMiConnection() as db:
    user = load_user(db, "MYUSER")

if user is None:
    print("User not found")
else:
    print(user.AUTHORIZATION_NAME, user.TEXT_DESCRIPTION)
    print("Disabled:     ", user.is_disabled)
    print("Days inactive:", user.days_inactive)
    print("Authorities:  ", user.special_authorities)
```

### Find inactive users

```python
from iuser import IBMiConnection, load_all_users

with IBMiConnection() as db:
    users = load_all_users(db)

for user in users:
    if user.is_inactive(days=180) and not user.is_disabled:
        print(user.AUTHORIZATION_NAME, user.PREVIOUS_SIGNON)
```

### Export

```python
from iuser import IBMiConnection, load_user, to_json, to_csv, to_markdown

with IBMiConnection() as db:
    user = load_user(db, "MYUSER")

if user is not None:
    to_csv(user, "user.csv")
    to_json(user, "user.json")
    to_markdown(user, "user.md")
    
```

> **Security:** Exported files contain real profile data. Do not commit or share them.



## The `User` object

The fields have the same names as the columns in `QSYS2.USER_INFO`, for example `STATUS` or
`PREVIOUS_SIGNON`. A `User` cannot be modified after it has been created.

| Member | Result |
|---|---|
| `user.is_disabled` | `True` if the status is `*DISABLED` |
| `user.days_inactive` | Days since the last sign-on, `None` if the user never signed on |
| `user.is_inactive(days=90)` | `True` if the last sign-on is more than `days` days ago, or the user never signed on |
| `user.special_authorities` | List of special authorities, for example `["*ALLOBJ", "*SECADM"]` |
| `user.has_authority("*ALLOBJ")` | `True` if the user has this special authority |

## Good to know

- `load_all_users` only returns profiles that the signed-on user is authorized to see.
- Special authorities inherited from group profiles are not included.

## Development

```bash
git clone https://github.com/legnerbeer/iuser.git
cd iuser
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m pytest
```

The tests sign on to a real IBM i system and need a valid `.env` file.

### Build

Build the package locally. The files are stored in the folder `dist`:

```bash
python -m build
```

On every push to `main`, [GitHub Actions](https://github.com/legnerbeer/iuser/blob/main/.github/workflows/build.yml) runs the tests and builds
the package only if all of them pass. The result can be downloaded as the artifact `iuser`
from the workflow run.

The workflow needs these settings under *Settings → Secrets and variables → Actions*:

| Name | Type | Required |
|---|---|---|
| `MAPEPIRE_HOST` | Secret | yes |
| `MAPEPIRE_USER` | Secret | yes |
| `MAPEPIRE_PASSWORD` | Secret | yes |
| `MAPEPIRE_IGNORE_UNAUTHORIZED` | Variable | no |

## License

[MIT](https://github.com/legnerbeer/iuser/blob/main/LICENSE)
