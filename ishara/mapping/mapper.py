from typing import List, Dict
from ishara.nlp.normalize import normalize_text, clean_token
from ishara.nlp.sentence_split import split_sentences
from ishara.nlp.phrase_matcher import PhraseMatcher
from ishara.nlp.lemmatize import lemmatize
from ishara.mapping.sign_pack import SignPack
import json
from pathlib import Path


class SignUnit:
    """Represents a single sign unit in the output sequence."""

    def __init__(self, unit_type: str, key: str, surface_text: str,
                 asset_path: str, asset_type: str, sentence_index: int,
                 position_index: int, gloss: str = None):
        self.unit_type = unit_type  # "phrase" or "word"
        self.key = key
        self.surface_text = surface_text
        self.asset_path = asset_path
        self.asset_type = asset_type
        self.sentence_index = sentence_index
        self.position_index = position_index
        self.gloss = gloss

    def to_dict(self) -> dict:
        return {
            'unit_type': self.unit_type,
            'key': self.key,
            'surface_text': self.surface_text,
            'asset_path': self.asset_path,
            'asset_type': self.asset_type,
            'sentence_index': self.sentence_index,
            'position_index': self.position_index,
            'gloss': self.gloss
        }


class StoryMapper:
    """
    Maps story text to sign sequences using phrase-first approach.
    """

    def __init__(self, sign_pack: SignPack, phrase_rules_path: Path):
        self.sign_pack = sign_pack
        self.phrase_matcher = PhraseMatcher()
        self._load_phrase_rules(phrase_rules_path)

    def _load_phrase_rules(self, phrase_rules_path: Path):
        """Load phrase rules and build phrase matcher."""
        with open(phrase_rules_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        phrases = data.get('phrases', [])
        for phrase_rule in phrases:
            phrase = phrase_rule['phrase']
            priority = phrase_rule.get('priority', 0)
            self.phrase_matcher.add_phrase(phrase, priority)

    def map_story(self, text: str) -> Dict:
        """
        Map story text to sign sequences.
        Returns dict with sentences and sign units.
        """
        # Normalize text
        normalized = normalize_text(text)

        # Split into sentences
        sentences = split_sentences(normalized)

        # Map each sentence
        all_units = []
        sentence_data = []

        for sent_idx, sentence in enumerate(sentences):
            units = self._map_sentence(sentence, sent_idx)
            all_units.extend(units)
            sentence_data.append({
                'index': sent_idx,
                'text': sentence,
                'units': [u.to_dict() for u in units]
            })

        return {
            'original_text': text,
            'sentences': sentence_data,
            'all_units': [u.to_dict() for u in all_units],
            'total_signs': len(all_units)
        }

    def _map_sentence(self, sentence: str, sent_idx: int) -> List[SignUnit]:
        """Map a single sentence to sign units."""
        # Split and clean words for phrase matching
        raw_words = sentence.split()
        clean_words_for_matching = [clean_token(w) for w in raw_words]
        clean_sentence = ' '.join(clean_words_for_matching)

        units = []
        position = 0

        # First pass: match phrases using trie on cleaned text
        phrase_matches = self.phrase_matcher.match_phrases(clean_sentence)

        # Build a set of word indices covered by phrases
        covered_indices = set()
        for phrase, start, end in phrase_matches:
            for i in range(start, end):
                covered_indices.add(i)

        # Second pass: process words and phrases in order
        i = 0
        while i < len(clean_words_for_matching):
            if i in covered_indices:
                # Find the phrase that covers this index
                for phrase, start, end in phrase_matches:
                    if start <= i < end:
                        if i == start:  # Only create unit at phrase start
                            unit = self._create_phrase_unit(
                                phrase, clean_words_for_matching[start:end], sent_idx, position)
                            if unit:
                                units.append(unit)
                                position += 1
                        i = end
                        break
            else:
                # Process as individual word
                word = clean_words_for_matching[i]
                if word:
                    unit = self._create_word_unit(word, sent_idx, position)
                    if unit:
                        units.append(unit)
                        position += 1
                i += 1

        return units

    def _create_phrase_unit(self, phrase: str, words: List[str], sent_idx: int, pos: int) -> SignUnit:
        """Create a sign unit for a phrase."""
        sign = self.sign_pack.get_phrase_sign(phrase)

        if sign:
            surface = ' '.join(words)
            return SignUnit(
                unit_type='phrase',
                key=sign['text'],
                surface_text=surface,
                asset_path=sign['asset_path'],
                asset_type=sign['asset_type'],
                sentence_index=sent_idx,
                position_index=pos,
                gloss=sign.get('gloss')
            )

        return None

    def _create_word_unit(self, word: str, sent_idx: int, pos: int) -> SignUnit:
        """Create a sign unit for a word with fallback logic."""
        # Try direct lookup
        sign = self.sign_pack.lookup(word)
        if sign:
            return self._build_unit(sign, word, sent_idx, pos)

        # Try synonym lookup
        sign = self.sign_pack.lookup_with_synonyms(word)
        if sign:
            return self._build_unit(sign, word, sent_idx, pos)

        # Try lemma fallback
        lemma = lemmatize(word)
        if lemma != word:
            sign = self.sign_pack.lookup_with_synonyms(lemma)
            if sign:
                return self._build_unit(sign, word, sent_idx, pos)

        # No sign found - return None or placeholder
        return None

    def _build_unit(self, sign: dict, surface: str, sent_idx: int, pos: int) -> SignUnit:
        """Build a SignUnit from a sign dict."""
        return SignUnit(
            unit_type=sign.get('type', 'word'),
            key=sign['text'],
            surface_text=surface,
            asset_path=sign['asset_path'],
            asset_type=sign['asset_type'],
            sentence_index=sent_idx,
            position_index=pos,
            gloss=sign.get('gloss')
        )
