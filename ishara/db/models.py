from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class QuizAttempt(db.Model):
    """Stores individual quiz attempts."""
    __tablename__ = 'quiz_attempts'

    id = db.Column(db.Integer, primary_key=True)
    sign_key = db.Column(db.String(200), nullable=False, index=True)
    is_correct = db.Column(db.Boolean, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    session_id = db.Column(db.String(100), index=True)

    def __repr__(self):
        return f'<QuizAttempt {self.sign_key} correct={self.is_correct}>'


class SignProgress(db.Model):
    """Tracks learning progress for each sign."""
    __tablename__ = 'sign_progress'

    id = db.Column(db.Integer, primary_key=True)
    sign_key = db.Column(db.String(200), unique=True,
                         nullable=False, index=True)
    attempts = db.Column(db.Integer, default=0)
    correct_count = db.Column(db.Integer, default=0)
    last_seen = db.Column(db.DateTime, default=datetime.utcnow)
    is_learned = db.Column(db.Boolean, default=False)

    def __repr__(self):
        return f'<SignProgress {self.sign_key} {self.correct_count}/{self.attempts}>'

    def update_progress(self, is_correct: bool, learned_threshold: int = 3):
        """Update progress after a quiz attempt."""
        self.attempts += 1
        if is_correct:
            self.correct_count += 1
        self.last_seen = datetime.utcnow()

        # Mark as learned if threshold reached
        if self.correct_count >= learned_threshold:
            self.is_learned = True
