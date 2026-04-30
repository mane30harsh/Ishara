import re
import unicodedata


def normalize_text(text: str) -> str:
    """
    Normalize text for sign mapping:
    - Convert to lowercase
    - Remove extra whitespace
    - Normalize unicode characters
    - Keep basic punctuation for sentence splitting
    """
    # Normalize unicode
    text = unicodedata.normalize('NFKD', text)

    # Convert to lowercase
    text = text.lower()

    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)

    # Strip leading/trailing whitespace
    text = text.strip()

    return text


def clean_token(token: str) -> str:
    """
    Clean individual token by removing punctuation but preserving apostrophes.
    """
    # Remove punctuation except apostrophes
    token = re.sub(r"[^\w\s']", '', token)
    token = token.strip()
    return token
