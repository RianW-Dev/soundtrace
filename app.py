import os
from flask import Flask, request, jsonify, render_template
from models import db, ListeningLog
from datetime import datetime, timedelta
from sqlalchemy import func

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///soundtrace.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# Create database tables
with app.app_context():
    db.create_all()

@app.route('/')
def index():
    # Fetch recent logs (limit 10 for initial view)
    recent_logs = ListeningLog.query.order_by(ListeningLog.timestamp.desc()).limit(10).all()
    
    # Dashboard stats
    # 1. Genre distribution
    genre_stats = db.session.query(
        ListeningLog.genre, func.count(ListeningLog.id)
    ).group_by(ListeningLog.genre).all()
    
    # 2. Top 3 artists
    top_artists = db.session.query(
        ListeningLog.artist, func.count(ListeningLog.id)
    ).group_by(ListeningLog.artist).order_by(func.count(ListeningLog.id).desc()).limit(3).all()
    
    # 3. Verdict (Last 7 days)
    seven_days_ago = datetime.utcnow() - timedelta(days=7)
    verdict_data = db.session.query(
        ListeningLog.song_name, ListeningLog.artist, ListeningLog.genre, func.count(ListeningLog.id)
    ).filter(ListeningLog.timestamp >= seven_days_ago).group_by(
        ListeningLog.song_name, ListeningLog.artist, ListeningLog.genre
    ).order_by(func.count(ListeningLog.id).desc()).first()

    return render_template('index.html', 
                          logs=recent_logs, 
                          genre_stats=genre_stats,
                          top_artists=top_artists,
                          verdict=verdict_data)

@app.route('/register', methods=['POST'])
def register():
    data = request.form
    try:
        new_log = ListeningLog(
            song_name=data.get('song_name'),
            artist=data.get('artist'),
            genre=data.get('genre'),
            mood=data.get('mood'),
            reason=data.get('reason')
        )
        db.session.add(new_log)
        db.session.commit()
        return jsonify({"status": "success", "message": "Log registered!"}), 201
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 400

@app.route('/api/stats')
def get_stats():
    # Endpoint for Chart.js updates if needed asynchronously
    genre_stats = db.session.query(
        ListeningLog.genre, func.count(ListeningLog.id)
    ).group_by(ListeningLog.genre).all()
    
    return jsonify({
        "labels": [g[0] for g in genre_stats],
        "values": [g[1] for g in genre_stats]
    })

if __name__ == '__main__':
    app.run(debug=True)
