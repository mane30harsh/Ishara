# Ishara - Sign Language Story Converter

Ishara is a Flask web application that converts children's stories into sign language visual sequences with interactive learning features.

## Features

- **Story Reader**: Convert text stories into sign language sequences with playback controls
- **Phrase-First NLP Mapping**: Intelligent text-to-sign conversion that prioritizes phrases over individual words
- **Learning Mode**: Interactive quizzes with progress tracking
- **Admin Panel**: Manage signs, phrases, and stories through a web interface
- **Text-to-Speech**: Optional audio narration for stories
- **Progress Tracking**: SQLite database tracks quiz performance and learning progress

## Installation

### Requirements

- Python 3.11+
- pip

### Setup

1. Clone or extract the project:
```bash
cd ishara
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
python -m ishara.app
```

4. Open your browser to:
```
http://127.0.0.1:5000
```

## How It Works

### Phrase-First NLP Mapping

Unlike traditional word-by-word translation, Ishara uses a **phrase-first approach**:

1. **Text Normalization**: Converts text to lowercase, removes extra whitespace
2. **Sentence Splitting**: Breaks text into individual sentences
3. **Phrase Detection** (FIRST): Uses a Trie data structure to match the longest phrases first
   - Example: "once upon a time" is matched as a single phrase, not 4 separate words
   - Greedy longest-match algorithm ensures maximum phrase coverage
4. **Word Mapping**: Remaining tokens are mapped as individual words
5. **Fallback Logic**:
   - **Synonym matching**: "kitty" → "cat"
   - **Lemmatization**: "playing" → "play", "cats" → "cat"

This approach is more accurate for sign language because:
- Many phrases have unique signs that differ from word-by-word translation
- Reduces ambiguity and improves comprehension
- Matches how sign language naturally works (conceptual rather than literal)

### Architecture

```
ishara/
├── app.py                 # Flask application and routes
├── config.py              # Configuration settings
├── nlp/                   # NLP processing modules
│   ├── normalize.py       # Text normalization
│   ├── sentence_split.py  # Sentence segmentation
│   ├── phrase_matcher.py  # Trie-based phrase matching
│   └── lemmatize.py       # Rule-based lemmatization
├── mapping/               # Sign mapping logic
│   ├── sign_pack.py       # Sign vocabulary loader and indexer
│   └── mapper.py          # Story-to-sign mapper
├── db/                    # Database models
│   ├── models.py          # SQLAlchemy models
│   └── session.py         # Session management
├── services/              # Business logic services
│   ├── quiz_service.py    # Quiz generation and scoring
│   └── tts_service.py     # Text-to-speech with caching
└── templates/             # Jinja2 HTML templates
```

## Dataset Schemas

### sign_vocab.json

```json
{
  "signs": [
    {
      "id": "unique_identifier",
      "type": "word" | "phrase",
      "language": "ISL",
      "text": "the sign text",
      "gloss": "SIGN-GLOSS",
      "synonyms": ["synonym1", "synonym2"],
      "asset_type": "png" | "gif" | "mp4",
      "asset_path": "/static/signs/filename.png",
      "difficulty": "beginner" | "intermediate" | "advanced"
    }
  ]
}
```

### phrase_rules.json

```json
{
  "phrases": [
    {
      "phrase": "phrase text in lowercase",
      "priority": 0,
      "notes": "optional description"
    }
  ]
}
```

**Note**: Higher priority phrases are matched first when there are conflicts.

### stories.json

```json
{
  "stories": [
    {
      "story_id": "unique_id",
      "title": "Story Title",
      "level": "Beginner" | "Intermediate" | "Advanced",
      "text": "The full story text..."
    }
  ]
}
```

## Adding New Content

### Adding a New Sign

**Option 1: Via Admin Panel**
1. Navigate to `/admin/signs`
2. Fill in the form with sign details
3. Upload an asset file (PNG, GIF, or MP4)
4. Click "Add Sign"

**Option 2: Manually Edit JSON**
1. Open `datasets/sign_vocab.json`
2. Add a new entry to the `signs` array
3. Place the asset file in `static/signs/`
4. Restart the application

### Adding a New Phrase Rule

1. Navigate to `/admin/phrases`
2. Enter the phrase text (lowercase)
3. Set priority (higher = matched first)
4. Add optional notes
5. Click "Add Phrase Rule"

**Important**: Make sure a corresponding sign exists in `sign_vocab.json` with `type: "phrase"` and matching text.

### Adding a New Story

1. Navigate to `/admin/stories`
2. Fill in story ID, title, level, and text
3. Click "Add Story"

## Validation

Run the dataset validation script to check for errors:

```bash
python scripts/validate_dataset.py
```

This checks for:
- Duplicate IDs
- Missing required fields
- Missing asset files
- Invalid JSON syntax
- Phrase overlaps (warnings)

## Running Tests

Run the test suite with pytest:

```bash
pytest tests/
```

Tests cover:
- Phrase matching correctness (longest match priority)
- Sign lookup with synonyms and lemmatization
- Fallback behavior
- Multiple sentence handling

## Project Structure

```
ishara/
├── ishara/               # Main application package
│   ├── app.py
│   ├── config.py
│   ├── nlp/
│   ├── mapping/
│   ├── db/
│   ├── services/
│   └── templates/
├── static/               # Static assets
│   ├── css/
│   ├── signs/           # Sign visual assets
│   └── tts_cache/       # Cached TTS audio
├── datasets/            # JSON datasets
│   ├── sign_vocab.json
│   ├── phrase_rules.json
│   └── stories.json
├── scripts/             # Utility scripts
│   └── validate_dataset.py
├── tests/               # Test suite
├── requirements.txt
└── README.md
```

## Key Differences from Kahani

Ishara is a **completely new implementation** with:

1. **Different Architecture**: Flask-based web app vs Android app
2. **New NLP Engine**: Custom Trie-based phrase matcher with longest-match algorithm
3. **New Dataset Format**: JSON-based with extensible schema
4. **Learning Mode**: Quiz system with progress tracking (not in Kahani)
5. **Admin Panel**: Web-based content management
6. **Phrase-First Approach**: Prioritizes phrase detection before word mapping
7. **Fallback System**: Synonym + lemmatization fallbacks

## Technical Highlights

### Trie-Based Phrase Matching

The `PhraseMatcher` class uses a Trie (prefix tree) for efficient phrase detection:
- O(n) time complexity for matching where n = number of words
- Greedy longest-match ensures maximum phrase coverage
- Case-insensitive matching

### Session Management

Temporary sessions store mapping results without database overhead:
- UUID-based session IDs
- In-memory storage for fast access
- Automatic cleanup of old sessions

### Quiz Algorithm

- Random question generation from story vocabulary
- 4-option multiple choice
- Tracks attempts and correct answers per sign
- Marks signs as "learned" after N correct answers

## TTS Implementation

Uses gTTS (Google Text-to-Speech) with caching:
- Audio files cached in `static/tts_cache/`
- MD5 hash-based filenames prevent duplicates
- Toggle on/off per story

## Database Schema

### QuizAttempt
- `id`: Primary key
- `sign_key`: Sign identifier
- `is_correct`: Boolean
- `timestamp`: DateTime
- `session_id`: Optional session reference

### SignProgress
- `id`: Primary key
- `sign_key`: Unique sign identifier
- `attempts`: Total attempts
- `correct_count`: Correct answers
- `last_seen`: Last practice time
- `is_learned`: Boolean flag

## License

This project is provided as-is for educational purposes.

## Contributing

To extend Ishara:

1. Add new NLP features in `ishara/nlp/`
2. Extend the mapper in `ishara/mapping/mapper.py`
3. Add new routes in `ishara/app.py`
4. Create new templates in `ishara/templates/`
5. Add tests in `tests/`

## Troubleshooting

**Issue**: Signs not displaying
- Check that asset files exist in `static/signs/`
- Verify `asset_path` in `sign_vocab.json` is correct

**Issue**: Phrases not being detected
- Ensure phrase exists in both `phrase_rules.json` AND `sign_vocab.json`
- Check that phrase text matches exactly (case-insensitive)

**Issue**: TTS not working
- Check internet connection (gTTS requires online access)
- Verify `static/tts_cache/` directory exists and is writable

**Issue**: Database errors
- Delete `ishara.db` and restart the app to recreate tables
