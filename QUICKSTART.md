# Ishara - Quick Start Guide

## Installation & Running

### Option 1: Quick Start Script (Recommended)

```bash
chmod +x run.sh
./run.sh
```

This script will:
1. Create a virtual environment (if needed)
2. Install dependencies
3. Validate datasets
4. Start the Flask application

### Option 2: Manual Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Validate datasets (optional but recommended)
python scripts/validate_dataset.py

# Run the application
python -m ishara.app
```

### Option 3: With Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate  # On macOS/Linux
# or
venv\Scripts\activate  # On Windows

# Install dependencies
pip install -r requirements.txt

# Run the app
python -m ishara.app
```

## Access the Application

Open your browser to:
```
http://127.0.0.1:5000
```

## First Steps

### 1. Try a Sample Story

1. Click "Browse Sample Stories" on the home page
2. Select "The Cat and the Dog"
3. Click "Load Story"
4. Click "Generate Signs"
5. Use the playback controls to view the sign sequence

### 2. Enter Your Own Story

1. On the home page, paste or type a story in the text area
2. Optionally enable Text-to-Speech
3. Click "Generate Signs"
4. View the sign sequence with playback controls

### 3. Practice with Quizzes

1. After generating signs, click "View Vocabulary & Start Quiz"
2. Review the vocabulary list
3. Click "Start Quiz"
4. Answer questions by selecting the correct meaning
5. View your progress on the Profile page

### 4. Manage Content (Admin)

1. Click "Admin" in the navigation
2. Choose what to manage:
   - **Signs**: Add new sign vocabulary with asset files
   - **Phrases**: Configure phrase matching rules
   - **Stories**: Add sample stories

## Testing

### Run All Tests

```bash
pytest tests/ -v
```

### Run Specific Tests

```bash
# Test phrase matching
pytest tests/test_phrase_matcher.py -v

# Test story mapping
pytest tests/test_mapper.py -v
```

### Validate Datasets

```bash
python scripts/validate_dataset.py
```

## Project Structure

```
ishara/
├── ishara/              # Main application code
│   ├── app.py          # Flask routes
│   ├── config.py       # Configuration
│   ├── nlp/            # NLP processing
│   ├── mapping/        # Sign mapping logic
│   ├── db/             # Database models
│   ├── services/       # Business logic
│   └── templates/      # HTML templates
├── static/             # Static assets
│   ├── css/           # Stylesheets
│   ├── signs/         # Sign images/videos
│   └── tts_cache/     # TTS audio cache
├── datasets/          # JSON datasets
│   ├── sign_vocab.json
│   ├── phrase_rules.json
│   └── stories.json
├── tests/             # Test suite
├── scripts/           # Utility scripts
└── README.md          # Full documentation
```

## Common Tasks

### Add a New Sign

**Via Admin Panel:**
1. Go to `/admin/signs`
2. Fill in the form
3. Upload an asset file (PNG, GIF, or MP4)
4. Click "Add Sign"

**Manually:**
1. Add entry to `datasets/sign_vocab.json`
2. Place asset file in `static/signs/`
3. Restart the app

### Add a New Phrase Rule

1. Go to `/admin/phrases`
2. Enter the phrase (lowercase)
3. Set priority (higher = matched first)
4. Click "Add Phrase Rule"
5. Make sure a corresponding sign exists in `sign_vocab.json`

### Add a New Story

1. Go to `/admin/stories`
2. Fill in story details
3. Click "Add Story"

## Troubleshooting

### Port Already in Use

If port 5000 is already in use, modify `ishara/app.py`:

```python
if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5001)  # Change port
```

### Missing Dependencies

```bash
pip install -r requirements.txt
```

### Database Errors

Delete the database and restart:

```bash
rm ishara.db
python -m ishara.app
```

### Signs Not Displaying

1. Check that asset files exist in `static/signs/`
2. Verify paths in `sign_vocab.json` are correct
3. Run validation: `python scripts/validate_dataset.py`

### Phrases Not Detected

1. Ensure phrase exists in both `phrase_rules.json` AND `sign_vocab.json`
2. Check that phrase text matches exactly (case-insensitive)
3. Run validation to check for issues

## Features Overview

### Story Reader
- Convert text to sign sequences
- Playback controls (play, pause, next, previous)
- Adjustable playback speed
- Show/hide subtitles
- Optional TTS audio narration

### Learning Mode
- Vocabulary list from stories
- Multiple-choice quizzes
- Progress tracking
- Learning statistics

### Admin Panel
- Manage sign vocabulary
- Configure phrase rules
- Add/edit sample stories
- Upload asset files

## Next Steps

1. **Read the full README.md** for detailed documentation
2. **Check ARCHITECTURE.md** for technical details
3. **Explore the code** in `ishara/` directory
4. **Add your own content** via the admin panel
5. **Extend the system** with new features

## Key Concepts

### Phrase-First Mapping

Ishara uses a unique phrase-first approach:

1. **Phrases First**: Detects multi-word phrases before individual words
2. **Longest Match**: Always matches the longest phrase possible
3. **Fallback Logic**: Uses synonyms and lemmatization for unknown words

Example:
- Input: "Once upon a time, a cat played"
- Detected: "once upon a time" (phrase), "cat" (word), "play" (lemma of "played")

### Trie-Based Matching

Uses a Trie data structure for efficient phrase detection:
- O(n) time complexity
- Greedy longest-match algorithm
- Case-insensitive matching

### Learning Progress

Tracks your quiz performance:
- Attempts per sign
- Correct answer count
- "Learned" status after N correct answers
- Overall accuracy percentage

## Support

For issues or questions:
1. Check the README.md for detailed documentation
2. Run validation: `python scripts/validate_dataset.py`
3. Check test results: `pytest tests/ -v`
4. Review ARCHITECTURE.md for technical details

## License

This project is provided as-is for educational purposes.

---

**Happy Learning! 🤟**
