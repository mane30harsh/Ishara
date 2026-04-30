#!/usr/bin/env python3
"""
Download and convert CISLR dataset from Hugging Face to Ishara format.
CISLR: Corpus for Indian Sign Language Recognition
- 4,700 words with videos
- Source: https://huggingface.co/datasets/Exploration-Lab/CISLR
"""

import json
import shutil
from pathlib import Path


def download_cislr():
    """
    Download CISLR dataset from Hugging Face.
    Requires: pip install datasets huggingface_hub
    """
    print("📥 Downloading CISLR dataset from Hugging Face...")
    print("This may take a while (large dataset)...")
    print()

    try:
        from datasets import load_dataset

        # Load dataset
        print("Loading dataset...")
        dataset = load_dataset("Exploration-Lab/CISLR", split="train")

        print(f"✓ Loaded {len(dataset)} sign videos")
        return dataset

    except ImportError:
        print("❌ Error: Required packages not installed")
        print()
        print("Please install:")
        print("  pip3 install datasets huggingface_hub")
        return None
    except Exception as e:
        print(f"❌ Error downloading dataset: {e}")
        print()
        print("Alternative: Download manually from:")
        print("  https://huggingface.co/datasets/Exploration-Lab/CISLR")
        return None


def convert_to_ishara(dataset, max_signs=500):
    """
    Convert CISLR dataset to Ishara format.
    Start with first 500 signs to keep it manageable.
    """
    print(f"\n🔄 Converting to Ishara format (first {max_signs} signs)...")

    ishara_signs = []
    signs_dir = Path('static/signs')
    signs_dir.mkdir(parents=True, exist_ok=True)

    # Process dataset
    processed = 0
    for idx, item in enumerate(dataset):
        if processed >= max_signs:
            break

        try:
            # Extract word/gloss
            word = item.get('word', item.get('gloss', f'sign_{idx}')).lower()

            # Skip if already processed
            if any(s['text'] == word for s in ishara_signs):
                continue

            # Create sign entry
            sign = {
                'id': f'word_{word.replace(" ", "_")}',
                'type': 'word',
                'language': 'ISL',
                'text': word,
                'gloss': word.upper(),
                'synonyms': [],
                'asset_type': 'mp4',
                'asset_path': f'/static/signs/{word.replace(" ", "_")}.mp4',
                'difficulty': 'beginner',
                'source': 'CISLR'
            }

            ishara_signs.append(sign)
            processed += 1

            if processed % 50 == 0:
                print(f"  Processed {processed} signs...")

        except Exception as e:
            print(f"  ⚠️  Skipped sign {idx}: {e}")
            continue

    print(f"✓ Converted {len(ishara_signs)} unique signs")
    return ishara_signs


def save_to_ishara_format(signs):
    """Save converted signs to Ishara format."""
    output_file = Path('datasets/sign_vocab_cislr.json')

    # Backup existing
    existing_file = Path('datasets/sign_vocab.json')
    if existing_file.exists():
        backup = Path('datasets/sign_vocab_backup_before_cislr.json')
        shutil.copy(existing_file, backup)
        print(f"\n📁 Backup saved: {backup}")

    # Save new dataset
    data = {'signs': signs}
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"✅ Saved to: {output_file}")
    print()
    print("To use this dataset:")
    print("  1. Review the file: datasets/sign_vocab_cislr.json")
    print("  2. Download actual videos (see instructions below)")
    print("  3. Replace datasets/sign_vocab.json with this file")
    print("  4. Run: python -m ishara.app")

    return output_file


def main():
    """Main conversion process."""
    print("=" * 60)
    print("CISLR Dataset Downloader & Converter")
    print("=" * 60)
    print()

    # Step 1: Download
    dataset = download_cislr()
    if not dataset:
        return

    # Step 2: Convert
    signs = convert_to_ishara(dataset, max_signs=500)

    # Step 3: Save
    output_file = save_to_ishara_format(signs)

    print()
    print("=" * 60)
    print("✅ Conversion Complete!")
    print("=" * 60)
    print()
    print(f"📊 Total signs: {len(signs)}")
    print(f"📁 Output file: {output_file}")
    print()
    print("⚠️  NOTE: Videos need to be downloaded separately")
    print("The dataset provides video URLs/paths that need to be downloaded")
    print()
    print("Next steps:")
    print("  1. Install: pip3 install datasets huggingface_hub")
    print("  2. Run: python3 scripts/download_cislr_dataset.py")
    print("  3. Download videos (manual or script)")
    print("  4. Test in app")


if __name__ == '__main__':
    main()
