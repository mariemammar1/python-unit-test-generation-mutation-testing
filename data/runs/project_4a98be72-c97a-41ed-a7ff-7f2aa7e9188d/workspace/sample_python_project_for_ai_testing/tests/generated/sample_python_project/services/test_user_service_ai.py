import pytest
from sample_python_project.services.user_service import create_user, deactivate_user

def test_create_user_valid_name():
    user = create_user("John Doe", "john@example.com")
    assert user == {
        "name": "John Doe",
        "email": "john@example.com",
        "active": True
    }

def test_create_user_invalid_name():
    with pytest.raises(ValueError):
        create_user("", "john@example.com")

def test_create_user_empty_name():
    with pytest.raises(ValueError):
        create_user("   ", "john@example.com")

def test_create_user_valid_email():
    user = create_user("John Doe", "john@example.com")
    assert user == {
        "name": "John Doe",
        "email": "john@example.com",
        "active": True
    }

def test_create_user_invalid_email():
    with pytest.raises(ValueError):
        create_user("John Doe", "invalid")

def test_create_user_email_without_at():
    with pytest.raises(ValueError):
        create_user("John Doe", "example.com")

def test_deactivate_user_active():
    user = {"name": "John Doe", "email": "john@example.com", "active": True}
    updated_user = deactivate_user(user)
    assert updated_user == {"name": "John Doe", "email": "john@example.com", "active": False}

def test_deactivate_user_inactive():
    user = {"name": "John Doe", "email": "john@example.com", "active": False}
    updated_user = deactivate_user(user)
    assert updated_user == {"name": "John Doe", "email": "john@example.com", "active": False}

def test_deactivate_user_missing_active():
    with pytest.raises(KeyError):
        deactivate_user({"name": "John Doe", "email": "john@example.com"})

def test_create_user__mutmut_4__empty_name():
    with pytest.raises(ValueError, match="name is required"):
        create_user("", "john@example.com")

def test_create_user__mutmut_11__empty_email_message():
    with pytest.raises(ValueError, match="email is invalid"):
        create_user("John Doe", "")

def test_deactivate_user__mutmut_4__missing_active():
    user = {"name": "John Doe", "email": "john@example.com"}
    with pytest.raises(KeyError, match="active"):
        deactivate_user(user)
