from typing import List, Tuple, Optional


class TrieNode:
    """Node in a trie structure for efficient phrase matching."""

    def __init__(self):
        self.children = {}
        self.is_end = False
        self.phrase = None
        self.priority = 0


class PhraseMatcher:
    """
    Efficient phrase matcher using Trie data structure.
    Matches longest phrases first, then falls back to shorter matches.
    """

    def __init__(self):
        self.root = TrieNode()
        self.phrases = []

    def add_phrase(self, phrase: str, priority: int = 0):
        """Add a phrase to the trie."""
        words = phrase.lower().split()
        node = self.root

        for word in words:
            if word not in node.children:
                node.children[word] = TrieNode()
            node = node.children[word]

        node.is_end = True
        node.phrase = phrase
        node.priority = priority
        self.phrases.append((phrase, priority))

    def find_longest_match(self, words: List[str], start_idx: int) -> Optional[Tuple[str, int]]:
        """
        Find the longest phrase match starting at start_idx.
        Returns (matched_phrase, length_in_words) or None.
        """
        node = self.root
        longest_match = None
        longest_length = 0

        for i in range(start_idx, len(words)):
            word = words[i].lower()

            if word not in node.children:
                break

            node = node.children[word]

            if node.is_end:
                longest_match = node.phrase
                longest_length = i - start_idx + 1

        if longest_match:
            return (longest_match, longest_length)
        return None

    def match_phrases(self, text: str) -> List[Tuple[str, int, int]]:
        """
        Match phrases in text, returning list of (phrase, start_idx, end_idx).
        Greedy longest-match approach.
        """
        words = text.lower().split()
        matches = []
        i = 0

        while i < len(words):
            match = self.find_longest_match(words, i)

            if match:
                phrase, length = match
                matches.append((phrase, i, i + length))
                i += length
            else:
                i += 1

        return matches
