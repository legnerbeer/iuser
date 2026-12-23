from __future__ import annotations

from dataclasses import dataclass, fields
from datetime import datetime
from typing import Any, Mapping, Optional

def parse_timestamp(value):
    """
    Convert an IBM i timestamp string into a datetime.

    Handles the IBM i format ``YYYY-MM-DD-HH.MM.SS.ffffff`` as well as ISO strings.

    :param value: timestamp as string, or None
    :return: the parsed datetime, or None if value is None
    :raises ValueError: if the string is not a valid timestamp
    """
    if value is None:
        return None
    if len(value) > 10 and value[10] == "-":
        value = value[:10] + " " + value[11:19].replace(".", ":") + value[19:]
    return datetime.fromisoformat(value)


@dataclass(kw_only=True, frozen=True)
class User:
    AUTHORIZATION_NAME:str
    PREVIOUS_SIGNON: Optional[datetime] = None
    SIGN_ON_ATTEMPTS_NOT_VALID: int
    MAXIMUM_SIGN_ON_ATTEMPTS:str
    STATUS:str
    NETSERVER_DISABLED:str
    PASSWORD_CHANGE_DATE:datetime
    NO_PASSWORD_INDICATOR:str
    PASSWORD_LEVEL_0_1:Optional[str] = None
    PASSWORD_LEVEL_2_3:Optional[str] = None
    PASSWORD_LEVEL_4:Optional[str] = None
    PASSWORD_EXPIRATION_INTERVAL:int
    DATE_PASSWORD_EXPIRES:Optional[datetime] = None
    DAYS_UNTIL_PASSWORD_EXPIRES:Optional[int] = None
    SET_PASSWORD_TO_EXPIRE:str
    TOTP_KEY_LAST_CHANGED:Optional[datetime] = None
    TOTP_REMAINING_MINUTES:Optional[int] = None
    USER_CLASS_NAME:str
    SPECIAL_AUTHORITIES:Optional[str] = None
    GROUP_PROFILE_NAME:str
    SUPPLEMENTAL_GROUP_COUNT:int
    SUPPLEMENTAL_GROUP_LIST:Optional[str] = None
    OWNER:str
    GROUP_AUTHORITY:str
    ASSISTANCE_LEVEL:str
    CURRENT_LIBRARY_NAME:str
    INITIAL_MENU_NAME:str
    INITIAL_MENU_LIBRARY_NAME:Optional[str]=None
    INITIAL_PROGRAM_NAME:str
    INITIAL_PROGRAM_LIBRARY_NAME:Optional[str]=None
    LIMIT_CAPABILITIES:str
    TEXT_DESCRIPTION:str
    DISPLAY_SIGNON_INFORMATION:str
    LIMIT_DEVICE_SESSIONS:str
    KEYBOARD_BUFFERING:str
    MAXIMUM_ALLOWED_STORAGE:Optional[int] = None
    STORAGE_USED:int
    HIGHEST_SCHEDULING_PRIORITY:str
    JOB_DESCRIPTION_NAME:str
    JOB_DESCRIPTION_LIBRARY_NAME:str
    ACCOUNTING_CODE:Optional[str]=None
    MESSAGE_QUEUE_NAME:str
    MESSAGE_QUEUE_LIBRARY_NAME:str
    MESSAGE_QUEUE_DELIVERY_METHOD:str
    MESSAGE_QUEUE_SEVERITY:int
    OUTPUT_QUEUE_NAME:str
    OUTPUT_QUEUE_LIBRARY_NAME:Optional[str]=None
    PRINT_DEVICE:str
    SPECIAL_ENVIRONMENT:str
    ATTENTION_KEY_HANDLING_PROGRAM_NAME:str
    ATTENTION_KEY_HANDLING_PROGRAM_LIBRARY_NAME:Optional[str]=None
    LANGUAGE_ID:str
    COUNTRY_OR_REGION_ID:str
    CHARACTER_CODE_SET_ID:str
    USER_OPTIONS:Optional[str]=None
    SORT_SEQUENCE_TABLE_NAME:str
    SORT_SEQUENCE_TABLE_LIBRARY_NAME:Optional[str]=None
    OBJECT_AUDITING_VALUE:str
    USER_ACTION_AUDIT_LEVEL:Optional[str]=None
    GROUP_AUTHORITY_TYPE:str
    USER_ID_NUMBER:int
    GROUP_ID_NUMBER:int
    LOCALE_JOB_ATTRIBUTES:str
    GROUP_MEMBER_INDICATOR:str
    DIGITAL_CERTIFICATE_INDICATOR:str
    CHARACTER_IDENTIFIER_CONTROL:str
    LOCAL_PASSWORD_MANAGEMENT:str
    BLOCK_PASSWORD_CHANGE:str
    USER_ENTITLEMENT_REQUIRED:str
    USER_EXPIRATION_INTERVAL:int
    USER_EXPIRATION_DATE:Optional[datetime]=None
    USER_EXPIRATION_ACTION:Optional[str]=None
    HOME_DIRECTORY:str
    LOCALE_PATH_NAME:str
    USER_DEFAULT_PASSWORD:Optional[str]=None
    USER_OWNER:Optional[str]=None
    USER_CREATOR:Optional[str]=None
    SIZE:int
    CREATION_TIMESTAMP:datetime
    LAST_USED_TIMESTAMP:Optional[datetime]=None
    DAYS_USED_COUNT:int
    LAST_RESET_TIMESTAMP:Optional[datetime]=None
    AUTHORITY_COLLECTION_ACTIVE:str
    AUTHORITY_COLLECTION_REPOSITORY_EXISTS:str
    PASE_SHELL_PATH:str
    # Gibt es erst ab IBM i 7.6 (Mehrfaktor-Anmeldung), auf älteren Systemen fehlt die Spalte
    USE_EXIT_PROGRAM_AUTHENTICATION: Optional[str] = None
    TOTP_KEY_EXISTS: Optional[str] = None
    USE_TOTP_AUTHENTICATION: Optional[str] = None
    TOTP_INTERVAL: Optional[int] = None

    def __post_init__(self):
        """
        Validate the user after the dataclass has been created.

        :raises ValueError: if AUTHORIZATION_NAME is empty or longer than 10 characters
        """
        if self.AUTHORIZATION_NAME is None or len(self.AUTHORIZATION_NAME.strip()) == 0:
            raise ValueError(f"AUTHORIZATION_NAME could not be None")
        if len(self.AUTHORIZATION_NAME) > 10:
            raise ValueError(f"Authorization name is too long: {len(self.AUTHORIZATION_NAME)} -> should be 10 or less")


    @property
    def is_disabled(self) -> bool:
        """
        Check whether the user profile is disabled.

        :return: True if STATUS is ``*DISABLED``, otherwise False
        """
        if self.STATUS == "*DISABLED":
            return True
        return False

    @property
    def days_inactive(self):
        """
        Number of days since the last sign-on.

        :return: days since PREVIOUS_SIGNON, or None if the user never signed on
        """
        if self.PREVIOUS_SIGNON is None:
            return None
        return (datetime.now() - self.PREVIOUS_SIGNON).days

    @property
    def special_authorities(self) -> list:
        """
        Create a list of special authorities.
        :return a list of special authorities:
        """
        if self.SPECIAL_AUTHORITIES is None:
            return []
        return self.SPECIAL_AUTHORITIES.split()

    @classmethod
    def from_row(cls, row: dict[str, Any]) -> "User":
        """
        Create a User from a database row.

        Columns that are not fields of User are ignored; datetime fields
        are converted with parse_timestamp.

        :param row: one row from QSYS2.USER_INFO as dict (column name -> value)
        :return: a new User object
        :raises TypeError: if a required field is missing in the row
        :raises ValueError: if a timestamp or the authorization name is not valid
        """
        names = [field.name for field in fields(cls)]
        known = {key: value for key, value in row.items() if key in names}
        for field in fields(cls):
            if "datetime" in field.type and field.name in known:
                known[field.name] = parse_timestamp(known[field.name])
        return cls(**known)

    def is_inactive(self, days:int=90) -> bool:
        """
        Check whether the user has not signed on for a given number of days.

        :param days: allowed days without sign-on (default 90)
        :return: True if the user never signed on or the last sign-on is older than days
        """
        if self.PREVIOUS_SIGNON is None:
            return True
        if self.days_inactive > days:
            return True
        return False

    def has_authority(self, name: str) -> bool:
        """check if has a specific authority
        :param name: authority name
        :return: True if the authority exists"""
        return name.upper() in self.special_authorities


