#!/usr/bin/env python3
"""
Script to import signs from external sources.
This is a template - adapt to your chosen sign language database.
"""

import requests
import json
from pathlib import Path
import time


class SignImporter:
    """Import signs from external sources."""

    def __init__(self, output_dir='static/signs', vocab_file='datasets/sign_vocab.json'):
        self.output_dir = Path(output_dir)
        self.vocab_file = Path(vocab_file)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def import_from_spreadthesign(self, words, language='en-US'):
        """
        Import signs from Spread The Sign.
        Note: Check their API documentation and terms of use.
        """
        signs = []

        for word in words:
            print(f"Importing: {word}")

            # Example API call (adjust based on actual API)
            # This is a template - check actual API documentation
            try:
                # Simulated API call
                sign_data = {
                    'id': f'word_{word.lower().replace(" ", "_")}',
                    'type': 'word',
                    'language': 'ISL',
                    'text': word.lower(),
                    'gloss': word.upper(),
                    'synonyms': [],
                    'asset_type': 'mp4',
                    'asset_path': f'/static/signs/{word.lower()}.mp4',
                    'difficulty': 'beginner'
                }

                signs.append(sign_data)
                time.sleep(0.5)  # Rate limiting

            except Exception as e:
                print(f"Error importing {word}: {e}")

        return signs

    def import_from_csv(self, csv_file):
        """
        Import signs from a CSV file.
        CSV format: word,gloss,synonyms,video_url,difficulty
        """
        import csv
        signs = []

        with open(csv_file, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                sign_data = {
                    'id': f'word_{row["word"].lower().replace(" ", "_")}',
                    'type': 'word',
                    'language': 'ISL',
                    'text': row['word'].lower(),
                    'gloss': row.get('gloss', row['word'].upper()),
                    'synonyms': row.get('synonyms', '').split(','),
                    'asset_type': 'mp4',
                    'asset_path': f'/static/signs/{row["word"].lower()}.mp4',
                    'difficulty': row.get('difficulty', 'beginner')
                }
                signs.append(sign_data)

        return signs

    def download_video(self, url, filename):
        """Download video from URL."""
        try:
            response = requests.get(url, stream=True)
            if response.ok:
                filepath = self.output_dir / filename
                with open(filepath, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        f.write(chunk)
                print(f"Downloaded: {filename}")
                return True
        except Exception as e:
            print(f"Error downloading {filename}: {e}")
        return False

    def merge_with_existing(self, new_signs):
        """Merge new signs with existing vocabulary."""
        # Load existing
        with open(self.vocab_file, 'r') as f:
            data = json.load(f)

        existing_ids = {sign['id'] for sign in data['signs']}

        # Add only new signs
        for sign in new_signs:
            if sign['id'] not in existing_ids:
                data['signs'].append(sign)

        # Save
        with open(self.vocab_file, 'w') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        print(f"Added {len(new_signs)} new signs")


# Example usage
if __name__ == '__main__':
    importer = SignImporter()

    # Option 1: Import from word list
    common_words = [
        'hello', 'goodbye', 'please', 'sorry', 'yes', 'no',
        'mother', 'father', 'sister', 'brother', 'family',
        'eat', 'drink', 'sleep', 'walk', 'run',
        'school', 'work', 'home', 'hospital', 'shop'
    ]

    # signs = importer.import_from_spreadthesign(common_words)

    # Option 2: Import from CSV
    # signs = importer.import_from_csv('signs_data.csv')

    # importer.merge_with_existing(signs)

    print("Import complete!")
    print("\nNote: This is a template. Adapt it to your chosen sign language database.")
    print("Always check API terms of use and rate limits.")
