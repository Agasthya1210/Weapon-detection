from flask import Flask, render_template, Response, jsonify, request, redirect, url_for
from flask_cors import CORS
from flask_jwt_extended import (
    JWTManager, create_access_token, jwt_required, get_jwt_identity, 
    verify_jwt_in_request
)
from config import Config
from models import db, User, Detection
from camera import WeaponDetector
import os

app = Flask(__name__)    
app.config.from_object(Config)
app.config['JWT_TOKEN_LOCATION'] = ['headers', 'query_string']
app.config['JWT_QUERY_STRING_NAME'] = 'token'

jwt = JWTManager(app)
db.init_app(app)
CORS(app)

# Create directories
os.makedirs('static/detections', exist_ok=True)
os.makedirs('models', exist_ok=True)
os.makedirs('templates', exist_ok=True)

detector = WeaponDetector(app.config, app)

@app.route('/')
def index():
    return render_template('login.html')

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    user = User.query.filter_by(username=username).first()
    if user and user.check_password(password):
        access_token = create_access_token(identity=username)
        return jsonify({
            'success': True,
            'access_token': access_token,
            'message': 'Login successful'
        }), 200
    return jsonify({'success': False, 'message': 'Invalid credentials'}), 401

@app.route('/dashboard')
def dashboard():
    """FIXED: No JWT required - works immediately after login"""
    return render_template('dashboard.html')

@app.route('/video_feed')
def video_feed():
    token = request.args.get('token')
    if not token:
        return 'Missing token', 401
    try:
        verify_jwt_in_request(locations=['query_string'])
    except:
        return 'Invalid token', 401
    return Response(detector.generate_frames(db, Detection), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/api/detections', methods=['GET'])
def get_detections():
    detections = Detection.query.order_by(Detection.timestamp.desc()).limit(50).all()
    return jsonify({'success': True, 'detections': [d.to_dict() for d in detections]})

@app.route('/api/alert_status', methods=['GET'])
def alert_status():
    return jsonify({
        'active': detector._active_alert,
        'camera_stopped': detector._camera_stopped
    })

@app.route('/api/dismiss_alert', methods=['POST'])
def dismiss_alert():
    detector._active_alert = False
    detector._camera_stopped = False
    return jsonify({'success': True})

@app.route('/api/stats', methods=['GET'])
def get_stats():
    total_detections = Detection.query.count()
    alerts_sent = Detection.query.filter_by(alert_sent=True).count()
    weapon_types = db.session.query(
        Detection.weapon_type, db.func.count(Detection.id)
    ).group_by(Detection.weapon_type).all()
    return jsonify({
        'success': True,
        'stats': {
            'total_detections': total_detections,
            'alerts_sent': alerts_sent,
            'weapon_types': dict(weapon_types)
        }
    })

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    print("🚀 Weapon Detection System Starting...")
    app.run(debug=False, host='0.0.0.0', port=5000, threaded=True)
