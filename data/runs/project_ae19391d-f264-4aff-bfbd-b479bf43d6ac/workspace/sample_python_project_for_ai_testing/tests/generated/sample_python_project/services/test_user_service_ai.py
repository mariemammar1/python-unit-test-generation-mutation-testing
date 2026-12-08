import pytest
from sample_python_project.services.user_service import create_user, deactivate_user

def test_create_user_valid_name():
    result = create_user("John Doe", "john@example.com")
    assert result["name"] == "John Doe"
    assert result["email"] == "john@example.com"
    assert result["active"] == True

def test_create_user_invalid_name():
    with pytest.raises(ValueError):
        create_user("", "john@example.com")

def test_create_user_invalid_email():
    with pytest.raises(ValueError):
        create_user("John Doe", "")

def test_create_user_empty_name():
    with pytest.raises(ValueError):
        create_user("", "john@example.com")

def test_create_user_empty_email():
    with pytest.raises(ValueError):
        create_user("John Doe", "")

def test_deactivate_user():
    user = {"name": "John Doe", "email": "john@example.com", "active": True}
    result = deactivate_user(user)
    assert result["active"] == False

def test_deactivate_user_missing_active_key():
    with pytest.raises(KeyError):
        deactivate_user({"name": "John Doe", "email": "john@example.com"})

def test_deactivate_user_immutable_input():
    user = {"name": "John Doe", "email": "john@example.com", "active": True}
    deactivate_user(user)
    assert user["active"] == True

def test_x_create_user__mutmut_1_empty_string():
    with pytest.raises(ValueError, match="name is required"):
        create_user("", "john@example.com")

def test_x_create_user__mutmut_1_trimmed_string():
    result = create_user("   John Doe   ", "john@example.com")
    assert result["name"] == "John Doe"
    assert result["email"] == "john@example.com"
    assert result["active"] == True

def test_x_create_user__mutmut_7_empty_email():
    with pytest.raises(ValueError, match="email is invalid"):
        create_user("John Doe", "")

def test_x_deactivate_user__mutmut_4_active_key():
    with pytest.raises(KeyError, match="active"):
        deactivate_user({"name": "John Doe", "email": "john@example.com"})
