import json
from pathlib import Path
from typing import Dict, List, Optional


class SignPack:
    """
    Loads and indexes sign vocabulary for efficient lookup.
    Supports lookup by text, synonyms, and lemmas.
    """

    def __init__(self, vocab_path: Path):
        self.vocab_path = vocab_path
        self.signs = []
        self.text_index = {}  # text -> sign
        self.synonym_index = {}  # synonym -> sign
        self.phrase_index = {}  # phrase -> sign
        self.word_index = {}  # word -> sign

        self._load()

    def _load(self):
        """Load and index sign vocabulary."""
        with open(self.vocab_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        self.signs = data.get('signs', [])

        for sign in self.signs:
            text = sign['text'].lower()
            sign_type = sign.get('type', 'word')

            # Index by text
            self.text_index[text] = sign

            # Index by type
            if sign_type == 'phrase':
                self.phrase_index[text] = sign
            else:
                self.word_index[text] = sign

            # Index synonyms
            for synonym in sign.get('synonyms', []):
                self.synonym_index[synonym.lower()] = sign

    def lookup(self, text: str) -> Optional[dict]:
        """Direct lookup by text."""
        return self.text_index.get(text.lower())

    def lookup_with_synonyms(self, text: str) -> Optional[dict]:
        """Lookup by text or synonyms."""
        text_lower = text.lower()

        # Try direct match first
        if text_lower in self.text_index:
            return self.text_index[text_lower]

        # Try synonym match
        if text_lower in self.synonym_index:
            return self.synonym_index[text_lower]

        return None

    def get_phrase_sign(self, phrase: str) -> Optional[dict]:
        """Get sign for a phrase."""
        return self.phrase_index.get(phrase.lower())

    def get_word_sign(self, word: str) -> Optional[dict]:
        """Get sign for a word."""
        return self.word_index.get(word.lower())

    def get_all_signs(self) -> List[dict]:
        """Get all signs."""
        return self.signs

    def reload(self):
        """Reload the sign vocabulary from disk."""
        self.signs = []
        self.text_index = {}
        self.synonym_index = {}
        self.phrase_index = {}
        self.word_index = {}
        self._load()
