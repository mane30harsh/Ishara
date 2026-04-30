# Ishara Architecture Documentation

## Overview

Ishara is a Flask-based web application that converts text stories into sign language visual sequences using a phrase-first NLP approach. This document details the technical architecture and design decisions.

## Core Design Principles

1. **Phrase-First Mapping**: Prioritize multi-word phrases over individual words for more accurate sign language representation
2. **Modular Architecture**: Separate concerns into distinct modules (NLP, mapping, services, database)
3. **Extensible Datasets**: JSON-based datasets that can be easily edited and extended
4. **Progressive Fallbacks**: Multiple lookup strategies (direct → synonym → lemma) for robust mapping
5. **Stateless Sessions**: In-memory session management for temporary story mappings

## System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                     Flask Web App                        │
│                      (app.py)                            │
└─────────────────────────────────────────────────────────┘
                           │
        ┌──────────────────┼──────────────────┐
        │                  │                  │
        ▼                  ▼                  ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│   NLP Layer  │  │ Mapping Layer│  │   Services   │
│              │  │              │  │              │
│ - Normalize  │  │ - SignPack   │  │ - Quiz       │
│ - Sentence   │  │ - Mapper     │  │ - TTS        │
│ - Phrase     │  │              │  │              │
│ - Lemmatize  │  │              │  │              │
└──────────────┘  └──────────────┘  └──────────────┘
        │                  │                  │
        └──────────────────┼──────────────────┘
                           │
                           ▼
                  ┌──────────────┐
                  │   Database   │
                  │  (SQLite)    │
                  │              │
                  │ - Attempts   │
                  │ - Progress   │
                  └──────────────┘
```

## Data Flow

### Story Mapping Flow

```
User Input (Text)
    │
    ▼
Normalize Text (lowercase, clean whitespace)
    │
    ▼
Split into Sentences
    │
    ▼
For Each Sentence:
    │
    ├─► Phrase Matcher (Trie-based)
    │   └─► Match longest phrases first
    │
    ├─► Word Tokenization
    │   └─► Process remaining words
    │
    └─► For Each Token:
        │
        ├─► Direct Lookup (text index)
        │
        ├─► Synonym Lookup (if not found)
        │
        └─► Lemma Lookup (if still not found)
            │
            ▼
        Create SignUnit
            │
            ▼
    Aggregate into Mapping Result
```

### Quiz Flow

```
Story Mapping
    │
    ▼
Extract Unique Vocabulary
    │
    ▼
Generate Question:
    │
    ├─► Select random sign
    ├─► Generate 3 wrong options
    └─► Shuffle options
    │
    ▼
User Answers
    │
    ▼
Record Attempt (DB)
    │
    ▼
Update Progress (DB)
    │
    └─► Mark as "learned" if threshold reached
```

## Key Components

### 1. NLP Layer (`ishara/nlp/`)

#### normalize.py
- **Purpose**: Clean and standardize input text
- **Functions**:
  - `normalize_text()`: Lowercase, remove extra whitespace, normalize unicode
  - `clean_token()`: Remove punctuation from individual tokens
- **Design**: Simple rule-based approach for predictable behavior

#### sentence_split.py
- **Purpose**: Segment text into sentences
- **Algorithm**: Regex-based splitting on `.!?` followed by space/newline
- **Trade-offs**: Simple but effective for children's stories; may need enhancement for complex punctuation

#### phrase_matcher.py
- **Purpose**: Efficient phrase detection using Trie data structure
- **Algorithm**: 
  - Build Trie from phrase rules
  - Greedy longest-match traversal
  - O(n) time complexity where n = number of words
- **Key Feature**: Ensures longest phrases matched first (e.g., "best friend" before "friend")

#### lemmatize.py
- **Purpose**: Convert words to base forms
- **Approach**: Rule-based patterns for common English morphology
- **Coverage**:
  - Irregular verbs (was→be, went→go)
  - Irregular plurals (children→child)
  - Regular patterns (-ing, -ed, -s, -es, -ies)
- **Trade-offs**: Fast and predictable but limited coverage vs. NLP libraries

### 2. Mapping Layer (`ishara/mapping/`)

#### sign_pack.py
- **Purpose**: Load and index sign vocabulary for fast lookup
- **Data Structures**:
  - `text_index`: Direct text → sign mapping
  - `synonym_index`: Synonym → sign mapping
  - `phrase_index`: Phrase-specific index
  - `word_index`: Word-specific index
- **Methods**:
  - `lookup()`: Direct text lookup
  - `lookup_with_synonyms()`: Text + synonym lookup
  - `get_phrase_sign()`: Phrase-specific lookup
  - `reload()`: Hot-reload vocabulary without restart

#### mapper.py
- **Purpose**: Orchestrate text-to-sign conversion
- **Key Class**: `StoryMapper`
- **Process**:
  1. Load phrase rules into PhraseMatcher
  2. For each sentence:
     - Match phrases using Trie
     - Map remaining words with fallbacks
     - Create SignUnit objects
  3. Aggregate results with metadata
- **Output**: Structured mapping with sentences, units, and metadata

### 3. Services Layer (`ishara/services/`)

#### quiz_service.py
- **Purpose**: Quiz generation and progress tracking
- **Features**:
  - Random question generation
  - Multiple-choice option generation
  - Attempt recording
  - Progress calculation
  - Statistics aggregation
- **Database Integration**: Uses SQLAlchemy models

#### tts_service.py
- **Purpose**: Text-to-speech with caching
- **Implementation**: gTTS (Google Text-to-Speech)
- **Caching Strategy**:
  - MD5 hash of text + language as filename
  - Check cache before API call
  - Store in `static/tts_cache/`
- **Trade-offs**: Requires internet but high-quality output

### 4. Database Layer (`ishara/db/`)

#### models.py
- **QuizAttempt**: Individual quiz answers
  - Tracks sign_key, correctness, timestamp
  - Indexed by sign_key and session_id
- **SignProgress**: Aggregate learning progress
  - Tracks attempts, correct_count, last_seen
  - `is_learned` flag based on threshold
  - Unique constraint on sign_key

#### session.py
- **Purpose**: In-memory session management
- **Design Decision**: Use memory instead of DB for temporary data
- **Benefits**:
  - Fast access
  - No DB overhead for temporary mappings
  - Automatic cleanup
- **Trade-offs**: Lost on server restart (acceptable for MVP)

## Design Decisions

### Why Phrase-First?

Sign languages are conceptual rather than literal. Many phrases have unique signs that differ from word-by-word translation:
- "once upon a time" has a single sign in many sign languages
- "thank you" is one gesture, not two separate signs
- Phrase-first approach matches natural sign language structure

### Why Trie for Phrase Matching?

- **Efficiency**: O(n) time complexity for matching
- **Longest Match**: Natural support for greedy longest-match
- **Scalability**: Handles hundreds of phrases efficiently
- **Simplicity**: Clean implementation without external dependencies

### Why Rule-Based Lemmatization?

- **Predictability**: Consistent behavior for testing
- **Speed**: No model loading overhead
- **Transparency**: Easy to debug and extend
- **Sufficient**: Covers common patterns in children's stories

### Why JSON Datasets?

- **Human-Readable**: Easy to edit manually
- **Version Control**: Git-friendly format
- **No Schema Migration**: Simple to extend with new fields
- **Portable**: Works across platforms without binary dependencies

### Why In-Memory Sessions?

- **Performance**: Instant access without DB queries
- **Simplicity**: No schema design for temporary data
- **Stateless**: Each story mapping is independent
- **Acceptable Trade-off**: Loss on restart is acceptable for MVP

## Scalability Considerations

### Current Limitations

1. **In-Memory Sessions**: Limited by server RAM
2. **Single-Process**: No horizontal scaling
3. **SQLite**: Single-writer limitation
4. **No Caching**: Sign lookups not cached

### Future Enhancements

1. **Redis Sessions**: Move sessions to Redis for persistence and scaling
2. **PostgreSQL**: Upgrade to PostgreSQL for production
3. **Caching Layer**: Add Redis/Memcached for sign lookups
4. **CDN**: Serve static assets from CDN
5. **Background Jobs**: Use Celery for TTS generation
6. **API Layer**: Add REST API for mobile apps

## Testing Strategy

### Unit Tests
- Phrase matcher correctness
- Lemmatization rules
- Sign lookup with fallbacks
- Mapper output structure

### Integration Tests
- End-to-end story mapping
- Quiz generation and scoring
- Database operations
- Session management

### Validation
- Dataset schema validation
- Asset file existence
- Duplicate detection
- Phrase overlap warnings

## Security Considerations

1. **File Uploads**: Whitelist allowed extensions, use secure_filename
2. **SQL Injection**: SQLAlchemy ORM prevents injection
3. **XSS**: Jinja2 auto-escaping enabled
4. **CSRF**: Add Flask-WTF for production
5. **Input Validation**: Validate all user inputs
6. **Rate Limiting**: Add Flask-Limiter for production

## Performance Optimization

### Current Optimizations
1. **Indexed Lookups**: Multiple indices in SignPack
2. **Trie Structure**: Efficient phrase matching
3. **TTS Caching**: Avoid repeated API calls
4. **Static Assets**: Served directly by Flask

### Future Optimizations
1. **Lazy Loading**: Load datasets on-demand
2. **Query Optimization**: Add DB indices
3. **Asset Compression**: Compress images/videos
4. **Pagination**: Paginate large lists
5. **Async Processing**: Use async for I/O operations

## Deployment Recommendations

### Development
```bash
python -m ishara.app
```

### Production
```bash
gunicorn -w 4 -b 0.0.0.0:8000 ishara.app:app
```

### Environment Variables
- `SECRET_KEY`: Flask secret key
- `DATABASE_URL`: Database connection string
- `FLASK_ENV`: production/development

### Infrastructure
- **Web Server**: Nginx reverse proxy
- **WSGI Server**: Gunicorn with multiple workers
- **Database**: PostgreSQL with connection pooling
- **Cache**: Redis for sessions and caching
- **Storage**: S3 for sign assets
- **Monitoring**: Sentry for error tracking

## Maintenance

### Regular Tasks
1. **Backup Datasets**: Automated backups of JSON files
2. **Clean TTS Cache**: Periodic cleanup of old audio files
3. **Database Maintenance**: Vacuum SQLite, analyze queries
4. **Log Rotation**: Rotate application logs
5. **Security Updates**: Keep dependencies updated

### Monitoring Metrics
- Response times
- Error rates
- Database query performance
- Cache hit rates
- User engagement (quiz completion rates)

## Extension Points

### Adding New Features

1. **New NLP Processors**: Add to `ishara/nlp/`
2. **New Mapping Strategies**: Extend `mapper.py`
3. **New Quiz Types**: Extend `quiz_service.py`
4. **New Routes**: Add to `app.py`
5. **New Templates**: Add to `templates/`

### Plugin Architecture (Future)
- Sign language plugins (ASL, BSL, etc.)
- NLP processor plugins
- Quiz type plugins
- Export format plugins

## Conclusion

Ishara's architecture prioritizes:
- **Correctness**: Phrase-first approach for accurate sign mapping
- **Simplicity**: Clean modular design
- **Extensibility**: Easy to add new signs, phrases, and features
- **Performance**: Efficient algorithms and data structures
- **Maintainability**: Clear separation of concerns

The system is designed for easy understanding and extension while maintaining production-ready code quality.
