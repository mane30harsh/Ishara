#!/usr/bin/env python3
"""
Dataset validation script for Ishara.
Checks for:
- Duplicate IDs
- Missing asset files
- Invalid JSON schema
- Phrase overlaps
"""

import json
import sys
from pathlib import Path
from collections import defaultdict

# Get base directory
BASE_DIR = Path(__file__).parent.parent
DATASETS_DIR = BASE_DIR / "datasets"
STATIC_DIR = BASE_DIR / "static"


class Config:
    SIGN_VOCAB_PATH = DATASETS_DIR / "sign_vocab.json"
    PHRASE_RULES_PATH = DATASETS_DIR / "phrase_rules.json"
    STORIES_PATH = DATASETS_DIR / "stories.json"


# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))


def validate_sign_vocab():
    """Validate sign vocabulary dataset."""
    print("Validating sign_vocab.json...")
    errors = []
    warnings = []

    vocab_path = Config.SIGN_VOCAB_PATH

    if not vocab_path.exists():
        errors.append(f"File not found: {vocab_path}")
        return errors, warnings

    try:
        with open(vocab_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        errors.append(f"Invalid JSON: {e}")
        return errors, warnings

    signs = data.get('signs', [])

    # Check for duplicate IDs
    ids = [s.get('id') for s in signs]
    id_counts = defaultdict(int)
    for sign_id in ids:
        id_counts[sign_id] += 1

    for sign_id, count in id_counts.items():
        if count > 1:
            errors.append(
                f"Duplicate sign ID: {sign_id} (appears {count} times)")

    # Check required fields and asset files
    required_fields = ['id', 'type', 'text', 'asset_path', 'asset_type']

    for i, sign in enumerate(signs):
        # Check required fields
        for field in required_fields:
            if field not in sign or not sign[field]:
                errors.append(
                    f"Sign #{i} ({sign.get('id', 'unknown')}): missing required field '{field}'")

        # Check asset file exists
        asset_path = sign.get('asset_path', '')
        if asset_path:
            # Convert web path to file path
            if asset_path.startswith('/static/'):
                file_path = Path(__file__).parent.parent / asset_path[1:]
                if not file_path.exists():
                    warnings.append(
                        f"Sign '{sign.get('id')}': asset file not found: {file_path}")

        # Validate type
        if sign.get('type') not in ['word', 'phrase']:
            errors.append(
                f"Sign '{sign.get('id')}': invalid type '{sign.get('type')}' (must be 'word' or 'phrase')")

    print(f"  Found {len(signs)} signs")
    return errors, warnings


def validate_phrase_rules():
    """Validate phrase rules dataset."""
    print("Validating phrase_rules.json...")
    errors = []
    warnings = []

    rules_path = Config.PHRASE_RULES_PATH

    if not rules_path.exists():
        errors.append(f"File not found: {rules_path}")
        return errors, warnings

    try:
        with open(rules_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        errors.append(f"Invalid JSON: {e}")
        return errors, warnings

    phrases = data.get('phrases', [])

    # Check for duplicate phrases
    phrase_texts = [p.get('phrase') for p in phrases]
    phrase_counts = defaultdict(int)
    for phrase in phrase_texts:
        phrase_counts[phrase] += 1

    for phrase, count in phrase_counts.items():
        if count > 1:
            errors.append(
                f"Duplicate phrase: '{phrase}' (appears {count} times)")

    # Check for phrase overlaps (one phrase contains another)
    for i, p1 in enumerate(phrase_texts):
        for j, p2 in enumerate(phrase_texts):
            if i != j and p1 and p2:
                if p1 in p2 and p1 != p2:
                    warnings.append(
                        f"Phrase overlap: '{p1}' is contained in '{p2}'")

    # Check required fields
    for i, phrase in enumerate(phrases):
        if 'phrase' not in phrase or not phrase['phrase']:
            errors.append(f"Phrase #{i}: missing required field 'phrase'")

    print(f"  Found {len(phrases)} phrase rules")
    return errors, warnings


def validate_stories():
    """Validate stories dataset."""
    print("Validating stories.json...")
    errors = []
    warnings = []

    stories_path = Config.STORIES_PATH

    if not stories_path.exists():
        errors.append(f"File not found: {stories_path}")
        return errors, warnings

    try:
        with open(stories_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        errors.append(f"Invalid JSON: {e}")
        return errors, warnings

    stories = data.get('stories', [])

    # Check for duplicate story IDs
    story_ids = [s.get('story_id') for s in stories]
    id_counts = defaultdict(int)
    for story_id in story_ids:
        id_counts[story_id] += 1

    for story_id, count in id_counts.items():
        if count > 1:
            errors.append(
                f"Duplicate story ID: {story_id} (appears {count} times)")

    # Check required fields
    required_fields = ['story_id', 'title', 'text']

    for i, story in enumerate(stories):
        for field in required_fields:
            if field not in story or not story[field]:
                errors.append(
                    f"Story #{i} ({story.get('story_id', 'unknown')}): missing required field '{field}'")

    print(f"  Found {len(stories)} stories")
    return errors, warnings


def main():
    """Run all validations."""
    print("=" * 60)
    print("Ishara Dataset Validation")
    print("=" * 60)
    print()

    all_errors = []
    all_warnings = []

    # Validate each dataset
    errors, warnings = validate_sign_vocab()
    all_errors.extend(errors)
    all_warnings.extend(warnings)
    print()

    errors, warnings = validate_phrase_rules()
    all_errors.extend(errors)
    all_warnings.extend(warnings)
    print()

    errors, warnings = validate_stories()
    all_errors.extend(errors)
    all_warnings.extend(warnings)
    print()

    # Print results
    print("=" * 60)
    print("Validation Results")
    print("=" * 60)

    if all_errors:
        print(f"\n❌ ERRORS ({len(all_errors)}):")
        for error in all_errors:
            print(f"  - {error}")

    if all_warnings:
        print(f"\n⚠️  WARNINGS ({len(all_warnings)}):")
        for warning in all_warnings:
            print(f"  - {warning}")

    if not all_errors and not all_warnings:
        print("\n✅ All validations passed!")
        return 0
    elif not all_errors:
        print("\n✅ No errors found (warnings only)")
        return 0
    else:
        print(f"\n❌ Validation failed with {len(all_errors)} error(s)")
        return 1


if __name__ == '__main__':
    sys.exit(main())
