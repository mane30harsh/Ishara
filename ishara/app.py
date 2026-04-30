from flask import Flask, render_template, request, redirect, url_for, jsonify, flash
from werkzeug.utils import secure_filename
import json
from pathlib import Path
import shutil
from datetime import datetime

from ishara.config import Config
from ishara.db.models import db
from ishara.db.session import session_manager
from ishara.mapping.sign_pack import SignPack
from ishara.mapping.mapper import StoryMapper
from ishara.services.quiz_service import QuizService
from ishara.services.tts_service import TTSService

app = Flask(__name__,
            template_folder='templates',
            static_folder='../static')
app.config.from_object(Config)

# Initialize database
db.init_app(app)

# Initialize services
sign_pack = SignPack(app.config['SIGN_VOCAB_PATH'])
story_mapper = StoryMapper(sign_pack, app.config['PHRASE_RULES_PATH'])
quiz_service = QuizService(sign_pack, app.config['QUIZ_OPTIONS_COUNT'])
tts_service = TTSService(app.config['TTS_CACHE_DIR'])

# Create tables
with app.app_context():
    db.create_all()


def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower(
           ) in app.config['ALLOWED_EXTENSIONS']


@app.route('/')
def home():
    """Home page - select story or paste text."""
    return render_template('home.html')


@app.route('/generate', methods=['POST'])
def generate():
    """Generate sign mapping from text."""
    text = request.form.get('story_text', '').strip()
    tts_enabled = request.form.get('tts_enabled') == 'on'

    if not text:
        flash('Please enter some text', 'error')
        return redirect(url_for('home'))

    # Map story to signs
    mapping = story_mapper.map_story(text)

    # Generate TTS if enabled
    if tts_enabled:
        for sentence in mapping['sentences']:
            audio_path = tts_service.generate_audio(sentence['text'])
            sentence['audio_path'] = audio_path

    # Create session
    session_id = session_manager.create_session(mapping)

    return redirect(url_for('reader', session_id=session_id))


@app.route('/reader/<session_id>')
def reader(session_id):
    """Display story reader with sign playback."""
    session = session_manager.get_session(session_id)
    if not session:
        flash('Session not found', 'error')
        return redirect(url_for('home'))

    mapping = session['mapping']
    return render_template('reader.html',
                           session_id=session_id,
                           mapping=mapping)


@app.route('/stories')
def stories():
    """List available sample stories."""
    with open(app.config['STORIES_PATH'], 'r', encoding='utf-8') as f:
        data = json.load(f)

    stories_list = data.get('stories', [])
    return render_template('stories.html', stories=stories_list)


@app.route('/story/<story_id>')
def load_story(story_id):
    """Load a specific story."""
    with open(app.config['STORIES_PATH'], 'r', encoding='utf-8') as f:
        data = json.load(f)

    story = next((s for s in data['stories']
                 if s['story_id'] == story_id), None)

    if not story:
        flash('Story not found', 'error')
        return redirect(url_for('stories'))

    return render_template('home.html', preloaded_story=story)


@app.route('/vocab/<session_id>')
def vocab(session_id):
    """Display vocabulary list from story."""
    session = session_manager.get_session(session_id)
    if not session:
        flash('Session not found', 'error')
        return redirect(url_for('home'))

    mapping = session['mapping']

    # Extract unique vocabulary
    vocab_dict = {}
    for unit in mapping['all_units']:
        key = unit['key']
        if key not in vocab_dict:
            vocab_dict[key] = unit

    vocab_list = list(vocab_dict.values())

    return render_template('vocab.html',
                           session_id=session_id,
                           vocab=vocab_list)


@app.route('/quiz/<session_id>', methods=['GET', 'POST'])
def quiz(session_id):
    """Quiz mode."""
    session = session_manager.get_session(session_id)
    if not session:
        flash('Session not found', 'error')
        return redirect(url_for('home'))

    mapping = session['mapping']
    quiz_state = session['quiz_state']

    # Extract unique vocabulary
    vocab_dict = {}
    for unit in mapping['all_units']:
        key = unit['key']
        if key not in vocab_dict:
            vocab_dict[key] = unit
    vocab_list = list(vocab_dict.values())

    if request.method == 'POST':
        # Process answer
        correct_key = request.form.get('correct_key')
        user_answer = request.form.get('answer')
        is_correct = (user_answer == correct_key)

        # Record attempt
        quiz_service.record_attempt(correct_key, is_correct, session_id)

        # Update state
        quiz_state['total'] += 1
        if is_correct:
            quiz_state['score'] += 1

        session_manager.update_quiz_state(session_id, quiz_state)

        return jsonify({
            'correct': is_correct,
            'correct_key': correct_key,
            'score': quiz_state['score'],
            'total': quiz_state['total']
        })

    # Generate question
    question = quiz_service.generate_question(vocab_list)

    if not question:
        flash('Not enough vocabulary for quiz', 'error')
        return redirect(url_for('vocab', session_id=session_id))

    return render_template('quiz.html',
                           session_id=session_id,
                           question=question,
                           score=quiz_state['score'],
                           total=quiz_state['total'])


@app.route('/profile')
def profile():
    """User profile with stats."""
    stats = quiz_service.get_stats()
    return render_template('profile.html', stats=stats)

# Admin routes


@app.route('/admin')
def admin():
    """Admin home."""
    return render_template('admin_base.html')


@app.route('/admin/signs', methods=['GET', 'POST'])
def admin_signs():
    """Manage signs."""
    if request.method == 'POST':
        action = request.form.get('action')

        if action == 'add':
            # Add new sign
            sign_data = {
                'id': request.form.get('sign_id'),
                'type': request.form.get('sign_type'),
                'language': 'ISL',
                'text': request.form.get('text'),
                'gloss': request.form.get('gloss', ''),
                'synonyms': [s.strip() for s in request.form.get('synonyms', '').split(',') if s.strip()],
                'asset_type': request.form.get('asset_type'),
                'asset_path': '',
                'difficulty': request.form.get('difficulty', '')
            }

            # Handle file upload
            if 'asset_file' in request.files:
                file = request.files['asset_file']
                if file and allowed_file(file.filename):
                    filename = secure_filename(file.filename)
                    filepath = app.config['SIGNS_DIR'] / filename
                    file.save(str(filepath))
                    sign_data['asset_path'] = f'/static/signs/{filename}'

            # Load current vocab
            with open(app.config['SIGN_VOCAB_PATH'], 'r', encoding='utf-8') as f:
                data = json.load(f)

            # Backup
            backup_path = app.config['SIGN_VOCAB_PATH'].parent / \
                f"sign_vocab_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            shutil.copy(app.config['SIGN_VOCAB_PATH'], backup_path)

            # Add sign
            data['signs'].append(sign_data)

            # Save
            with open(app.config['SIGN_VOCAB_PATH'], 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)

            # Reload sign pack
            sign_pack.reload()

            flash('Sign added successfully', 'success')
            return redirect(url_for('admin_signs'))

        elif action == 'delete':
            sign_id = request.form.get('sign_id')

            with open(app.config['SIGN_VOCAB_PATH'], 'r', encoding='utf-8') as f:
                data = json.load(f)

            # Backup
            backup_path = app.config['SIGN_VOCAB_PATH'].parent / \
                f"sign_vocab_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            shutil.copy(app.config['SIGN_VOCAB_PATH'], backup_path)

            # Remove sign
            data['signs'] = [s for s in data['signs'] if s['id'] != sign_id]

            with open(app.config['SIGN_VOCAB_PATH'], 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)

            sign_pack.reload()

            flash('Sign deleted successfully', 'success')
            return redirect(url_for('admin_signs'))

    # GET request
    signs = sign_pack.get_all_signs()
    return render_template('admin_signs.html', signs=signs)


@app.route('/admin/phrases', methods=['GET', 'POST'])
def admin_phrases():
    """Manage phrase rules."""
    if request.method == 'POST':
        action = request.form.get('action')

        with open(app.config['PHRASE_RULES_PATH'], 'r', encoding='utf-8') as f:
            data = json.load(f)

        # Backup
        backup_path = app.config['PHRASE_RULES_PATH'].parent / \
            f"phrase_rules_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        shutil.copy(app.config['PHRASE_RULES_PATH'], backup_path)

        if action == 'add':
            phrase_data = {
                'phrase': request.form.get('phrase'),
                'priority': int(request.form.get('priority', 0)),
                'notes': request.form.get('notes', '')
            }
            data['phrases'].append(phrase_data)

        elif action == 'delete':
            phrase_text = request.form.get('phrase')
            data['phrases'] = [p for p in data['phrases']
                               if p['phrase'] != phrase_text]

        with open(app.config['PHRASE_RULES_PATH'], 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        # Reload mapper
        global story_mapper
        story_mapper = StoryMapper(sign_pack, app.config['PHRASE_RULES_PATH'])

        flash(f'Phrase {action}ed successfully', 'success')
        return redirect(url_for('admin_phrases'))

    with open(app.config['PHRASE_RULES_PATH'], 'r', encoding='utf-8') as f:
        data = json.load(f)

    phrases = data.get('phrases', [])
    return render_template('admin_phrases.html', phrases=phrases)


@app.route('/admin/stories', methods=['GET', 'POST'])
def admin_stories():
    """Manage stories."""
    if request.method == 'POST':
        action = request.form.get('action')

        with open(app.config['STORIES_PATH'], 'r', encoding='utf-8') as f:
            data = json.load(f)

        # Backup
        backup_path = app.config['STORIES_PATH'].parent / \
            f"stories_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        shutil.copy(app.config['STORIES_PATH'], backup_path)

        if action == 'add':
            story_data = {
                'story_id': request.form.get('story_id'),
                'title': request.form.get('title'),
                'level': request.form.get('level', ''),
                'text': request.form.get('text')
            }
            data['stories'].append(story_data)

        elif action == 'delete':
            story_id = request.form.get('story_id')
            data['stories'] = [s for s in data['stories']
                               if s['story_id'] != story_id]

        with open(app.config['STORIES_PATH'], 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        flash(f'Story {action}ed successfully', 'success')
        return redirect(url_for('admin_stories'))

    with open(app.config['STORIES_PATH'], 'r', encoding='utf-8') as f:
        data = json.load(f)

    stories_list = data.get('stories', [])
    return render_template('admin_stories.html', stories=stories_list)


if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
