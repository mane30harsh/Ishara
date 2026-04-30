#!/usr/bin/env python3
"""
Create a starter ISL dataset with publicly available resources.
This gets you started immediately while waiting for CISLR access.
"""

import json
import shutil
from pathlib import Path

# Common ISL words for children's stories
STARTER_VOCABULARY = [
    # Basic words
    {"word": "hello", "category": "greetings", "difficulty": "beginner"},
    {"word": "goodbye", "category": "greetings", "difficulty": "beginner"},
    {"word": "thank you", "category": "phrases",
        "difficulty": "beginner", "type": "phrase"},
    {"word": "please", "category": "greetings", "difficulty": "beginner"},
    {"word": "sorry", "category": "greetings", "difficulty": "beginner"},

    # Family
    {"word": "mother", "category": "family",
        "difficulty": "beginner", "synonyms": ["mom", "mama"]},
    {"word": "father", "category": "family",
        "difficulty": "beginner", "synonyms": ["dad", "papa"]},
    {"word": "sister", "category": "family", "difficulty": "beginner"},
    {"word": "brother", "category": "family", "difficulty": "beginner"},
    {"word": "family", "category": "family", "difficulty": "beginner"},

    # Animals (for stories)
    {"word": "cat", "category": "animals",
        "difficulty": "beginner", "synonyms": ["kitty", "kitten"]},
    {"word": "dog", "category": "animals",
        "difficulty": "beginner", "synonyms": ["puppy", "doggy"]},
    {"word": "bird", "category": "animals", "difficulty": "beginner"},
    {"word": "fish", "category": "animals", "difficulty": "beginner"},
    {"word": "elephant", "category": "animals", "difficulty": "beginner"},

    # Actions
    {"word": "eat", "category": "actions", "difficulty": "beginner"},
    {"word": "drink", "category": "actions", "difficulty": "beginner"},
    {"word": "sleep", "category": "actions", "difficulty": "beginner"},
    {"word": "play", "category": "actions", "difficulty": "beginner"},
    {"word": "run", "category": "actions", "difficulty": "beginner"},
    {"word": "walk", "category": "actions", "difficulty": "beginner"},
    {"word": "sit", "category": "actions", "difficulty": "beginner"},
    {"word": "stand", "category": "actions", "difficulty": "beginner"},

    # Emotions
    {"word": "happy", "category": "emotions",
        "difficulty": "beginner", "synonyms": ["joyful", "glad"]},
    {"word": "sad", "category": "emotions", "difficulty": "beginner"},
    {"word": "angry", "category": "emotions", "difficulty": "beginner"},
    {"word": "love", "category": "emotions", "difficulty": "beginner"},

    # Places
    {"word": "home", "category": "places",
        "difficulty": "beginner", "synonyms": ["house"]},
    {"word": "school", "category": "places", "difficulty": "beginner"},
    {"word": "park", "category": "places", "difficulty": "beginner"},
    {"word": "hospital", "category": "places", "difficulty": "intermediate"},

    # Nature
    {"word": "tree", "category": "nature", "difficulty": "beginner"},
    {"word": "flower", "category": "nature", "difficulty": "beginner"},
    {"word": "sun", "category": "nature", "difficulty": "beginner"},
    {"word": "moon", "category": "nature", "difficulty": "beginner"},
    {"word": "water", "category": "nature", "difficulty": "beginner"},

    # Food
    {"word": "food", "category": "food", "difficulty": "beginner"},
    {"word": "water", "category": "food", "difficulty": "beginner"},
    {"word": "milk", "category": "food", "difficulty": "beginner"},
    {"word": "bread", "category": "food", "difficulty": "beginner"},

    # Story words
    {"word": "story", "category": "education", "difficulty": "beginner"},
    {"word": "book", "category": "education", "difficulty": "beginner"},
    {"word": "friend", "category": "social",
        "difficulty": "beginner", "synonyms": ["buddy"]},
    {"word": "help", "category": "social", "difficulty": "beginner"},

    # Common phrases
    {"word": "good morning", "category": "phrases",
        "difficulty": "beginner", "type": "phrase"},
    {"word": "good night", "category": "phrases",
        "difficulty": "beginner", "type": "phrase"},
    {"word": "once upon a time", "category": "phrases",
        "difficulty": "beginner", "type": "phrase"},
    {"word": "the end", "category": "phrases",
        "difficulty": "beginner", "type": "phrase"},
]


def create_starter_dataset():
    """Create a starter ISL dataset."""
    print("=" * 60)
    print("Creating Starter ISL Dataset")
    print("=" * 60)
    print()

    signs = []

    for item in STARTER_VOCABULARY:
        word = item['word']
        sign = {
            'id': f"{item.get('type', 'word')}_{word.replace(' ', '_')}",
            'type': item.get('type', 'word'),
            'language': 'ISL',
            'text': word,
            'gloss': word.upper().replace(' ', '-'),
            'synonyms': item.get('synonyms', []),
            'asset_type': 'png',
            'asset_path': f'/static/signs/{word.replace(" ", "_")}.png',
            'difficulty': item['difficulty'],
            'category': item['category'],
            'source': 'starter_dataset'
        }
        signs.append(sign)

    # Save
    output = {'signs': signs}
    output_file = Path('datasets/sign_vocab_starter.json')

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    print(f"✅ Created starter dataset: {output_file}")
    print(f"📊 Total signs: {len(signs)}")
    print()

    # Create categories summary
    categories = {}
    for sign in signs:
        cat = sign['category']
        categories[cat] = categories.get(cat, 0) + 1

    print("📋 Signs by category:")
    for cat, count in sorted(categories.items()):
        print(f"  - {cat}: {count} signs")

    print()
    print("Next steps:")
    print("  1. Use this dataset: cp datasets/sign_vocab_starter.json datasets/sign_vocab.json")
    print("  2. Test app: python3 -m ishara.app")
    print("  3. Replace with CISLR when you get access")
    print()
    print("Note: This uses placeholder images. Real ISL videos coming with CISLR!")

    return output_file


if __name__ == '__main__':
    create_starter_dataset()
