"""
Simple rule-based lemmatization for common English patterns.
For production, consider using spaCy or NLTK.
"""

# Common irregular verbs
IRREGULAR_VERBS = {
    'was': 'be', 'were': 'be', 'been': 'be', 'being': 'be',
    'had': 'have', 'has': 'have', 'having': 'have',
    'did': 'do', 'does': 'do', 'doing': 'do', 'done': 'do',
    'went': 'go', 'gone': 'go', 'going': 'go',
    'said': 'say', 'says': 'say', 'saying': 'say',
    'came': 'come', 'coming': 'come',
    'took': 'take', 'taken': 'take', 'taking': 'take',
    'made': 'make', 'making': 'make',
    'found': 'find', 'finding': 'find',
    'gave': 'give', 'given': 'give', 'giving': 'give',
    'told': 'tell', 'telling': 'tell',
    'saw': 'see', 'seen': 'see', 'seeing': 'see',
}

# Common irregular plurals
IRREGULAR_PLURALS = {
    'children': 'child',
    'men': 'man',
    'women': 'woman',
    'people': 'person',
    'feet': 'foot',
    'teeth': 'tooth',
    'mice': 'mouse',
    'geese': 'goose',
}


def lemmatize(word: str) -> str:
    """
    Simple lemmatization using rule-based patterns.
    Returns the base form of the word.
    """
    word_lower = word.lower()

    # Check irregular verbs
    if word_lower in IRREGULAR_VERBS:
        return IRREGULAR_VERBS[word_lower]

    # Check irregular plurals
    if word_lower in IRREGULAR_PLURALS:
        return IRREGULAR_PLURALS[word_lower]

    # Regular verb patterns
    if word_lower.endswith('ing') and len(word_lower) > 4:
        # running -> run, playing -> play
        base = word_lower[:-3]
        if base.endswith(base[-1]) and len(base) > 2:  # doubled consonant
            return base[:-1]
        return base

    if word_lower.endswith('ed') and len(word_lower) > 3:
        # played -> play, walked -> walk
        return word_lower[:-2] if word_lower[-3] != 'e' else word_lower[:-1]

    # Regular plural patterns
    if word_lower.endswith('ies') and len(word_lower) > 4:
        # stories -> story
        return word_lower[:-3] + 'y'

    if word_lower.endswith('es') and len(word_lower) > 3:
        # boxes -> box, wishes -> wish
        if word_lower[-3] in 'sxz' or word_lower[-4:-2] in ['ch', 'sh']:
            return word_lower[:-2]
        return word_lower[:-1]

    if word_lower.endswith('s') and len(word_lower) > 2:
        # cats -> cat, dogs -> dog
        return word_lower[:-1]

    return word_lower
