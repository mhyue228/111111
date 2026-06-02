# proxy_server.py - Receives ESP32 telemetry + serves PWA
import os
import logging
import threading
from datetime import datetime
from flask import Flask, request, jsonify, send_from_directory
from flask_socketio import SocketIO, emit
from flask_cors import CORS

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)

app = Flask(__name__, static_folder="../mobile-app", static_url_path="")
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "smart-parking-pwa")
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="threading")

_telemetry_lock = threading.Lock()
latest_telemetry = {
    "distance_cm": None,
    "spot1_occupied": None,
    "rssi": None,
    "last_update": "",
}


@app.route("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.route("/manifest.json")
def manifest():
    return send_from_directory(app.static_folder, "manifest.json")


@app.route("/api/status")
def get_status():
    with _telemetry_lock:
        return jsonify(dict(latest_telemetry))


@app.route("/api/update", methods=["POST"])
def update():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "Request body must be JSON"}), 400

        distance_cm = data.get("distance_cm")
        spot1_occupied = data.get("spot1_occupied")
        rssi = data.get("rssi")

        if distance_cm is not None:
            if not isinstance(distance_cm, (int, float)):
                return jsonify({"error": "distance_cm must be a number"}), 400
            if distance_cm < 0 or distance_cm > 1000:
                return jsonify({"error": "distance_cm out of range (0-1000)"}), 400

        if rssi is not None and not isinstance(rssi, (int, float)):
            return jsonify({"error": "rssi must be a number"}), 400

        if isinstance(spot1_occupied, str):
            spot1_occupied = spot1_occupied.lower() in ("true", "1", "yes")
        elif isinstance(spot1_occupied, (int, float)):
            spot1_occupied = bool(int(spot1_occupied))

        with _telemetry_lock:
            latest_telemetry["distance_cm"] = distance_cm
            latest_telemetry["spot1_occupied"] = spot1_occupied
            latest_telemetry["rssi"] = rssi
            latest_telemetry["last_update"] = datetime.now().strftime("%H:%M:%S")

        socketio.emit("update", latest_telemetry)
        logger.info(
            "distance_cm=%s, spot1_occupied=%s, rssi=%s",
            distance_cm, spot1_occupied, rssi,
        )
        return jsonify({"status": "ok"})
    except Exception as e:
        logger.error("Error: %s", e)
        return jsonify({"error": str(e)}), 400


@socketio.on("connect")
def on_connect():
    with _telemetry_lock:
        emit("update", dict(latest_telemetry))


if __name__ == "__main__":
    logger.info("=" * 40)
    logger.info("  Smart Parking - Proxy Server")
    logger.info("  ESP32 -> HTTP POST -> proxy -> WebSocket -> PWA")
    logger.info("  PWA: http://0.0.0.0:5000")
    logger.info("=" * 40)
    socketio.run(app, host="0.0.0.0", port=5000, debug=False)
