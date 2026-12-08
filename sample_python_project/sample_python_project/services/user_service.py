def create_user(name, email):
    """Return a normalized user record after basic validation."""
    if not name or not name.strip():
        raise ValueError("name is required")
    if not email or "@" not in email:
        raise ValueError("email is invalid")

    return {
        "name": name.strip(),
        "email": email.strip().lower(),
        "active": True,
    }


def deactivate_user(user):
    """Mark a user record inactive without mutating the input."""
    if "active" not in user:
        raise KeyError("active")
    updated = user.copy()
    updated["active"] = False
    return updated
