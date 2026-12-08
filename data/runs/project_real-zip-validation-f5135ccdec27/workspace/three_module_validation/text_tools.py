def normalize_whitespace(text):
    return " ".join(text.split())

def is_palindrome(text):
    normalized = "".join(character.lower() for character in text if character.isalnum())
    return normalized == normalized[::-1]
