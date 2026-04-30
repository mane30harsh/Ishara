import re


def split_sentences(text: str) -> list[str]:
    """
    Split text into sentences using basic punctuation rules.
    Returns list of sentence strings.
    """
    # Split on sentence-ending punctuation followed by space or end of string
    sentences = re.split(r'[.!?]+\s+|\n+', text)

    # Filter empty sentences and strip whitespace
    sentences = [s.strip() for s in sentences if s.strip()]

    return sentences
