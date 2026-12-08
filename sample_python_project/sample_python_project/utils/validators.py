def is_valid_email(email):
    """A deliberately simple email format check for demo purposes."""
    if not isinstance(email, str):
        return False
    email = email.strip()
    return "@" in email and "." in email.split("@")[-1] and " " not in email
