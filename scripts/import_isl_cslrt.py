#!/usr/bin/env python3
"""
Import ISL-CSLRT dataset into Ishara.
This dataset has folders named after signs, each containing multiple JPG frames.
"""

import json
import shutil
from pathlib import Path
from PIL import Image


def create_gif_from_frames(frames_folder, output_path, max_frames=10):
    """Create an animated GIF from JPG frames."""
    frames = sorted(frames_folder.glob('*.jpg'))[:max_frames]

    if not frames:
        return False

    images = []
    for frame_path in frames:
        try:
            img = Image.open(frame_path)
            # Resize to reasonable size (300x300)
            img.thumbnail((300, 300), Image.Resampling.LANCZOS)
            images.append(img)
        except Exception as e:
            print(f"  ⚠️  Error loading {frame_path.name}: {e}")
            continue

    if images:
        images[0].save(
            output_path,
            save_all=True,
            append_images=images[1:],
            duration=200,  # 200ms per frame
            loop=0
        )
        return True
    return False


def copy_first_frame(frames_folder, output_path):
    """Copy just the first frame as a static image."""
    frames = sorted(frames_folder.glob('*.jpg'))

    if not frames:
        return False

    try:
        # Copy and resize first frame
        img = Image.open(frames[0])
        img.thumbnail((300, 300), Image.Resampling.LANCZOS)
        img.save(output_path, 'PNG')
        return True
    except Exception as e:
        print(f"  ⚠️  Error: {e}")
        return False


def import_isl_cslrt(dataset_path, use_gif=False):
    """
    Import ISL-CSLRT dataset.

    Args:
        dataset_path: Path to ISL_CSLRT_Corpus folder
        use_gif: If True, create animated GIFs. If False, use first frame only.
    """
    dataset_path = Path(dataset_path).expanduser()
    frames_dir = dataset_path / 'Frames_Word_Level'

    if not frames_dir.exists():
        print(f"❌ Error: Frames_Word_Level not found in {dataset_path}")
        return

    signs_output = Path('static/signs')
    signs_output.mkdir(parents=True, exist_ok=True)

    print("=" * 60)
    print("ISL-CSLRT Dataset Import")
    print("=" * 60)
    print(f"📂 Dataset: {dataset_path}")
    print(f"📂 Output: {signs_output}")
    print(
        f"🎬 Mode: {'Animated GIFs' if use_gif else 'Static images (first frame)'}")
    print()

    # Get all sign folders
    sign_folders = [f for f in frames_dir.iterdir() if f.is_dir()]
    print(f"Found {len(sign_folders)} sign folders")
    print()

    signs = []
    success_count = 0

    for i, sign_folder in enumerate(sign_folders, 1):
        sign_name = sign_folder.name
        word = sign_name.lower().replace('_', ' ')

        # Create output filename
        if use_gif:
            output_filename = f"{sign_name.lower().replace(' ', '_')}.gif"
            output_path = signs_output / output_filename
            asset_type = 'gif'

            # Create GIF from frames
            success = create_gif_from_frames(sign_folder, output_path)
        else:
            output_filename = f"{sign_name.lower().replace(' ', '_')}.png"
            output_path = signs_output / output_filename
            asset_type = 'png'

            # Copy first frame
            success = copy_first_frame(sign_folder, output_path)

        if success:
            # Create sign entry
            sign = {
                'id': f'word_{sign_name.lower().replace(" ", "_")}',
                'type': 'word',
                'language': 'ISL',
                'text': word,
                'gloss': sign_name,
                'synonyms': [],
                'asset_type': asset_type,
                'asset_path': f'/static/signs/{output_filename}',
                'difficulty': 'intermediate',
                'category': 'general',
                'source': 'ISL-CSLRT'
            }
            signs.append(sign)
            success_count += 1

            if i % 20 == 0:
                print(f"  ✓ Processed {i}/{len(sign_folders)} signs...")
        else:
            print(f"  ⚠️  Skipped: {sign_name} (no frames found)")

    print()
    print(f"✅ Successfully imported {success_count} signs")
    print()

    # Save to JSON
    output_file = Path('datasets/sign_vocab_isl_cslrt.json')

    # Backup existing
    if output_file.exists():
        backup = output_file.parent / 'sign_vocab_backup_isl_import.json'
        shutil.copy(output_file, backup)
        print(f"📁 Backup: {backup}")

    data = {'signs': signs}
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"💾 Saved: {output_file}")
    print()
    print("=" * 60)
    print("Next Steps:")
    print("=" * 60)
    print("1. Review the imported signs:")
    print(f"   cat {output_file}")
    print()
    print("2. Replace your current dataset:")
    print(f"   cp {output_file} datasets/sign_vocab.json")
    print()
    print("3. Restart the app:")
    print("   python3 -m ishara.app")
    print()
    print("=" * 60)


def main():
    import sys

    print("=" * 60)
    print("ISL-CSLRT Dataset Importer")
    print("=" * 60)
    print()

    # Check if dataset path provided
    if len(sys.argv) > 1:
        dataset_path = sys.argv[1]
    else:
        dataset_path = input(
            "Enter path to ISL_CSLRT_Corpus folder [~/Desktop/ISL_CSLRT_Corpus]: ").strip()
        if not dataset_path:
            dataset_path = "~/Desktop/ISL_CSLRT_Corpus"

    # Ask about GIF vs static
    print()
    print("Choose import mode:")
    print("  1. Static images (first frame only) - FAST, smaller files")
    print("  2. Animated GIFs (all frames) - SLOW, larger files, better quality")
    print()
    choice = input("Enter choice [1]: ").strip()
    use_gif = (choice == '2')

    print()
    import_isl_cslrt(dataset_path, use_gif)


if __name__ == '__main__':
    main()
