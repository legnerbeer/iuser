import os
from dataclasses import replace

import pytest
import datetime
from iuser.db.connection import IBMiConnection
from iuser.models.user import User
from iuser.repositories.user_repository import load_user


@pytest.fixture(scope="module")
def user():
    with IBMiConnection() as db:
        return load_user(db, os.environ["MAPEPIRE_USER"])


def test_name_is_filled(user):
    assert user.AUTHORIZATION_NAME != ""

def test_status_is_disabled(user:User ):
    test_user = replace(user, STATUS='*DISABLED')
    assert test_user.is_disabled == True

def test_status_is_enabled(user:User):
    test_user = replace(user, STATUS='*ENABLED')
    assert test_user.is_disabled == False

def test_is_inactive(user:User):
    test_user = replace(user, PREVIOUS_SIGNON=None)
    assert test_user.is_inactive() == True

def test_is_active(user: User):
    test_user = replace(user, PREVIOUS_SIGNON=datetime.datetime.now())
    assert test_user.is_inactive() == False