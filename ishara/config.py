import os
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
DATASETS_DIR = BASE_DIR / "datasets"
STATIC_DIR = BASE_DIR / "static"
SIGNS_DIR = STATIC_DIR / "signs"
TTS_CACHE_DIR = STATIC_DIR / "tts_cache"


class Config:
    SECRET_KEY = os.environ.get(
        'SECRET_KEY') or 'dev-secret-key-change-in-production'
    SQLALCHEMY_DATABASE_URI = f'sqlite:///{BASE_DIR / "ishara.db"}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Dataset paths
    SIGN_VOCAB_PATH = DATASETS_DIR / "sign_vocab.json"
    PHRASE_RULES_PATH = DATASETS_DIR / "phrase_rules.json"
    STORIES_PATH = DATASETS_DIR / "stories.json"

    # Asset directories
    SIGNS_DIR = SIGNS_DIR
    TTS_CACHE_DIR = TTS_CACHE_DIR

    # Upload settings
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    ALLOWED_EXTENSIONS = {'gif', 'mp4', 'png', 'jpg', 'jpeg'}

    # Quiz settings
    QUIZ_OPTIONS_COUNT = 4
    WORDS_LEARNED_THRESHOLD = 3  # correct answers needed to mark as "learned"
