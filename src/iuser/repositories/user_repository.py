from iuser.models.user import User

USER_SQL:str =f"""SELECT * FROM QSYS2.USER_INFO"""
    # f"""
    #     SELECT * FROM QSYS2.USER_INFO WHERE AUTHORIZATION_NAME = ?
    # """

USER_SQL_ALL: str = f"""SELECT * FROM QSYS2.USER_INFO"""

def load_user(db, username: str) -> User | None:
    """
    Load a single user profile from QSYS2.USER_INFO.

    :param db: open database connection (e.g. IBMiConnection inside a ``with`` block)
    :param username: name of the user profile; converted to upper case and stripped
    :return: the user as a User object, or None if the profile does not exist
    """
    parameters = [username.upper().strip()]
    sql_query = USER_SQL + " WHERE AUTHORIZATION_NAME = ?"
    rows = db.query(sql_query, parameters=parameters)
    if not rows:
        return None
    return User.from_row(rows[0])

def load_all_users(db) -> list[User]:
    """
    Load all user profiles from QSYS2.USER_INFO.

    Only profiles the signed-on user is authorized to see are returned.

    :param db: open database connection (e.g. IBMiConnection inside a ``with`` block)
    :return: list of User objects, empty if no profile is visible
    """
    rows = db.query(USER_SQL_ALL)
    return [User.from_row(item) for item in rows ]


