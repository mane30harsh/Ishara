import os
from pathlib import Path
from gtts import gTTS
import hashlib


class TTSService:
    """
    Text-to-speech service using gTTS (Google Text-to-Speech).
    Caches generated audio files to avoid repeated API calls.
    """

    def __init__(self, cache_dir: Path):
        self.cache_dir = cache_dir
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def _get_cache_path(self, text: str, lang: str = 'en') -> Path:
        """Generate cache file path based on text hash."""
        text_hash = hashlib.md5(f"{text}_{lang}".encode()).hexdigest()
        return self.cache_dir / f"{text_hash}.mp3"

    def generate_audio(self, text: str, lang: str = 'en') -> str:
        """
        Generate audio for text and return relative path.
        Uses cache if available.
        """
        cache_path = self._get_cache_path(text, lang)

        # Return cached file if exists
        if cache_path.exists():
            return f"/static/tts_cache/{cache_path.name}"

        # Generate new audio
        try:
            tts = gTTS(text=text, lang=lang, slow=False)
            tts.save(str(cache_path))
            return f"/static/tts_cache/{cache_path.name}"
        except Exception as e:
            print(f"TTS generation failed: {e}")
            return None

    def clear_cache(self):
        """Clear all cached audio files."""
        for file in self.cache_dir.glob("*.mp3"):
            file.unlink()
