#!/usr/bin/env python3
"""
Manually import a downloaded ISL dataset into Ishara.
Works with any dataset structure - you just need to tell it where things are.
"""

import json
import shutil
import csv
from pathlib import Path


class ManualDatasetImporter:
    """Import manually downloaded ISL dataset."""

    def __init__(self, dataset_path):
        self.dataset_path = Path(dataset_path)
        self.signs_dir = Path('static/signs')
        self.signs_dir.mkdir(parents=True, exist_ok=True)
        self.output_file = Path('datasets/sign_vocab_imported.json')

    def import_from_folder(self, videos_folder, labels_file=None):
        """
        Import from a folder of videos.

        Args:
            videos_folder: Path to folder containing video files
            labels_file: Optional CSV/JSON file with labels
        """
        print("=" * 60)
        print("Manual Dataset Import")
        print("=" * 60)
        print()
        print(f"📂 Dataset path: {self.dataset_path}")
        print(f"📂 Videos folder: {videos_folder}")
        print(f"📄 Labels file: {labels_file or 'Auto-detect from filenames'}")
        print()

        videos_path = self.dataset_path / videos_folder

        if not videos_path.exists():
            print(f"❌ Error: Videos folder not found: {videos_path}")
            print("\nPlease check:")
            print(f"  1. Dataset is extracted to: {self.dataset_path}")
            print(f"  2. Videos are in: {videos_folder}")
            return

        # Load labels if provided
        labels = {}
        if labels_file:
            labels = self._load_labels(self.dataset_path / labels_file)

        # Process videos
        signs = []
        video_files = list(videos_path.glob('*.*'))

        print(f"Found {len(video_files)} video files")
        print()

        for i, video_file in enumerate(video_files):
            # Skip non-video files
            if video_file.suffix.lower() not in ['.mp4', '.avi', '.mov', '.gif', '.webm']:
                continue

            # Get word from filename or labels
            word = self._extract_word(video_file, labels)

            if not word:
                print(
                    f"⚠️  Skipped: {video_file.name} (couldn't extract word)")
                continue

            # Copy video to static/signs/
            dest_filename = f"{word.replace(' ', '_')}{video_file.suffix}"
            dest_path = self.signs_dir / dest_filename

            try:
                shutil.copy(video_file, dest_path)

                # Create sign entry
                sign = {
                    'id': f'word_{word.replace(" ", "_")}',
                    'type': 'word',
                    'language': 'ISL',
                    'text': word,
                    'gloss': word.upper(),
                    'synonyms': [],
                    'asset_type': video_file.suffix[1:],  # Remove the dot
                    'asset_path': f'/static/signs/{dest_filename}',
                    'difficulty': 'beginner',
                    'source': 'manual_import'
                }

                signs.append(sign)

                if (i + 1) % 50 == 0:
                    print(f"  Processed {i + 1} videos...")

            except Exception as e:
                print(f"⚠️  Error processing {video_file.name}: {e}")
                continue

        print()
        print(f"✅ Successfully imported {len(signs)} signs")

        # Save
        self._save_signs(signs)

        return signs

    def _load_labels(self, labels_file):
        """Load labels from CSV or JSON file."""
        labels = {}

        if not labels_file.exists():
            return labels

        try:
            if labels_file.suffix == '.csv':
                with open(labels_file, 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        # Try common column names
                        filename = row.get('filename') or row.get(
                            'video') or row.get('file')
                        word = row.get('word') or row.get(
                            'label') or row.get('gloss')
                        if filename and word:
                            labels[filename] = word.lower()

            elif labels_file.suffix == '.json':
                with open(labels_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    # Handle different JSON structures
                    if isinstance(data, list):
                        for item in data:
                            filename = item.get(
                                'filename') or item.get('video')
                            word = item.get('word') or item.get('label')
                            if filename and word:
                                labels[filename] = word.lower()
                    elif isinstance(data, dict):
                        labels = {k: v.lower() for k, v in data.items()}

            print(f"✓ Loaded {len(labels)} labels from {labels_file.name}")

        except Exception as e:
            print(f"⚠️  Error loading labels: {e}")

        return labels

    def _extract_word(self, video_file, labels):
        """Extract word from filename or labels."""
        filename = video_file.name

        # Try labels first
        if filename in labels:
            return labels[filename]

        # Try to extract from filename
        # Common patterns: "word_001.mp4", "001_word.mp4", "word.mp4"
        name = video_file.stem  # Filename without extension

        # Remove common prefixes/suffixes
        name = name.replace('_001', '').replace('_01', '').replace('_1', '')
        name = name.replace('001_', '').replace('01_', '').replace('1_', '')

        # Remove numbers
        import re
        name = re.sub(r'\d+', '', name)

        # Clean up
        name = name.strip('_- ')
        name = name.replace('_', ' ')
        name = name.lower()

        return name if name else None

    def _save_signs(self, signs):
        """Save signs to JSON file."""
        # Backup existing
        if self.output_file.exists():
            backup = self.output_file.parent / 'sign_vocab_backup_before_import.json'
            shutil.copy(self.output_file, backup)
            print(f"📁 Backup saved: {backup}")

        # Save new data
        data = {'signs': signs}
        with open(self.output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        print(f"✅ Saved to: {self.output_file}")
        print()
        print("Next steps:")
        print(f"  1. Review: {self.output_file}")
        print(f"  2. Use: cp {self.output_file} datasets/sign_vocab.json")
        print("  3. Run: python3 -m ishara.app")


def main():
    """Interactive import process."""
    print("=" * 60)
    print("Ishara - Manual Dataset Import")
    print("=" * 60)
    print()
    print("This script helps you import a manually downloaded ISL dataset.")
    print()

    # Get dataset path
    dataset_path = input(
        "Enter path to downloaded dataset (e.g., ~/Downloads/ISL-CSLTR): ").strip()
    dataset_path = Path(dataset_path).expanduser()

    if not dataset_path.exists():
        print(f"❌ Error: Path not found: {dataset_path}")
        return

    print(f"\n✓ Found dataset at: {dataset_path}")
    print()

    # List contents
    print("Contents:")
    for item in dataset_path.iterdir():
        print(f"  - {item.name}")
    print()

    # Get videos folder
    videos_folder = input(
        "Enter videos folder name (e.g., 'videos' or 'data'): ").strip()

    # Get labels file (optional)
    labels_file = input(
        "Enter labels file name (optional, press Enter to skip): ").strip()
    labels_file = labels_file if labels_file else None

    # Import
    importer = ManualDatasetImporter(dataset_path)
    signs = importer.import_from_folder(videos_folder, labels_file)

    if signs:
        print()
        print("=" * 60)
        print("✅ Import Complete!")
        print("=" * 60)
        print(f"📊 Imported {len(signs)} signs")
        print()
        print("To use in your app:")
        print("  cp datasets/sign_vocab_imported.json datasets/sign_vocab.json")
        print("  python3 -m ishara.app")


if __name__ == '__main__':
    main()
