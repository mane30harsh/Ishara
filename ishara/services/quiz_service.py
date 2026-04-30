import random
from typing import List, Dict, Optional
from ishara.db.models import db, QuizAttempt, SignProgress
from ishara.mapping.sign_pack import SignPack


class QuizService:
    """Handles quiz generation and scoring."""

    def __init__(self, sign_pack: SignPack, options_count: int = 4):
        self.sign_pack = sign_pack
        self.options_count = options_count

    def generate_question(self, vocab_list: List[dict], exclude_keys: List[str] = None) -> Optional[Dict]:
        """
        Generate a quiz question from vocabulary list.
        Returns dict with question data or None if not enough vocab.
        """
        if len(vocab_list) < self.options_count:
            return None

        # Filter out excluded keys
        if exclude_keys:
            available = [v for v in vocab_list if v['key'] not in exclude_keys]
        else:
            available = vocab_list

        if not available:
            return None

        # Select correct answer
        correct = random.choice(available)

        # Select wrong answers
        wrong_pool = [v for v in vocab_list if v['key'] != correct['key']]
        if len(wrong_pool) < self.options_count - 1:
            return None

        wrong_answers = random.sample(wrong_pool, self.options_count - 1)

        # Build options list
        options = [correct] + wrong_answers
        random.shuffle(options)

        return {
            'correct_key': correct['key'],
            'correct_text': correct.get('surface_text', correct['key']),
            'asset_path': correct['asset_path'],
            'asset_type': correct['asset_type'],
            'gloss': correct.get('gloss'),
            'options': [{'key': opt['key'], 'text': opt.get('surface_text', opt['key'])} for opt in options]
        }

    def record_attempt(self, sign_key: str, is_correct: bool, session_id: str = None, learned_threshold: int = 3):
        """Record a quiz attempt and update progress."""
        # Record attempt
        attempt = QuizAttempt(
            sign_key=sign_key,
            is_correct=is_correct,
            session_id=session_id
        )
        db.session.add(attempt)

        # Update or create progress
        progress = SignProgress.query.filter_by(sign_key=sign_key).first()
        if not progress:
            progress = SignProgress(sign_key=sign_key)
            db.session.add(progress)

        progress.update_progress(is_correct, learned_threshold)
        db.session.commit()

        return progress

    def get_stats(self) -> Dict:
        """Get overall quiz statistics."""
        total_attempts = QuizAttempt.query.count()
        correct_attempts = QuizAttempt.query.filter_by(is_correct=True).count()

        words_learned = SignProgress.query.filter_by(is_learned=True).count()
        total_signs_practiced = SignProgress.query.count()

        accuracy = (correct_attempts / total_attempts *
                    100) if total_attempts > 0 else 0

        recent_attempts = QuizAttempt.query.order_by(
            QuizAttempt.timestamp.desc()).limit(10).all()

        return {
            'total_attempts': total_attempts,
            'correct_attempts': correct_attempts,
            'accuracy': round(accuracy, 1),
            'words_learned': words_learned,
            'total_signs_practiced': total_signs_practiced,
            'recent_attempts': recent_attempts
        }

    def get_sign_progress(self, sign_key: str) -> Optional[SignProgress]:
        """Get progress for a specific sign."""
        return SignProgress.query.filter_by(sign_key=sign_key).first()
