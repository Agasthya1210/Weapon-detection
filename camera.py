import cv2
import os
import time
from datetime import datetime
from ultralytics import YOLO
import geocoder
from twilio.rest import Client
from flask import current_app

class WeaponDetector:
    def __init__(self, config, app):
        self.config = config
        self.app = app  # Store flask app
        self.model = YOLO(config['MODEL_PATH'])
        self.last_alert_time = 0
        self.twilio_client = None
        self._active_alert = False
        self._camera_stopped = False

        if config['TWILIO_ACCOUNT_SID'] and config['TWILIO_AUTH_TOKEN']:
            self.twilio_client = Client(
                config['TWILIO_ACCOUNT_SID'],
                config['TWILIO_AUTH_TOKEN']
            )
        
        os.makedirs(config['DETECTION_FOLDER'], exist_ok=True)
    
    def get_location(self):
        # Use local override if configured (for local development)
        local_lat = self.config.get('LOCAL_LATITUDE', '')
        local_lng = self.config.get('LOCAL_LONGITUDE', '')
        local_name = self.config.get('LOCAL_LOCATION_NAME', '')
        if local_lat and local_lng:
            return {
                'latitude': float(local_lat),
                'longitude': float(local_lng),
                'location_name': local_name or 'Local Device'
            }

        try:
            g = geocoder.ip('me')
            if g.ok:
                return {
                    'latitude': g.latlng[0],
                    'longitude': g.latlng[1],
                    'location_name': g.address
                }
        except Exception as e:
            print(f"Location error: {e}")

        return {
            'latitude': None,
            'longitude': None,
            'location_name': 'Location unavailable'
        }
    
    def send_sms_alert(self, weapon_type, location_name, confidence, latitude=None, longitude=None, image_filename=None):
        if not self.twilio_client:
            print("Twilio client not configured")
            return False
        current_time = time.time()
        if current_time - self.last_alert_time < self.config['ALERT_COOLDOWN']:
            print("Alert cooldown active")
            return False
        try:
            maps_link = ""
            if latitude and longitude:
                maps_link = f"https://maps.google.com/?q={latitude},{longitude}"

            message_body = (
                f"WEAPON ALERT: {weapon_type} ({confidence:.0%})\n"
                f"Location: {location_name}\n"
                f"Time: {datetime.now().strftime('%H:%M:%S')}\n"
                f"Map: {maps_link}"
            )

            message = self.twilio_client.messages.create(
                body=message_body,
                from_=self.config['TWILIO_PHONE_NUMBER'],
                to=self.config['ALERT_PHONE_NUMBER']
            )
            self.last_alert_time = current_time
            self._active_alert = True
            print(f"SMS Alert sent: {message.sid}")
            return True
        except Exception as e:
            print(f"SMS Error: {e}")
            return False
    
    def save_detection_image(self, frame, detections):
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"detection_{timestamp}.jpg"
        filepath = os.path.join(self.config['DETECTION_FOLDER'], filename)
        annotated_frame = frame.copy()
        for detection in detections:
            x1, y1, x2, y2 = detection['bbox']
            confidence = detection['confidence']
            class_name = detection['class']
            cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
            label = f"{class_name}: {confidence:.2f}"
            cv2.putText(annotated_frame, label, (x1, y1 - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
        cv2.imwrite(filepath, annotated_frame)
        return filename
    
    def detect_weapons(self, frame):
        results = self.model(frame, conf=self.config['CONFIDENCE_THRESHOLD'])
        detections = []
        for result in results:
            boxes = result.boxes
            for box in boxes:
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                confidence = float(box.conf[0])
                class_id = int(box.cls[0])
                class_name = self.model.names[class_id]
                detections.append({
                    'bbox': (x1, y1, x2, y2),
                    'confidence': confidence,
                    'class': class_name
                })
        return detections

    def generate_frames(self, db, Detection):
        camera = cv2.VideoCapture(0)
        if not camera.isOpened():
            print("Error: Cannot open camera")
            return
        self._camera_stopped = False
        try:
            while True:
                success, frame = camera.read()
                if not success:
                    break
                detections = self.detect_weapons(frame)
                if detections:
                    location = self.get_location()
                    image_filename = self.save_detection_image(frame, detections)
                    with self.app.app_context():
                        for detection in detections:
                            weapon_type = detection['class']
                            confidence = detection['confidence']
                            new_detection = Detection(
                                image_path=f"detections/{image_filename}",
                                latitude=location['latitude'],
                                longitude=location['longitude'],
                                location_name=location['location_name'],
                                weapon_type=weapon_type,
                                confidence=confidence,
                                alert_sent=False
                            )
                            db.session.add(new_detection)
                            db.session.commit()
                            alert_sent = self.send_sms_alert(
                                weapon_type,
                                location['location_name'],
                                confidence,
                                latitude=location['latitude'],
                                longitude=location['longitude'],
                                image_filename=image_filename
                            )
                            if alert_sent:
                                new_detection.alert_sent = True
                                db.session.commit()
                    # Stop camera after weapon detection
                    for detection in detections:
                        x1, y1, x2, y2 = detection['bbox']
                        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
                        label = f"{detection['class']}: {detection['confidence']:.2f}"
                        cv2.putText(frame, label, (x1, y1 - 10),
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
                    ret, buffer = cv2.imencode('.jpg', frame)
                    frame = buffer.tobytes()
                    yield (b'--frame\r\n'
                           b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
                    self._camera_stopped = True
                    print("⚠️ Weapon detected — camera stopped automatically")
                    break

                ret, buffer = cv2.imencode('.jpg', frame)
                frame = buffer.tobytes()
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
        finally:
            camera.release()
