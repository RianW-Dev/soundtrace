from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class ListeningLog(db.Model):
    __tablename__ = 'listening_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    song_name = db.Column(db.String(200), nullable=False)
    artist = db.Column(db.String(200), nullable=False)
    genre = db.Column(db.String(100), nullable=False)
    mood = db.Column(db.String(50), nullable=False)  # Emoji or Tag
    reason = db.Column(db.Text, nullable=True)       # "Why am I listening to this?"
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'song_name': self.song_name,
            'artist': self.artist,
            'genre': self.genre,
            'mood': self.mood,
            'reason': self.reason,
            'timestamp': self.timestamp.isoformat()
        }
