"""Text parsing helpers with edge cases."""

def normalize_whitespace(text):
    return " ".join(text.split())

def extract_numbers(text):
    """Extract contiguous digit sequences in their original order."""
    numbers = []
    current = ""
    for char in text:
        if char.isdigit():
            current += char
        elif current:
            numbers.append(int(current))
            current = ""
    if current:
        numbers.append(int(current))
    return numbers

def mask_email(email):
    if "@" not in email:
        raise ValueError("invalid email")
    name, domain = email.split("@", 1)
    if not name or not domain:
        raise ValueError("invalid email")
    if len(name) <= 2:
        masked = name[0] + "*"
    else:
        masked = name[0] + "*" * (len(name) - 2) + name[-1]
    return masked + "@" + domain
