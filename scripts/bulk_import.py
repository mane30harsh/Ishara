#!/usr/bin/env python3
"""
Bulk import signs from a simple CSV or Excel file.
This is the most practical approach for manual curation.
"""

import csv
import json
from pathlib import Path
import shutil


def bulk_import_from_csv(csv_file, signs_folder='static/signs'):
    """
    Import signs from CSV file.

    CSV Format:
    word,type,gloss,synonyms,video_file,difficulty
    cat,word,CAT,"kitty,kitten",cat.mp4,beginner
    dog,word,DOG,"puppy,doggy",dog.gif,beginner
    """

    signs = []
    signs_dir = Path(signs_folder)

    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)

        for row in reader:
            word = row['word'].strip().lower()

            # Create sign entry
            sign = {
                'id': f"{row['type']}_{word.replace(' ', '_')}",
                'type': row['type'],
                'language': 'ISL',
                'text': word,
                'gloss': row.get('gloss', word.upper()),
                'synonyms': [s.strip() for s in row.get('synonyms', '').split(',') if s.strip()],
                'asset_type': row['video_file'].split('.')[-1],
                'asset_path': f'/static/signs/{row["video_file"]}',
                'difficulty': row.get('difficulty', 'beginner')
            }

            signs.append(sign)
            print(f"✓ Imported: {word}")

    # Save to sign_vocab.json
    vocab_file = Path('datasets/sign_vocab.json')

    # Load existing
    with open(vocab_file, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # Backup
    backup_file = vocab_file.parent / f'sign_vocab_backup_bulk.json'
    shutil.copy(vocab_file, backup_file)

    # Add new signs
    existing_ids = {s['id'] for s in data['signs']}
    new_count = 0

    for sign in signs:
        if sign['id'] not in existing_ids:
            data['signs'].append(sign)
            new_count += 1

    # Save
    with open(vocab_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"\n✅ Imported {new_count} new signs")
    print(f"📁 Backup saved to: {backup_file}")

    return signs


def create_template_csv(output_file='signs_template.csv'):
    """Create a template CSV file for bulk import."""

    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['word', 'type', 'gloss', 'synonyms',
                        'video_file', 'difficulty'])
        writer.writerow(['hello', 'word', 'HELLO',
                        'hi,hey', 'hello.mp4', 'beginner'])
        writer.writerow(['goodbye', 'word', 'GOODBYE',
                        'bye', 'goodbye.mp4', 'beginner'])
        writer.writerow(['thank you', 'phrase', 'THANK-YOU',
                        'thanks', 'thank_you.mp4', 'beginner'])

    print(f"✅ Template created: {output_file}")
    print("\nFill in the CSV with your signs, then run:")
    print(f"  python scripts/bulk_import.py {output_file}")


if __name__ == '__main__':
    import sys

    if len(sys.argv) < 2:
        print("Usage:")
        print("  Create template: python scripts/bulk_import.py --template")
        print("  Import CSV:      python scripts/bulk_import.py signs.csv")
    elif sys.argv[1] == '--template':
        create_template_csv()
    else:
        bulk_import_from_csv(sys.argv[1])
