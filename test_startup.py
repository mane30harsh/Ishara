#!/usr/bin/env python3
"""Quick test to verify the app can start without errors."""

import sys
from pathlib import Path

# Test imports
try:
    from ishara.config import Config
    print("✓ Config imported successfully")

    from ishara.db.models import db
    print("✓ Database models imported successfully")

    from ishara.mapping.sign_pack import SignPack
    print("✓ SignPack imported successfully")

    from ishara.mapping.mapper import StoryMapper
    print("✓ StoryMapper imported successfully")

    from ishara.services.quiz_service import QuizService
    print("✓ QuizService imported successfully")

    from ishara.services.tts_service import TTSService
    print("✓ TTSService imported successfully")

    # Test dataset loading
    sign_pack = SignPack(Config.SIGN_VOCAB_PATH)
    print(f"✓ Loaded {len(sign_pack.get_all_signs())} signs")

    story_mapper = StoryMapper(sign_pack, Config.PHRASE_RULES_PATH)
    print("✓ StoryMapper initialized successfully")

    # Test simple mapping
    result = story_mapper.map_story("The cat is happy.")
    print(f"✓ Mapped test sentence to {len(result['all_units'])} sign units")

    print("\n✅ All startup tests passed!")
    print("\nYou can now run the app with:")
    print("  python -m ishara.app")

except Exception as e:
    print(f"\n❌ Error during startup test: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
