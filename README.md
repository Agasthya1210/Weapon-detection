# Weapon Detection System

A real-time weapon detection system built with Flask and YOLOv8 that monitors a live camera feed, detects weapons, logs incidents, and sends instant SMS alerts via Twilio with location details.

## Features

- Real-time weapon detection on live webcam feed using a custom-trained YOLOv8 model
- JWT-protected video streaming
- SMS alerts with weapon type, confidence, location, timestamp, and Google Maps link
- Auto-stops camera on detection to prevent alert spam (configurable cooldown)
- Saves annotated detection snapshots and persists incident records in SQLite
- Admin login + dashboard with detection history and statistics

## Tech Stack

- **Backend:** Flask, Flask-JWT-Extended, Flask-SQLAlchemy, Flask-CORS
- **ML / CV:** Ultralytics YOLOv8, OpenCV
- **Alerts:** Twilio SMS
- **Geolocation:** geocoder (IP-based) with local override
- **Database:** SQLite

## Project Structure

```
.
├── app.py                  # Flask routes and entry point
├── camera.py               # YOLO detection + Twilio alerting + video streaming
├── config.py               # Loads env vars into Flask config
├── models.py               # SQLAlchemy models (User, Detection)
├── init_db.py              # Creates tables and seeds admin user
├── schema.sql              # Reference SQL schema
├── requirements.txt
├── .env.example            # Template for environment variables
├── models/                 # YOLO weights (weapon_detector.pt, yolov8_weapon.pt)
├── templates/              # login.html, dashboard.html, base.html
└── static/                 # css, js, alarm media, detection snapshots
```

## Prerequisites

- Python 3.10+
- A working webcam
- A [Twilio](https://console.twilio.com) account (for SMS alerts)
- (Optional) [ngrok](https://ngrok.com/) if you want MMS images to be reachable externally

## Setup

1. **Clone the repo**

   ```bash
   git clone https://github.com/<your-username>/weapon-detection.git
   cd weapon-detection
   ```

2. **Create a virtual environment**

   ```bash
   python3 -m venv venv
   source venv/bin/activate   # macOS/Linux
   # venv\Scripts\activate    # Windows
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**

   Copy the example file and fill in your own values:

   ```bash
   cp .env.example .env
   ```

   Then edit `.env` and set your Twilio credentials, admin password, location, etc.

5. **Initialize the database**

   ```bash
   python init_db.py
   ```

6. **Run the app**

   ```bash
   python app.py
   ```

   Open [http://localhost:5000](http://localhost:5000) and log in with the admin credentials from your `.env`.

## Environment Variables

See [.env.example](.env.example) for the full list. Highlights:

| Variable | Purpose |
| --- | --- |
| `SECRET_KEY` / `JWT_SECRET_KEY` | Flask + JWT signing keys |
| `TWILIO_ACCOUNT_SID` / `TWILIO_AUTH_TOKEN` | Twilio API credentials |
| `TWILIO_PHONE_NUMBER` | Twilio number to send from |
| `ALERT_PHONE_NUMBER` | Number that receives alerts |
| `ADMIN_USERNAME` / `ADMIN_PASSWORD` | Login credentials |
| `LOCAL_LATITUDE` / `LOCAL_LONGITUDE` / `LOCAL_LOCATION_NAME` | Override IP-based geolocation for local dev |
| `CONFIDENCE_THRESHOLD` | Minimum YOLO confidence (0–1) to trigger detection |
| `ALERT_COOLDOWN` | Seconds between SMS alerts |
| `BASE_URL` | Public URL (e.g. ngrok) for MMS image links |

## Notes

- The training dataset zip and `venv/` are excluded via `.gitignore`. The trained weights in `models/` are committed so the app runs out of the box.
- Detection snapshots are written to `static/detections/` at runtime and are not tracked in git.
- The SQLite DB lives in `instance/weapon_detection.db` and is recreated locally via `init_db.py`.

## License

For educational and demonstration purposes.
